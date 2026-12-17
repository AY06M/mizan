"""Extraction des totaux du bilan et du résultat net (comptes sociaux, format CGNC).

Pour chaque chiffre, on garde la valeur de l'exercice (N), celle de l'exercice
précédent (N-1), la page et la ligne d'origine : chaque chiffre reste traçable.

Comment on reconnaît les lignes :
- l'actif : la ligne « TOTAL GÉNÉRAL » contient quatre montants, brut,
  amortissements et provisions, net de l'exercice, net de l'exercice précédent.
  On la reconnaît à l'égalité brut − amortissements = net ;
- le passif : la ligne « TOTAL GÉNÉRAL » contient deux montants, N et N-1 ;
- le résultat net du bilan : ligne « Résultat net de l'exercice » au passif ;
- le résultat net du CPC : ligne « XIII RÉSULTAT NET (XI - XII) », avec jusqu'à
  quatre colonnes : (1) opérations de l'exercice, (2) concernant les exercices
  précédents, (3) = (1) + (2) total de l'exercice, (4) exercice précédent.

Les montants sont lus dans l'unité de la page puis convertis en dirhams (voir
units.py). Le résultat net du bilan n'est retenu que sur la page du total de
l'actif ou la suivante : ailleurs, ce pourrait être un tableau de synthèse.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from .amounts import find_amounts
from .locate import StatementPages
from .units import A_CONFIRMER, FACTEURS, unit_of, units_announced

# Le bilan d'une société cotée dépasse toujours largement 100 000 DH ; ce seuil écarte les nombres parasites.
_MIN_TOTAL = 100_000
# Tolérance d'arrondi, en dirhams.
_TOL = 1.0

_ROMAN_SUM = r"\(?\s*I\s*\+\s*II\s*\+\s*III\s*\)?"
_TOTAL_LABEL = re.compile(
    rf"TOTAL\s*G[ÉE]N[ÉE]RAL\s*(?:{_ROMAN_SUM})?|TOTAL\s+(?:ACTIF|PASSIF)\s*{_ROMAN_SUM}",
    re.IGNORECASE,
)
_NET_INCOME_BILAN = re.compile(
    r"r[ée]sultat\s+net\s+de\s+l.?exercice\s*(?:\(\s*\d\s*\))?", re.IGNORECASE
)
_NET_INCOME_CPC = re.compile(
    r"(?:XIII|XVI|XII)\W{0,4}r[ée]sultat\s+net\s*(?:\([^)]*\))?"
    r"|r[ée]sultat\s+net\s*\(\s*(?:XI|XIV|total)[^)]*\)",
    re.IGNORECASE,
)
# Un « mot » d'au moins deux lettres marque la fin de la zone de montants d'un libellé.
_WORD = re.compile(r"[A-Za-zÀ-ÿ]{2,}")


@dataclass
class Value:
    """Un chiffre extrait, avec sa provenance."""

    n: float | None
    n1: float | None
    page: int
    line: str
    unite: str = ""  # unité dans laquelle le chiffre était écrit (vide : non converti)
    facteur: float = 1.0  # multiplicateur appliqué pour passer en dirhams


@dataclass
class Figures:
    """Chiffres clés extraits d'un rapport, pour un type de comptes."""

    total_actif: Value | None = None
    total_passif: Value | None = None
    resultat_net_bilan: Value | None = None
    resultat_net_cpc: Value | None = None
    cpc_colonnes_ok: bool | None = None  # (1) + (2) = (3) sur la ligne du résultat net
    unite: str | None = None  # unité des états, ou « mixte » si elle varie d'un chiffre à l'autre

    def values(self) -> list[Value]:
        return [v for v in (self.total_actif, self.total_passif,
                            self.resultat_net_bilan, self.resultat_net_cpc) if v is not None]


def amounts_after(line: str, end: int) -> list[float]:
    """Montants situés après un libellé, jusqu'au prochain mot."""
    rest = line[end:]
    stop = _WORD.search(rest)
    if stop:
        rest = rest[: stop.start()]
    return find_amounts(rest)


def _is_actif(values: list[float]) -> int | None:
    """Position k telle que brut − amortissements = net, ou None."""
    for k in range(len(values) - 2):
        brut, amort, net = values[k], values[k + 1], values[k + 2]
        if brut > 0 and abs(brut - amort - net) < _TOL:
            return k
    return None


def _closest(candidates: list[Value], anchor: int | None) -> Value | None:
    """Choisit la valeur la plus proche de la page du bilan (même page ou juste après)."""
    if not candidates:
        return None
    if anchor is None:
        return candidates[0]
    after = [c for c in candidates if c.page >= anchor]
    pool = after or candidates
    return min(pool, key=lambda c: abs(c.page - anchor))


def _page_factor(text: str) -> float:
    """Multiplicateur de l'unité annoncée sur la page (1 si rien ou si ambigu)."""
    announced = units_announced(text)
    return FACTEURS[announced.pop()] if len(announced) == 1 else 1.0


def _to_dirhams(value: Value, pages: list[str]) -> None:
    """Convertit un chiffre en dirhams selon l'unité de sa page, et la note."""
    value.unite = unit_of(pages[value.page - 1], value.line)
    value.facteur = FACTEURS[value.unite]
    if value.n is not None:
        value.n *= value.facteur
    if value.n1 is not None:
        value.n1 *= value.facteur


def extract_figures(pages: list[str], where: StatementPages) -> Figures:
    """Extrait les totaux du bilan et le résultat net à partir des pages repérées."""
    figures = Figures()
    actifs: list[Value] = []
    passifs: list[Value] = []
    net_bilan: list[Value] = []

    for page in where.bilan:
        factor = _page_factor(pages[page - 1])
        for line in pages[page - 1].splitlines():
            for match in _TOTAL_LABEL.finditer(line):
                values = [v for v in amounts_after(line, match.end()) if abs(v) * factor >= _MIN_TOTAL]
                if not values:
                    continue
                k = _is_actif(values)
                if k is not None:
                    n1 = values[k + 3] if len(values) > k + 3 else None
                    actifs.append(Value(values[k + 2], n1, page, line.strip()))
                    # Actif et passif parfois sur la même ligne, sans libellé entre les deux.
                    if len(values) >= k + 6:
                        passifs.append(Value(values[k + 4], values[k + 5], page, line.strip()))
                else:
                    n1 = values[1] if len(values) > 1 else None
                    passifs.append(Value(values[0], n1, page, line.strip()))
            match = _NET_INCOME_BILAN.search(line)
            if match:
                values = amounts_after(line, match.end())
                if values:
                    n1 = values[1] if len(values) > 1 else None
                    net_bilan.append(Value(values[0], n1, page, line.strip()))

    figures.total_actif = actifs[0] if actifs else None
    anchor = figures.total_actif.page if figures.total_actif else None
    figures.total_passif = _closest(passifs, anchor)
    # Ancrage : sans total de l'actif, le résultat du bilan n'est pas vérifiable.
    anchored = [v for v in net_bilan if anchor is not None and v.page in (anchor, anchor + 1)]
    figures.resultat_net_bilan = _closest(anchored, anchor)

    net_cpc: list[tuple[Value, bool | None]] = []
    for page in where.cpc:
        for line in pages[page - 1].splitlines():
            match = _NET_INCOME_CPC.search(line)
            if not match:
                continue
            values = amounts_after(line, match.end())
            if len(values) < 2:
                continue
            columns_ok = abs(values[0] + values[1] - values[2]) < _TOL if len(values) == 4 else None
            net_cpc.append((Value(values[-2], values[-1], page, line.strip()), columns_ok))
    chosen = _closest([v for v, _ in net_cpc], anchor)
    if chosen is not None:
        figures.resultat_net_cpc = chosen
        figures.cpc_colonnes_ok = next(ok for v, ok in net_cpc if v is chosen)

    for value in figures.values():
        _to_dirhams(value, pages)
    units = {v.unite for v in figures.values()}
    if A_CONFIRMER in units:
        figures.unite = A_CONFIRMER
    elif len(units) == 1:
        figures.unite = units.pop()
    else:
        figures.unite = "mixte" if units else None
    return figures
