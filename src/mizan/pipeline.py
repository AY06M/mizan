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
from .locate import StatementPages, find_statement_pages, normalize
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


def analyse_report(path: str | Path, kind: str | None = None) -> ReportResult:
    path = Path(path)
    societe, annee, source_kind = identify(path)
    kind = kind or source_kind or "sociaux"

    # Tentative 1 : lecture rapide de tout le document.
    pages = read_pages(path)
    if is_scanned(pages):
        checks = [CheckResult(c.name, NON_VERIFIABLE, SCAN) for c in run_checks(Figures())]
        return ReportResult(
            file=path.name, societe=societe, annee=annee, nb_pages=len(pages),
            methode="pypdfium2", pages=StatementPages(), figures=Figures(),
            checks=checks, statut=SCAN,
        )
    where = find_statement_pages(pages)[kind]
    if not where.bilan:
        status = partial_scan_status(pages)
        if status:
            checks = [CheckResult(c.name, NON_VERIFIABLE, status) for c in run_checks(Figures())]
            return ReportResult(
                file=path.name, societe=societe, annee=annee, nb_pages=len(pages),
                methode="pypdfium2", pages=where, figures=Figures(),
                checks=checks, statut=status,
            )
    reader = PositionReader(path)
    figures = extract_figures(pages, where, reader)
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
            reread[p - 1] = read_page_layout(path, p)
        figures2 = extract_figures(reread, where, reader, {p: LECTURE_MISE_EN_PAGE for p in useful})
        checks2 = run_checks(figures2)
        merged = combine(figures, figures2)
        checks3 = run_checks(merged)
        if _score(checks3) > max(_score(checks), _score(checks2)):
            figures, checks, methode = merged, checks3, "pypdfium2 et pdfplumber (combinés)"
        elif _score(checks2) > _score(checks):
            figures, checks, methode = figures2, checks2, "pypdfium2 puis pdfplumber"

    return ReportResult(
        file=path.name,
        societe=societe,
        annee=annee,
        nb_pages=len(pages),
        methode=methode,
        pages=where,
        figures=figures,
        checks=checks,
        unite=figures.unite,
    )
