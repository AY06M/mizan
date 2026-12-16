"""Analyse complète d'un rapport : lecture, repérage, extraction, contrôles.

C'est la première version de la boucle de l'agent : si les contrôles
comptables échouent avec la méthode rapide, on relit les pages concernées avec
une méthode plus fidèle à la mise en page, puis on garde le meilleur résultat.
La lecture de l'image de la page viendra comme troisième tentative.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from .checks import ECHEC, OK, CheckResult, run_checks
from .extract import Figures, extract_figures
from .locate import StatementPages, find_statement_pages, normalize
from .pdftext import read_page_layout, read_pages

_FILENAME = re.compile(r"^(?P<societe>.+?)_RFA_(?P<annee>\d{4})", re.IGNORECASE)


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


def parse_filename(path: Path) -> tuple[str, int | None]:
    """« Jet_Contractors_RFA_2025_compressed.pdf » donne (« Jet Contractors », 2025)."""
    match = _FILENAME.match(path.stem)
    if not match:
        return path.stem, None
    return match.group("societe").replace("_", " "), int(match.group("annee"))


def company_key(name: str) -> str:
    """Clé de regroupement insensible à la casse et à la ponctuation."""
    return re.sub(r"[^a-z0-9]", "", name.lower())


def _score(checks: list[CheckResult]) -> int:
    return sum(c.status == OK for c in checks)


def needs_retry(checks: list[CheckResult]) -> bool:
    """Relit les pages si un contrôle principal échoue ou si un contrôle est en échec."""
    return any(c.status != OK for c in checks[:2]) or any(
        c.status == ECHEC for c in checks
    )


def analyse_report(path: str | Path, kind: str = "sociaux") -> ReportResult:
    path = Path(path)
    societe, annee = parse_filename(path)

    # Tentative 1 : lecture rapide de tout le document.
    pages = read_pages(path)
    where = find_statement_pages(pages)[kind]
    figures = extract_figures(pages, where)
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
        figures2 = extract_figures(reread, where)
        checks2 = run_checks(figures2)
        if _score(checks2) > _score(checks):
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
    )
