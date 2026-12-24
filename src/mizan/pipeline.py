"""Analyse complète d'un rapport : lecture, repérage, extraction, contrôles.

C'est la première version de la boucle de relecture : si les contrôles
comptables échouent avec la méthode rapide, on relit les pages concernées avec
une méthode plus fidèle à la mise en page, puis on garde le meilleur résultat.
La lecture de l'image de la page viendra comme troisième tentative.
"""

from __future__ import annotations

import copy
import csv
import itertools
import re
from dataclasses import asdict, dataclass, field
from functools import lru_cache
from pathlib import Path

from .chiffres_cles import extraire_pdf
from .checks import EGALITE_MIXTE, ECHEC, NON_VERIFIABLE, OK, CheckResult, retenir_confirmes, run_checks
from .extract import (LECTURE_MISE_EN_PAGE, LECTURE_OCR, LECTURE_QWEN, TOL_CENTIME, Figures,
                      extract_figures, moities_actif_de, report_unit)
from .locate import StatementPages, classify_page, find_statement_pages, normalize
from .pdftext import read_pages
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

# Classifieur : pages essayées pour chaque état, les mieux classées, de
# probabilité supérieure à SEUIL_CANDIDAT, au plus CANDIDATS_PAR_ETAT ; à défaut,
# la meilleure seule.
CANDIDATS_PAR_ETAT = 3
SEUIL_CANDIDAT = 0.5

# Sécurité commune aux deux modes : deux jeux de pages qui passent les contrôles
# avec des chiffres différents (comptes sociaux et comptes d'une filiale, par
# exemple) ne sont pas départagés : le rapport est non vérifiable. La présence du
# nom de l'émetteur dans l'en-tête des pages est seulement affichée.
ETATS_AMBIGUS = "non vérifiable : plusieurs jeux d'états cohérents"

# Lecture par l'image tentée sans qu'aucun contrôle principal passe : le statut
# le dit, avec les pages lues et la raison (détail des deux contrôles principaux).
OCR_SANS_OK = "lecture par l'image sans contrôle principal OK"

# Lignes du haut de page lues comme en-tête (même convention que classify_page).
LIGNES_EN_TETE = 10

# Second lecteur d'images (étape E4), désactivé par défaut.
SECOND_QWEN = "qwen"
FIGURES_PRINCIPALES = ("total_actif", "total_passif", "resultat_net_bilan", "resultat_net_cpc")
ACCORD_NON_PROBANT = "accord des deux lecteurs : affiché, ne vaut pas confirmation"


@dataclass
class SecondLecteur:
    """Traçabilité du second lecteur : appel, pages, chiffres retenus, égalités, accords."""

    lecteur: str
    appele: bool = False
    raison: str = ""
    pages_envoyees: list[int] = field(default_factory=list)
    pages_lues: list[int] = field(default_factory=list)
    message: str = ""  # indisponibilité d'Ollama, pages absentes du cache
    retenus: list[str] = field(default_factory=list)  # chiffres retenus lus par le second lecteur
    egalites_mixtes: list[str] = field(default_factory=list)  # contrôles OK entre docTR et Qwen
    accords: list[str] = field(default_factory=list)  # même chiffre lu par les deux lecteurs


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
    combinaisons_securite: int = 0  # jeux essayés seulement pour chercher un second jeu cohérent
    coherentes: list[str] = field(default_factory=list)  # jeux de pages qui passent, chiffres distincts
    ocr_pages: list[int] = field(default_factory=list)  # pages scannées lues par l'image (docTR)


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
    second_lecteur: SecondLecteur | None = None
    # Étape F2 : les 14 chiffres clés, ancrés sur les chiffres principaux confirmés.
    chiffres_cles: list = field(default_factory=list)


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
        cpc_colonnes_ecart=income.cpc_colonnes_ecart,
        ocr_ecarts={k: v for k, v in (
            ("bilan", balance.ocr_ecarts.get("bilan")),
            ("resultat_n", income.ocr_ecarts.get("resultat_n")),
            ("resultat_n1", income.ocr_ecarts.get("resultat_n1"))) if v is not None},
        ocr_confirmation={k: v for k, v in (
            ("bilan", balance.ocr_confirmation.get("bilan")),
            ("resultat_n", income.ocr_confirmation.get("resultat_n")),
            ("resultat_n1", income.ocr_confirmation.get("resultat_n1"))) if v is not None},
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

    def __init__(self, path: Path, pages: list[str], ocr: set[int] | None = None):
        self.path = path
        self.pages = pages
        self.ocr = ocr or set()  # pages scannées : lues par l'image à DPI_EXTRACTION
        self.reader = PositionReader(path)
        self._done: dict[tuple, tuple[Figures, list[CheckResult], str]] = {}

    def ocr_rows(self, where: StatementPages) -> dict[int, list[list[dict]]]:
        if not self.ocr:
            return {}
        from .ocr import DPI_EXTRACTION, read_page
        return {p: read_page(self.path, p, DPI_EXTRACTION)
                for p in sorted(set(where.bilan + where.cpc) & self.ocr)}

    def extract(self, pages: list[str], where: StatementPages,
                lecture: dict[int, str] | None = None) -> Figures:
        rows = self.ocr_rows(where)
        lecture = {**{p: LECTURE_OCR for p in rows}, **(lecture or {})}
        return extract_figures(pages, where, self.reader, lecture, rows)

    def close(self) -> None:
        self.reader.close()

    def run(self, where: StatementPages) -> tuple[Figures, list[CheckResult], str]:
        key = (tuple(where.bilan), tuple(where.cpc))
        if key not in self._done:
            self._done[key] = self._run(where)
        return self._done[key]

    def _run(self, where: StatementPages) -> tuple[Figures, list[CheckResult], str]:
        pages = self.pages
        figures = self.extract(pages, where)
        checks = run_checks(figures)
        methode = "pypdfium2"
        if set(where.bilan + where.cpc) & self.ocr:
            methode = f"pypdfium2 et {LECTURE_OCR}"

        # Tentative 2 : si un contrôle principal échoue ou si un contrôle est en échec,
        # on relit les pages utiles en respectant la mise en page.
        if needs_retry(checks):
            reread = list(pages)
            useful = [
                p for p in sorted(set(where.bilan + where.cpc))
                if re.search(r"TOTAL|RESULTAT NET", normalize(pages[p - 1])) and p not in self.ocr
            ]
            for p in useful:
                reread[p - 1] = self.reader.layout(p)
            figures2 = self.extract(reread, where, {p: LECTURE_MISE_EN_PAGE for p in useful})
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


def resolve_ambiguity(essais: list[_Essai], pages: list[str], issuer: str) -> list[str]:
    """Descriptions des jeux cohérents aux chiffres distincts, s'il y en a plusieurs.

    Liste vide : au plus un jeu de chiffres cohérent, pas d'ambiguïté. Sinon le
    rapport est non vérifiable ; pour chaque jeu, le nombre de pages dont
    l'en-tête porte le nom de l'émetteur est affiché, sans servir à décider.
    """
    groups: dict[tuple, list[_Essai]] = {}
    for e in essais:
        if passes(e.checks):
            groups.setdefault(signature(e.figures), []).append(e)
    if len(groups) < 2:
        return []
    out = []
    for g in groups.values():
        e = _best(g)
        n = issuer_pages(e.figures, pages, issuer)
        out.append(f"{describe_pages(e.figures)} ({n} en-tête(s) au nom de l'émetteur)")
    return out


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
                   reperage: str = REPERAGE_CLASSIFIEUR, classifier=None,
                   second_lecteur: str | None = None) -> ReportResult:
    """Analyse un rapport, puis extrait les chiffres clés (étape F2, pages avec texte).

    Les chiffres clés ne modifient ni les chiffres principaux ni leurs contrôles.
    """
    result = _analyse_principal(path, kind, reperage, classifier, second_lecteur)
    result.chiffres_cles = extraire_pdf(Path(path), asdict(result.figures),
                                        [asdict(c) for c in result.checks])
    return result


def _analyse_principal(path: str | Path, kind: str | None = None,
                       reperage: str = REPERAGE_CLASSIFIEUR, classifier=None,
                       second_lecteur: str | None = None) -> ReportResult:
    """Analyse principale d'un rapport : totaux du bilan, résultat net, contrôles.

    reperage : « classifieur » (par défaut depuis la v0.5) ou « regles ». classifier : un
    PageClassifier déjà chargé (sinon le modèle de models/ est chargé). second_lecteur :
    « qwen » pour relire avec Qwen les pages d'états lues par docTR quand un chiffre
    principal manque ou n'est pas confirmé (désactivé par défaut).
    """
    path = Path(path)
    societe, annee, source_kind = identify(path)
    kind = kind or source_kind or "sociaux"

    # Tentative 1 : lecture rapide de tout le document.
    pages = read_pages(path)
    base = dict(file=path.name, societe=societe, annee=annee, nb_pages=len(pages))
    if is_scanned(pages):
        checks = [CheckResult(c.name, NON_VERIFIABLE, SCAN) for c in run_checks(Figures())]
        result = ReportResult(**base, methode="pypdfium2", pages=StatementPages(),
                              figures=Figures(), checks=checks, statut=SCAN,
                              reperage=Reperage(mode=reperage))
    else:
        result = _analyse(path, pages, base, kind, reperage, classifier)
    if not _needs_ocr(result, pages):
        return result
    from .ocr import DPI_REPERAGE, ocr_available, page_text, read_page
    if not ocr_available():
        return result  # sans l'extra [ocr] : le statut « scanné » reste
    # Lecture par l'image, passe 1 : texte OCR des pages scannées (DPI_REPERAGE),
    # pour que le repérage trouve les états ; passe 2 dans _Extracteur.
    ocr = {i + 1 for i, text in enumerate(pages) if len(text.strip()) < SEUIL_SCAN}
    pages_ocr = [page_text(read_page(path, i + 1, DPI_REPERAGE)) if i + 1 in ocr else text
                 for i, text in enumerate(pages)]
    out = _analyse(path, pages_ocr, base, kind, reperage, classifier, ocr)
    out.reperage.ocr_pages = sorted(ocr & (set(out.pages.bilan) | set(out.pages.cpc)))
    if out.statut == ANALYSE and not any(out.checks[i].status == OK for i in _PRINCIPAUX):
        out.statut = ocr_status(out, sorted(ocr))
    brut = copy.deepcopy(out.figures)
    retenir_confirmes(out.figures, out.checks)
    if second_lecteur == SECOND_QWEN:
        _second_lecteur(path, pages_ocr, out, brut)
    return out


def _manquants(fig: Figures) -> list[str]:
    """Colonnes des chiffres principaux absentes (non lues, ou écartées faute de confirmation)."""
    out = []
    for nom in FIGURES_PRINCIPALES:
        v = getattr(fig, nom)
        for col, lab in (("n", "N"), ("n1", "N-1")):
            if v is None or getattr(v, col) is None:
                out.append(f"{nom} {lab}")
    return out


def _assemble(choix: dict[str, str | None], sources: dict[str, Figures]) -> Figures:
    """Jeu de chiffres pris chacun chez un lecteur, avec les confirmations de ce lecteur.

    Le calcul qui confirme l'actif (brut − amortissements = net) suit le total de
    l'actif ; celui qui confirme le résultat net (résultat avant impôts − impôts) et
    les colonnes du CPC suivent le résultat net du CPC.
    """
    fig = Figures()
    for nom, src in choix.items():
        setattr(fig, nom, copy.deepcopy(getattr(sources[src], nom)) if src else None)
    actif = sources[choix["total_actif"] or "doctr"]
    cpc = sources[choix["resultat_net_cpc"] or "doctr"]
    for key, src in (("bilan", actif), ("resultat_n", cpc), ("resultat_n1", cpc)):
        if key in src.ocr_confirmation:
            fig.ocr_confirmation[key] = src.ocr_confirmation[key]
        if key in src.ocr_ecarts:
            fig.ocr_ecarts[key] = src.ocr_ecarts[key]
    fig.cpc_colonnes_ok = cpc.cpc_colonnes_ok
    fig.cpc_colonnes_non_detaillees = cpc.cpc_colonnes_non_detaillees
    fig.cpc_colonnes_ecart = cpc.cpc_colonnes_ecart
    fig.unite = report_unit(fig)
    return fig


def _second_lecteur(path: Path, pages: list[str], out: ReportResult, brut: Figures) -> None:
    """Relit avec Qwen les pages d'états lues par docTR, si un chiffre principal manque.

    Un chiffre de docTR confirmé reste. Pour chaque autre chiffre principal, on
    essaie le chiffre lu par docTR et celui lu par Qwen : on garde le jeu qui
    confirme le plus de colonnes avec les mêmes confirmations qu'en OCR (au centime
    pour des chiffres avec centimes), à égalité celui qui prend le moins à Qwen.
    Une égalité entre un chiffre de docTR et un de Qwen est acceptée et tracée ;
    l'accord des deux lecteurs sur un même chiffre est affiché, sans valoir
    confirmation.
    """
    from . import second_lecteur as qwen
    from .ocr import DPI_EXTRACTION, read_page

    info = SecondLecteur(lecteur=SECOND_QWEN)
    out.second_lecteur = info
    manquants = _manquants(out.figures)
    if not manquants:
        info.raison = "chiffres principaux tous confirmés après docTR"
        return
    etats = out.reperage.ocr_pages if out.reperage else []
    if not etats:
        info.raison = "aucune page d'état lue par l'image"
        return
    info.appele = True
    info.raison = "manquants ou non confirmés après docTR : " + ", ".join(manquants)
    info.pages_envoyees = list(etats)
    lignes, hors_cache = {}, []
    for p in etats:
        try:
            r = qwen.lire_page(path, p)
        except qwen.Indisponible as exc:
            info.message = f"second lecteur indisponible ({exc}) : docTR seul"
            break
        if r is None:
            hors_cache.append(p)
        else:
            lignes[p] = r
    if hors_cache:
        info.message = f"pages absentes du cache, non lues : {_ranges(hors_cache)}"
    info.pages_lues = sorted(lignes)
    if not lignes:
        return
    doctr = {p: read_page(path, p, DPI_EXTRACTION) for p in etats}
    reader = PositionReader(path)
    try:
        fq = extract_figures(pages, out.pages, reader, {p: LECTURE_QWEN for p in lignes},
                             {**doctr, **lignes}, {p: moities_actif_de(doctr[p]) for p in lignes})
    finally:
        reader.close()

    sources = {"doctr": brut, "qwen": fq}
    choix: dict[str, list[str | None]] = {}
    for nom in FIGURES_PRINCIPALES:
        if f"{nom} N" not in manquants and f"{nom} N-1" not in manquants:
            choix[nom] = ["doctr"]
            continue
        c: list[str | None] = ["doctr"] if getattr(brut, nom) is not None else []
        q = getattr(fq, nom)
        if q is not None and q.lecture == LECTURE_QWEN:
            c.append("qwen")
        choix[nom] = c or [None]
    meilleur = None
    for combo in itertools.product(*(choix[n] for n in FIGURES_PRINCIPALES)):
        sel = dict(zip(FIGURES_PRINCIPALES, combo))
        fig = _assemble(sel, sources)
        checks = run_checks(fig)
        retenir_confirmes(fig, checks)
        score = (2 * len(FIGURES_PRINCIPALES) - len(_manquants(fig)), -combo.count("qwen"))
        if meilleur is None or score > meilleur[0]:
            meilleur = (score, fig, checks, sel)
    _, fig, checks, sel = meilleur
    out.figures, out.checks = fig, checks
    for nom, src in sel.items():
        v = getattr(fig, nom)
        if src == "qwen" and v is not None:
            info.retenus += [f"{nom} {lab}" for col, lab in (("n", "N"), ("n1", "N-1"))
                             if getattr(v, col) is not None]
    info.egalites_mixtes = [c.name for c in checks if c.status == OK and EGALITE_MIXTE in c.detail]
    for nom in FIGURES_PRINCIPALES:
        d, q = getattr(brut, nom), getattr(fq, nom)
        if d is None or q is None or q.lecture != LECTURE_QWEN:
            continue
        for col, lab in (("n", "N"), ("n1", "N-1")):
            x, y = getattr(d, col), getattr(q, col)
            if x is not None and y is not None and abs(x - y) <= TOL_CENTIME:
                info.accords.append(f"{nom} {lab} = {x:,.2f}".replace(",", " "))
    if info.retenus:
        out.methode = f"{out.methode} ; second lecteur {LECTURE_QWEN}"
    if out.statut.startswith(OCR_SANS_OK) and any(checks[i].status == OK for i in _PRINCIPAUX):
        out.statut = ANALYSE


def _ranges(pages: list[int]) -> str:
    out, start = [], None
    for i, p in enumerate(pages):
        start = p if start is None else start
        if i + 1 == len(pages) or pages[i + 1] != p + 1:
            out.append(f"{start}-{p}" if p != start else str(p))
            start = None
    return ", ".join(out)


def ocr_status(result: ReportResult, scanned: list[int]) -> str:
    """Statut d'un rapport lu par l'image sans contrôle principal OK : pages et raison."""
    lues = f"pages lues à 150 DPI : {_ranges(scanned)}"
    etats = result.reperage.ocr_pages
    lues += (f" ; états lus à 300 DPI : {_ranges(etats)}" if etats
             else " ; aucune page scannée retenue pour les états")
    raisons = " ; ".join(dict.fromkeys(f"{c.name} : {c.detail}" for c in result.checks[:2]))
    return f"{OCR_SANS_OK} ({lues}) : {raisons}"


def _analyse(path, pages, base, kind, reperage, classifier, ocr=None) -> ReportResult:
    if reperage == REPERAGE_CLASSIFIEUR:
        return _analyse_classifier(path, pages, base, kind, classifier, ocr)
    return _analyse_rules(path, pages, base, kind, ocr)


def _needs_ocr(result: ReportResult, pages: list[str]) -> bool:
    """Lecture par l'image, seulement dans deux cas :

    - un état manque (document ou états scannés, ou aucune page repérée pour le
      bilan ou pour le CPC : Colorado en mode règles) et le document a des pages
      scannées ;
    - un chiffre principal manque et une page d'état retenue, ou sa voisine, est
      scannée (ALM : CPC commencé p. 27 en texte, résultat net p. 28 scannée).

    Des états lus sur des pages avec texte ne déclenchent pas l'OCR à cause de
    pages scannées ailleurs dans le rapport (Addoha : 58 pages lues pour rien).
    """
    scanned = {i + 1 for i, t in enumerate(pages) if len(t.strip()) < SEUIL_SCAN}
    if not scanned:
        return False
    if result.statut == SCAN or result.statut.startswith(SCAN_PARTIEL):
        return True
    if result.statut != ANALYSE:
        return False
    f = result.figures
    if None not in (f.total_actif, f.total_passif, f.resultat_net_bilan, f.resultat_net_cpc):
        return False
    if not result.pages.bilan or not result.pages.cpc:
        return True
    etats = set(result.pages.bilan) | set(result.pages.cpc)
    voisines = etats | {p - 1 for p in etats} | {p + 1 for p in etats}
    return bool(voisines & scanned)


def _partial_scan_result(base: dict, pages: list[str], where: StatementPages,
                         reperage: Reperage) -> ReportResult | None:
    status = partial_scan_status(pages)
    if not status:
        return None
    checks = [CheckResult(c.name, NON_VERIFIABLE, status) for c in run_checks(Figures())]
    return ReportResult(**base, methode="pypdfium2", pages=where, figures=Figures(),
                        checks=checks, statut=status, reperage=reperage)


def _security_sets(extracteur: "_Extracteur", pages: list[str], actif_pages: list[int],
                   passif_pages: list[int], cpc_pages: list[int],
                   skip: set[tuple] | None = None) -> list["_Essai"]:
    """Jeux formés des pages candidates qui portent un total de l'actif, un total
    du passif ou le résultat net du CPC (lecture du texte, page par page).

    Ils servent à chercher un second jeu cohérent aux chiffres différents. Les
    jeux de skip (bilan, CPC) sont déjà essayés et ne sont pas refaits.
    """
    single = {p: extracteur.extract(pages, StatementPages(bilan=[p]))
              for p in sorted(set(actif_pages) | set(passif_pages))}
    actifs = [p for p in actif_pages if single[p].total_actif is not None]
    passifs = [p for p in passif_pages if single[p].total_passif is not None]
    cpcs = [p for p in cpc_pages
            if extracteur.extract(pages, StatementPages(cpc=[p])).resultat_net_cpc is not None]
    skip = skip or set()
    out = []
    for where, _ in _combinations(actifs, passifs, cpcs):
        if (tuple(where.bilan), tuple(where.cpc)) in skip:
            continue
        out.append(_Essai(*extracteur.run(where)))
    return out


def _analyse_rules(path: Path, pages: list[str], base: dict, kind: str,
                   ocr: set[int] | None = None) -> ReportResult:
    where = find_statement_pages(pages)[kind]
    trace = Reperage(mode=REPERAGE_REGLES, essayees={
        "bilan": [PageEssayee(p) for p in where.bilan],
        "cpc": [PageEssayee(p) for p in where.cpc],
    })
    if not where.bilan:
        result = _partial_scan_result(base, pages, where, trace)
        if result:
            return result
    extracteur = _Extracteur(path, pages, ocr)
    try:
        return _rules_sets(extracteur, pages, base, where, trace)
    finally:
        extracteur.close()


def _rules_sets(extracteur: "_Extracteur", pages: list[str], base: dict,
                where: StatementPages, trace: Reperage) -> ReportResult:
    figures, checks, methode = extracteur.run(where)
    primary = _Essai(figures, checks, methode)

    # Sécurité : d'autres jeux de pages repérées passent-ils aussi les contrôles
    # avec d'autres chiffres ?
    extra = _security_sets(extracteur, pages, where.bilan, where.bilan, where.cpc)
    essais = [primary] + extra
    trace.combinaisons = 1 + len(extra)
    trace.combinaisons_securite = len(extra)
    coherent = resolve_ambiguity(essais, pages, base["societe"])
    if coherent:
        return _ambiguous_result({**base, "methode": methode, "pages": where}, coherent, trace)
    trace.retenues = {e: (PageEssayee(p) if p else None)
                      for e, p in pages_retenues(primary.figures).items()}
    return ReportResult(**base, methode=primary.methode, pages=where, figures=primary.figures,
                        checks=primary.checks, unite=primary.figures.unite, reperage=trace)


def _analyse_classifier(path: Path, pages: list[str], base: dict, kind: str,
                        classifier, ocr: set[int] | None = None) -> ReportResult:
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
    top = {e: [p for p, x in ordre[e][:CANDIDATS_PAR_ETAT] if x > SEUIL_CANDIDAT] or
              [p for p, _ in ordre[e][:1]] for e in ETATS}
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

    # Sécurité : la recherche d'un second jeu cohérent porte sur toutes les pages
    # de probabilité supérieure au seuil, sans la limite de CANDIDATS_PAR_ETAT
    # (Risma : des états d'une autre entité au même modèle ont le même texte, donc
    # la même probabilité, et la coupure aux 3 premières les laisse au hasard).
    large = {e: [p for p, x in ordre[e] if x > SEUIL_CANDIDAT] for e in ETATS}
    extracteur = _Extracteur(path, pages, ocr)
    essais, wheres = [], {}
    try:
        for where, r in combos:
            e = _Essai(*extracteur.run(where), rangs=r)
            essais.append(e)
            wheres[id(e)] = where
        tried = {(tuple(w.bilan), tuple(w.cpc)) for w, _ in combos}
        extra = _security_sets(extracteur, pages, large["actif"], large["passif"], large["cpc"], tried)
    finally:
        extracteur.close()
    trace.combinaisons = len(combos) + len(extra)
    trace.combinaisons_securite = len(extra)
    coherent = resolve_ambiguity(essais + extra, pages, base["societe"])
    if coherent:
        return _ambiguous_result({**base, "methode": "pypdfium2", "pages": where_all}, coherent, trace)
    best = _best(essais)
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
