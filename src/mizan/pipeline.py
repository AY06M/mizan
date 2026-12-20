"""Analyse complète d'un rapport : lecture, repérage, extraction, contrôles.

C'est la première version de la boucle de l'agent : si les contrôles
comptables échouent avec la méthode rapide, on relit les pages concernées avec
une méthode plus fidèle à la mise en page, puis on garde le meilleur résultat.
La lecture de l'image de la page viendra comme troisième tentative.
"""

from __future__ import annotations

import csv
import re
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

from .checks import ECHEC, NON_VERIFIABLE, OK, CheckResult, run_checks
from .extract import LECTURE_MISE_EN_PAGE, Figures, extract_figures, report_unit
from .locate import StatementPages, classify_page, find_statement_pages, normalize
from .pdftext import read_page_layout, read_pages
from .positions import PositionReader

_YEAR = re.compile(r"(?<!\d)20\d{2}(?!\d)")
_RFA = re.compile(r"_RFA(?:_|$)", re.IGNORECASE)

# Un PDF dont les pages ont en moyenne moins de 200 caractères de texte est une
# suite d'images (scan) : sans lecture de l'image, rien n'est extractible.
# Calibré sur le jeu de développement : 0 pour le scan, plus de 1 000 ailleurs.
SEUIL_SCAN = 200

ANALYSE = "analysé"
SCAN = "document scanné : lecture par l'image nécessaire"

# Scan partiel : un document lisible dont les états sont des images (HPS, Maghreb
# Steel : rapport des commissaires aux comptes et états tamponnés « pour
# identification »). La moyenne du document masque ces pages. Si aucun bilan n'est
# repéré et qu'au moins 5 pages consécutives sont sous SEUIL_SCAN, on le signale :
# sans bilan, aucun des quatre contrôles principaux n'est vérifiable.
PAGES_SCAN_CONSECUTIVES = 5
SCAN_PARTIEL = "états scannés : lecture par l'image nécessaire"


REPERAGE_REGLES = "regles"
REPERAGE_CLASSIFIEUR = "classifieur"

# Classifieur : nombre de pages essayées pour chaque état (les mieux classées).
CANDIDATS_PAR_ETAT = 3

# Sécurité commune aux deux modes : deux jeux de pages qui passent les contrôles
# avec des chiffres différents (comptes sociaux et comptes d'une filiale, par
# exemple) ne sont pas départagés au hasard.
ETATS_AMBIGUS = "non vérifiable : plusieurs jeux d'états cohérents"

# Lignes du haut de page lues comme en-tête (même convention que classify_page).
LIGNES_EN_TETE = 10


@dataclass
class PageEssayee:
    """Une page candidate pour un état : rang et probabilité (classifieur seulement)."""

    page: int
    rang: int | None = None
    probabilite: float | None = None


@dataclass
class Reperage:
    """Traçabilité du repérage : pages essayées, pages retenues, combinaisons."""

    mode: str = REPERAGE_REGLES
    essayees: dict[str, list[PageEssayee]] = field(default_factory=dict)
    retenues: dict[str, PageEssayee | None] = field(default_factory=dict)
    combinaisons: int = 0
    coherentes: list[str] = field(default_factory=list)  # jeux de pages qui passent, chiffres distincts


@dataclass
class ReportResult:
    file: str
    societe: str
    annee: int | None
    nb_pages: int
    methode: str
    pages: StatementPages
    figures: Figures
    checks: list[CheckResult] = field(default_factory=list)
    statut: str = ANALYSE
    unite: str | None = None
    reperage: Reperage | None = None


def parse_filename(path: Path) -> tuple[str, int | None]:
    """Société et année d'après le nom du fichier.

    L'année est le premier nombre 20xx ; la société est ce qui précède « _RFA »,
    ou à défaut ce qui précède l'année.
    « Jet_Contractors_RFA_2025_compressed.pdf » donne (« Jet Contractors », 2025).
    """
    stem = path.stem
    year = _YEAR.search(stem)
    rfa = _RFA.search(stem)
    end = rfa.start() if rfa else (year.start() if year else len(stem))
    societe = stem[:end].replace("_", " ").strip() or stem
    return societe, int(year.group()) if year else None


@lru_cache(maxsize=None)
def _read_sources(csv_path: Path) -> dict[str, dict[str, str]]:
    with open(csv_path, encoding="utf-8-sig", newline="") as fh:
        return {row["fichier"]: row for row in csv.DictReader(fh) if row.get("fichier")}


def find_source(path: Path) -> dict[str, str] | None:
    """Ligne de data/sources.csv pour ce PDF (cherchée à côté du PDF puis un dossier au-dessus)."""
    for folder in (path.parent, path.parent.parent):
        csv_path = folder / "sources.csv"
        if csv_path.is_file():
            return _read_sources(csv_path.resolve()).get(path.name)
    return None


def identify(path: Path) -> tuple[str, int | None, str | None]:
    """(société, année, type de comptes) : sources.csv d'abord, sinon le nom du fichier."""
    societe, annee = parse_filename(path)
    source = find_source(path)
    if not source:
        return societe, annee, None
    if source.get("societe"):
        societe = source["societe"].strip()
    if (source.get("annee") or "").strip().isdigit():
        annee = int(source["annee"])
    return societe, annee, (source.get("type_comptes") or "").strip() or None


def is_scanned(pages: list[str]) -> bool:
    """Vrai si le texte moyen par page est sous le seuil (document scanné)."""
    if not pages:
        return True
    return sum(len(p.strip()) for p in pages) / len(pages) < SEUIL_SCAN


def scanned_runs(pages: list[str]) -> list[tuple[int, int]]:
    """Suites d'au moins PAGES_SCAN_CONSECUTIVES pages sous SEUIL_SCAN (pages numérotées de 1)."""
    runs, start = [], None
    for i, text in enumerate(pages + ["x" * SEUIL_SCAN], start=1):
        if len(text.strip()) < SEUIL_SCAN:
            start = start or i
            continue
        if start and i - start >= PAGES_SCAN_CONSECUTIVES:
            runs.append((start, i - 1))
        start = None
    return runs


def partial_scan_status(pages: list[str]) -> str | None:
    """Statut « états scannés » avec les pages concernées, ou None."""
    runs = scanned_runs(pages)
    if not runs:
        return None
    return f"{SCAN_PARTIEL} (pages {', '.join(f'{a}-{b}' for a, b in runs)})"


def company_key(name: str) -> str:
    """Clé de regroupement insensible à la casse et à la ponctuation."""
    return re.sub(r"[^a-z0-9]", "", name.lower())


def _score(checks: list[CheckResult]) -> int:
    return sum(c.status == OK for c in checks)


def combine(first: Figures, second: Figures) -> Figures:
    """Garde chaque paire de chiffres de la tentative où son contrôle passe.

    Chaque contrôle principal porte sur sa propre paire (total de l'actif et du
    passif ; résultat net du bilan et du CPC) : une paire vérifiée dans une
    tentative reste juste, quelle que soit l'autre paire. À défaut, la première
    tentative est gardée. Le résultat du bilan reste ancré sur le total de
    l'actif retenu (même page ou suivante).
    """
    def ok(fig: Figures, index: int) -> bool:
        return run_checks(fig)[index].status == OK

    balance = second if (not ok(first, 0) and ok(second, 0)) else first
    income = second if (not ok(first, 1) and ok(second, 1)) else first
    merged = Figures(
        total_actif=balance.total_actif,
        total_passif=balance.total_passif,
        resultat_net_bilan=income.resultat_net_bilan,
        resultat_net_cpc=income.resultat_net_cpc,
        cpc_colonnes_ok=income.cpc_colonnes_ok,
        cpc_colonnes_non_detaillees=income.cpc_colonnes_non_detaillees,
    )
    anchor = merged.total_actif.page if merged.total_actif else None
    if merged.resultat_net_bilan is not None and (
        anchor is None or merged.resultat_net_bilan.page not in (anchor, anchor + 1)
    ):
        merged.resultat_net_bilan = None
    merged.unite = report_unit(merged)
    return merged


def needs_retry(checks: list[CheckResult]) -> bool:
    """Relit les pages si un contrôle principal échoue ou si un contrôle est en échec."""
    return any(c.status != OK for c in checks[:2]) or any(
        c.status == ECHEC for c in checks
    )


class _Extracteur:
    """Extraction d'un jeu de pages, avec la relecture en mise en page mémorisée par page."""

    def __init__(self, path: Path, pages: list[str]):
        self.path = path
        self.pages = pages
        self.reader = PositionReader(path)
        self._layout: dict[int, str] = {}
        self._done: dict[tuple, tuple[Figures, list[CheckResult], str]] = {}

    def layout(self, page: int) -> str:
        if page not in self._layout:
            self._layout[page] = read_page_layout(self.path, page)
        return self._layout[page]

    def run(self, where: StatementPages) -> tuple[Figures, list[CheckResult], str]:
        key = (tuple(where.bilan), tuple(where.cpc))
        if key not in self._done:
            self._done[key] = self._run(where)
        return self._done[key]

    def _run(self, where: StatementPages) -> tuple[Figures, list[CheckResult], str]:
        pages = self.pages
        figures = extract_figures(pages, where, self.reader)
        checks = run_checks(figures)
        methode = "pypdfium2"

        # Tentative 2 : si un contrôle principal échoue ou si un contrôle est en échec,
        # on relit les pages utiles en respectant la mise en page.
        if needs_retry(checks):
            reread = list(pages)
            useful = [
                p for p in sorted(set(where.bilan + where.cpc))
                if re.search(r"TOTAL|RESULTAT NET", normalize(pages[p - 1]))
            ]
            for p in useful:
                reread[p - 1] = self.layout(p)
            figures2 = extract_figures(reread, where, self.reader,
                                       {p: LECTURE_MISE_EN_PAGE for p in useful})
            checks2 = run_checks(figures2)
            merged = combine(figures, figures2)
            checks3 = run_checks(merged)
            if _score(checks3) > max(_score(checks), _score(checks2)):
                figures, checks, methode = merged, checks3, "pypdfium2 et pdfplumber (combinés)"
            elif _score(checks2) > _score(checks):
                figures, checks, methode = figures2, checks2, "pypdfium2 puis pdfplumber"
        return figures, checks, methode


# Indices des quatre contrôles principaux dans run_checks.
_PRINCIPAUX = (0, 1, 3, 4)


def passes(checks: list[CheckResult]) -> bool:
    """Jeu cohérent : actif = passif et résultat net bilan = CPC, sans aucun échec."""
    return (checks[0].status == OK and checks[1].status == OK
            and not any(c.status == ECHEC for c in checks))


def signature(figures: Figures) -> tuple:
    """Chiffres N d'un jeu, arrondis à l'unité de présentation (pour comparer deux jeux)."""
    out = []
    for v in (figures.total_actif, figures.total_passif,
              figures.resultat_net_bilan, figures.resultat_net_cpc):
        out.append(None if v is None or v.n is None else round(v.n / v.facteur))
    return tuple(out)


def pages_retenues(figures: Figures) -> dict[str, int | None]:
    """Page de chaque état retenu : actif, passif (et résultat du bilan), CPC."""
    return {
        "actif": figures.total_actif.page if figures.total_actif else None,
        "passif": figures.total_passif.page if figures.total_passif else None,
        "cpc": figures.resultat_net_cpc.page if figures.resultat_net_cpc else None,
    }


def describe_pages(figures: Figures) -> str:
    where = pages_retenues(figures)
    return f"actif p. {where['actif']}, passif p. {where['passif']}, CPC p. {where['cpc']}"


def issuer_key(text: str) -> str:
    """Clé de comparaison d'un nom : majuscules, sans accents, lettres et chiffres seuls."""
    return re.sub(r"[^A-Z0-9]", "", normalize(text))


def header_names_issuer(text: str, issuer: str) -> bool:
    """Vrai si l'en-tête de la page (premières lignes non vides) porte le nom de l'émetteur."""
    key = issuer_key(issuer)
    if not key:
        return False
    lines = [line for line in text.splitlines() if line.strip()][:LIGNES_EN_TETE]
    return key in issuer_key("\n".join(lines))


def issuer_pages(figures: Figures, pages: list[str], issuer: str) -> int:
    """Nombre de pages retenues (actif, passif, CPC) dont l'en-tête porte le nom de l'émetteur."""
    used = {p for p in pages_retenues(figures).values() if p}
    return sum(header_names_issuer(pages[p - 1], issuer) for p in used)


@dataclass
class _Essai:
    figures: Figures
    checks: list[CheckResult]
    methode: str
    rangs: int = 0  # somme des rangs des pages (classifieur), pour départager


def resolve_ambiguity(essais: list[_Essai], pages: list[str], issuer: str
                      ) -> tuple[_Essai | None, list[str]]:
    """Parmi les jeux qui passent les contrôles, écarte l'ambiguïté si elle existe.

    Renvoie (essai retenu, descriptions des jeux cohérents distincts). Un seul jeu
    de chiffres cohérent : (None, [...]) ne signale rien et laisse le choix ordinaire.
    Plusieurs : on préfère celui dont les pages portent en en-tête le nom de
    l'émetteur ; s'il en reste plusieurs à égalité, l'essai retenu est None et
    la liste décrit l'ambiguïté.
    """
    groups: dict[tuple, list[_Essai]] = {}
    for e in essais:
        if passes(e.checks):
            groups.setdefault(signature(e.figures), []).append(e)
    if len(groups) < 2:
        return None, []
    best = {sig: max(g, key=lambda e: issuer_pages(e.figures, pages, issuer))
            for sig, g in groups.items()}
    descriptions = [
        f"{describe_pages(e.figures)} ({issuer_pages(e.figures, pages, issuer)} en-tête(s) "
        f"au nom de l'émetteur)" for e in best.values()
    ]
    top = max(issuer_pages(e.figures, pages, issuer) for e in best.values())
    winners = [sig for sig, e in best.items() if issuer_pages(e.figures, pages, issuer) == top]
    if len(winners) == 1:
        g = [e for e in groups[winners[0]] if issuer_pages(e.figures, pages, issuer) == top]
        return _best(g), descriptions
    return None, descriptions


def _key(e: _Essai) -> tuple:
    main_ok = sum(e.checks[i].status == OK for i in _PRINCIPAUX)
    echecs = sum(c.status == ECHEC for c in e.checks)
    return (passes(e.checks), main_ok, -echecs, -e.rangs)


def _best(essais: list[_Essai]) -> _Essai:
    return max(essais, key=_key)


def _cpc_group(page: int, candidates: list[int]) -> list[int]:
    """Page du CPC avec ses voisines candidates : le modèle normal tient souvent sur deux pages."""
    return sorted({page} | {c for c in candidates if abs(c - page) == 1})


def _combinations(actifs: list[int], passifs: list[int], cpcs: list[int],
                  rang: dict[str, dict[int, int]] | None = None
                  ) -> list[tuple[StatementPages, int]]:
    """Jeux de pages (bilan = actif et passif, CPC avec ses voisines) et somme des rangs."""
    out, seen = [], set()
    for a in actifs:
        for p in passifs:
            for c in cpcs:
                where = StatementPages(bilan=sorted({a, p}), cpc=_cpc_group(c, cpcs))
                key = (tuple(where.bilan), tuple(where.cpc))
                if key in seen:
                    continue
                seen.add(key)
                r = (rang["actif"][a] + rang["passif"][p] + rang["cpc"][c]) if rang else 0
                out.append((where, r))
    return out


def _eligible(text: str) -> bool:
    """Page candidate pour le classifieur : lisible et hors comptes consolidés (titre)."""
    return len(text.strip()) >= SEUIL_SCAN and classify_page(text)[0] != "consolides"


def _ambiguous_result(base: dict, statut_detail: list[str], reperage: Reperage) -> ReportResult:
    statut = f"{ETATS_AMBIGUS} ({' ; '.join(statut_detail)})"
    reperage.coherentes = statut_detail
    checks = [CheckResult(c.name, NON_VERIFIABLE, ETATS_AMBIGUS) for c in run_checks(Figures())]
    return ReportResult(**base, figures=Figures(), checks=checks, statut=statut, reperage=reperage)


def analyse_report(path: str | Path, kind: str | None = None,
                   reperage: str = REPERAGE_REGLES, classifier=None) -> ReportResult:
    """Analyse un rapport.

    reperage : « regles » (par défaut) ou « classifieur ». classifier : un
    PageClassifier déjà chargé (sinon le modèle de models/ est chargé).
    """
    path = Path(path)
    societe, annee, source_kind = identify(path)
    kind = kind or source_kind or "sociaux"

    # Tentative 1 : lecture rapide de tout le document.
    pages = read_pages(path)
    base = dict(file=path.name, societe=societe, annee=annee, nb_pages=len(pages))
    if is_scanned(pages):
        checks = [CheckResult(c.name, NON_VERIFIABLE, SCAN) for c in run_checks(Figures())]
        return ReportResult(**base, methode="pypdfium2", pages=StatementPages(),
                            figures=Figures(), checks=checks, statut=SCAN,
                            reperage=Reperage(mode=reperage))
    if reperage == REPERAGE_CLASSIFIEUR:
        return _analyse_classifier(path, pages, base, kind, classifier)
    return _analyse_rules(path, pages, base, kind)


def _partial_scan_result(base: dict, pages: list[str], where: StatementPages,
                         reperage: Reperage) -> ReportResult | None:
    status = partial_scan_status(pages)
    if not status:
        return None
    checks = [CheckResult(c.name, NON_VERIFIABLE, status) for c in run_checks(Figures())]
    return ReportResult(**base, methode="pypdfium2", pages=where, figures=Figures(),
                        checks=checks, statut=status, reperage=reperage)


def _analyse_rules(path: Path, pages: list[str], base: dict, kind: str) -> ReportResult:
    where = find_statement_pages(pages)[kind]
    trace = Reperage(mode=REPERAGE_REGLES, essayees={
        "bilan": [PageEssayee(p) for p in where.bilan],
        "cpc": [PageEssayee(p) for p in where.cpc],
    })
    if not where.bilan:
        result = _partial_scan_result(base, pages, where, trace)
        if result:
            return result
    extracteur = _Extracteur(path, pages)
    figures, checks, methode = extracteur.run(where)
    primary = _Essai(figures, checks, methode)

    # Sécurité : d'autres jeux de pages repérées (une page portant un total de
    # l'actif, un total du passif ou le résultat net du CPC) passent-ils aussi
    # les contrôles avec d'autres chiffres ?
    reader = extracteur.reader
    single = {p: extract_figures(pages, StatementPages(bilan=[p]), reader) for p in where.bilan}
    actifs = [p for p in where.bilan if single[p].total_actif is not None]
    passifs = [p for p in where.bilan if single[p].total_passif is not None]
    cpcs = [p for p in where.cpc
            if extract_figures(pages, StatementPages(cpc=[p]), reader).resultat_net_cpc is not None]
    combos = _combinations(actifs, passifs, cpcs)
    essais = [primary] + [_Essai(*extracteur.run(w)) for w, _ in combos]
    trace.combinaisons = 1 + len(combos)
    chosen, coherent = resolve_ambiguity(essais, pages, base["societe"])
    if coherent and chosen is None:
        return _ambiguous_result({**base, "methode": methode, "pages": where}, coherent, trace)
    if coherent:
        trace.coherentes = coherent
        if signature(chosen.figures) != signature(primary.figures):
            primary = chosen
    trace.retenues = {e: (PageEssayee(p) if p else None)
                      for e, p in pages_retenues(primary.figures).items()}
    return ReportResult(**base, methode=primary.methode, pages=where, figures=primary.figures,
                        checks=primary.checks, unite=primary.figures.unite, reperage=trace)


def _analyse_classifier(path: Path, pages: list[str], base: dict, kind: str,
                        classifier) -> ReportResult:
    from .page_classifier import ETATS, ClassifierUnavailable, PageClassifier

    if kind != "sociaux":
        raise ClassifierUnavailable(
            "Le classifieur de pages ne repère que les comptes sociaux : "
            "utilisez le repérage par règles pour les comptes consolidés.")
    model = classifier or PageClassifier.load()
    eligible = [i + 1 for i, text in enumerate(pages) if _eligible(text)]
    proba = model.scores([pages[p - 1] for p in eligible]) if eligible else {e: [] for e in ETATS}
    ordre = {e: sorted(zip(eligible, proba[e]), key=lambda t: -t[1]) for e in ETATS}
    rang = {e: {p: i + 1 for i, (p, _) in enumerate(ordre[e])} for e in ETATS}
    score = {e: dict(ordre[e]) for e in ETATS}
    top = {e: [p for p, _ in ordre[e][:CANDIDATS_PAR_ETAT]] for e in ETATS}
    trace = Reperage(mode=REPERAGE_CLASSIFIEUR, essayees={
        e: [PageEssayee(p, rang[e][p], round(score[e][p], 4)) for p in top[e]] for e in ETATS
    })

    combos = _combinations(top["actif"], top["passif"], top["cpc"], rang)
    trace.combinaisons = len(combos)
    where_all = StatementPages(bilan=sorted(set(top["actif"] + top["passif"])), cpc=sorted(top["cpc"]))
    if not combos:
        return _partial_scan_result(base, pages, where_all, trace) or ReportResult(
            **base, methode="pypdfium2", pages=where_all, figures=Figures(),
            checks=run_checks(Figures()), reperage=trace)

    extracteur = _Extracteur(path, pages)
    essais, wheres = [], {}
    for where, r in combos:
        e = _Essai(*extracteur.run(where), rangs=r)
        essais.append(e)
        wheres[id(e)] = where
    chosen, coherent = resolve_ambiguity(essais, pages, base["societe"])
    if coherent and chosen is None:
        return _ambiguous_result({**base, "methode": "pypdfium2", "pages": where_all}, coherent, trace)
    trace.coherentes = coherent
    best = chosen or _best(essais)
    if best.figures.total_actif is None:
        result = _partial_scan_result(base, pages, where_all, trace)
        if result:
            return result

    def retenue(etat: str, page: int | None) -> PageEssayee | None:
        if page is None:
            return None
        if page in rang[etat]:
            return PageEssayee(page, rang[etat][page], round(score[etat][page], 4))
        return PageEssayee(page)

    trace.retenues = {e: retenue(e, p) for e, p in pages_retenues(best.figures).items()}
    return ReportResult(**base, methode=best.methode, pages=wheres[id(best)], figures=best.figures,
                        checks=best.checks, unite=best.figures.unite, reperage=trace)
