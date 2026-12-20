"""Extraction des totaux du bilan et du résultat net (comptes sociaux, format CGNC).

Pour chaque chiffre, on garde la valeur de l'exercice (N), celle de l'exercice
précédent (N-1), la page et la ligne d'origine : chaque chiffre reste traçable.

Comment on reconnaît les lignes :
- l'actif : la ligne « TOTAL GÉNÉRAL » contient quatre montants, brut,
  amortissements et provisions, net de l'exercice, net de l'exercice précédent.
  On la reconnaît à l'égalité brut − amortissements = net ;
- le passif : la ligne « TOTAL GÉNÉRAL » contient deux montants, N et N-1 ;
- le résultat net du bilan : ligne « Résultat net de l'exercice » au passif
  (« Résultats net de l'exercice » accepté, règle à confirmer) ;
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

from .amounts import after_detached_dash, find_amounts, is_clean_except_dashes, is_clean_zone
from .locate import StatementPages, is_cgnc_passif, normalize
from .positions import AMBIGU, REGLE_EN_TETE_DATE, PositionReader, digits
from .units import A_CONFIRMER, FACTEURS, unit_of, units_announced

# Le bilan d'une société cotée dépasse toujours largement 100 000 DH ; ce seuil écarte les nombres parasites.
_MIN_TOTAL = 100_000
# Tolérance d'arrondi, en dirhams.
_TOL = 1.0

_ROMAN_SUM = r"\(?\s*I\s*\+\s*II\s*\+\s*III\s*\)?"
# « TOTAL - ACTIF », « TOTAL ACTIF », « TOTAL PASSIF » ne sont des totaux du bilan
# que s'ils ne sont suivis d'aucun qualificatif (« TOTAL ACTIF CIRCULANT » est
# une masse, pas le total).
_TOTAL_LABEL = re.compile(
    rf"TOTAL\s*G[ÉE]N[ÉE]RAL\s*(?:{_ROMAN_SUM})?"
    rf"|TOTAL\s*[-–]?\s*(?P<side>ACTIF|PASSIF)\s*(?:{_ROMAN_SUM})?(?!\s*[-–]?\s*[A-Za-zÀ-ÿ]{{2}})",
    re.IGNORECASE,
)
# « TOTAL I+II+III » seul (sans « GÉNÉRAL » ni « PASSIF ») : total du passif chez
# Disway. Accepté seulement sur une page de passif CGNC (capitaux propres et
# dettes) qui ne porte aucun autre total du passif. Vu chez une seule société.
_TOTAL_ROMAN_ONLY = re.compile(rf"TOTAL\s*{_ROMAN_SUM}", re.IGNORECASE)
REGLE_TOTAL_ROMAIN_SEUL = "libellé « TOTAL I+II+III » seul (à confirmer)"

# Le renvoi « (2) » qui suit parfois le libellé est absorbé ici : il n'est pas un montant.
# « Résultats net » (Microdata) : variante acceptée, à confirmer sur une deuxième société.
_NET_INCOME_BILAN = re.compile(
    r"r[ée]sultat(?P<pluriel>s?)\s+net(?:s?)\s+de\s+l.?exercice\s*(?:\(\s*\d\s*\))?", re.IGNORECASE
)
REGLE_LIBELLE_PLURIEL = "libellé « résultats nets » (à confirmer)"
_NET_INCOME_CPC = re.compile(
    r"(?:XIII|XVI|XII)\W{0,4}r[ée]sultat\s+net\s*(?:\([^)]*\))?"
    r"|r[ée]sultat\s+net\s*\(\s*(?:XI|XIV|total)[^)]*\)",
    re.IGNORECASE,
)
# Lignes de résultat et de total du CPC, numérotées par le modèle CGNC :
# III, VI, VII, X, XI, XIII, XIV, XV, XVI. Le libellé et son renvoi « (I-II) » sont absorbés.
_CPC_RESULT_LINE = re.compile(
    r"\b(?:III|VI|VII|X|XI|XIII|XIV|XV|XVI)\b\W{0,4}(?i:r[ée]sultat|total\s+des)[^0-9(\-]*(?:\([^)]*\))?"
)
# Colonnes (1) et (2) à zéro sur toutes les lignes de résultat : le CPC ne détaille
# pas les colonnes, (1) + (2) = (3) n'y est pas vérifiable. Vue chez une seule société.
REGLE_COLONNES_NON_DETAILLEES = "colonnes non détaillées sur les lignes de résultat"

# Méthodes de lecture enregistrées avec chaque chiffre.
LECTURE_RAPIDE = "pypdfium2"
LECTURE_MISE_EN_PAGE = "pdfplumber mise en page"
LECTURE_POSITIONS = "pdfplumber positions"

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
    lecture: str = ""  # « pypdfium2 », « pdfplumber mise en page » ou « pdfplumber positions »
    regles: str = ""  # règles de lecture des montants appliquées (positions.py), séparées par « ; »


@dataclass
class Figures:
    """Chiffres clés extraits d'un rapport, pour un type de comptes."""

    total_actif: Value | None = None
    total_passif: Value | None = None
    resultat_net_bilan: Value | None = None
    resultat_net_cpc: Value | None = None
    cpc_colonnes_ok: bool | None = None  # (1) + (2) = (3) sur la ligne du résultat net
    cpc_colonnes_non_detaillees: bool = False  # (1) = (2) = 0 sur toutes les lignes de résultat
    unite: str | None = None  # unité des états, ou « mixte » si elle varie d'un chiffre à l'autre

    def values(self) -> list[Value]:
        return [v for v in (self.total_actif, self.total_passif,
                            self.resultat_net_bilan, self.resultat_net_cpc) if v is not None]


def zone_after(line: str, end: int) -> str:
    """Zone des montants : après le libellé, jusqu'au prochain mot."""
    rest = line[end:]
    stop = _WORD.search(rest)
    return rest[: stop.start()] if stop else rest


def amounts_after(line: str, end: int) -> list[float]:
    """Montants situés après un libellé, jusqu'au prochain mot."""
    return find_amounts(zone_after(line, end))


@dataclass
class _Trace:
    """Comment une ligne a été lue : méthode et règles de lecture des montants."""

    lecture: str
    regles: set[str]

    def value(self, n: float | None, n1: float | None, page: int, line: str,
              *extra: str) -> Value:
        rules = self.regles | set(extra)
        return Value(n, n1, page, line.strip(), lecture=self.lecture,
                     regles=" ; ".join(sorted(rules)))


def _read_zone(line: str, match: re.Match, page: int, reader: PositionReader | None,
               trace: _Trace) -> tuple[list[float], list[int | None]] | None:
    """Montants d'une ligne et, si l'en-tête les donne, l'année de chaque colonne.

    Une zone que le texte brut ne lit pas sans ambiguïté est relue d'après la
    position des mots ; si la séparation reste incertaine, renvoie None.
    trace reçoit la méthode de lecture et les règles appliquées.
    """
    zone = zone_after(line, match.end())
    values = find_amounts(zone)
    if reader is None or not digits(zone) or is_clean_zone(zone):
        return values, [None] * len(values)
    trace.lecture = LECTURE_POSITIONS
    if is_clean_except_dashes(zone):
        # Seul le sens des tirets détachés est incertain : la position de chaque
        # tiret décide (signe collé ou cellule vide), les montants restent ceux du texte.
        flags = after_detached_dash(zone)
        kinds = reader.dashes(page, match.re, digits(zone), trace.regles)
        if kinds == AMBIGU or len(kinds) != sum(flags):
            trace.regles.add("séparation ambiguë")
            return None
        signs = iter(kinds)
        values = [-v if flag and next(signs) else v for v, flag in zip(values, flags)]
        return values, [None] * len(values)
    amounts = reader.amounts(page, match.re, digits(zone), trace.regles)
    if amounts == AMBIGU:
        trace.regles.add("séparation ambiguë")
        return None
    return [a.value for a in amounts], [a.year for a in amounts]


def _by_year(values: list[float], years: list[int | None]) -> tuple[float, float | None] | None:
    """(N, N-1) d'après les années des colonnes, si chaque montant en a une."""
    if not values or None in years:
        return None
    latest = max(years)
    n1 = next((v for v, y in zip(values, years) if y == latest - 1), None)
    return values[years.index(latest)], n1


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


def extract_figures(pages: list[str], where: StatementPages,
                    reader: PositionReader | None = None,
                    lecture: dict[int, str] | None = None) -> Figures:
    """Extrait les totaux du bilan et le résultat net à partir des pages repérées.

    reader, s'il est fourni, sert à relire d'après la position des mots les
    lignes dont les montants sont ambigus dans le texte brut. lecture donne,
    par page, la méthode qui a produit le texte (par défaut LECTURE_RAPIDE).
    """
    lecture = lecture or {}

    def trace(page: int) -> _Trace:
        return _Trace(lecture.get(page, LECTURE_RAPIDE), set())

    figures = Figures()
    actifs: list[Value] = []
    passifs: list[Value] = []
    net_bilan: list[Value] = []

    for page in where.bilan:
        factor = _page_factor(pages[page - 1])
        passifs_before = len(passifs)
        roman_only: list[Value] = []
        for line in pages[page - 1].splitlines():
            for match in _TOTAL_LABEL.finditer(line):
                t = trace(page)
                read = _read_zone(line, match, page, reader, t)
                if read is None:
                    continue
                kept = [(v, y) for v, y in zip(*read) if abs(v) * factor >= _MIN_TOTAL]
                values, years = [v for v, _ in kept], [y for _, y in kept]
                if not values:
                    continue
                side = (match.group("side") or "").upper()
                k = _is_actif(values) if side != "PASSIF" else None
                if k is not None:
                    n1 = values[k + 3] if len(values) > k + 3 else None
                    actifs.append(t.value(values[k + 2], n1, page, line))
                    # Actif et passif parfois sur la même ligne, sans libellé entre les deux.
                    if len(values) >= k + 6:
                        passifs.append(t.value(values[k + 4], values[k + 5], page, line))
                elif side != "ACTIF":
                    # Un « TOTAL ACTIF » sans la structure brut − amortissements = net
                    # du modèle CGNC n'est pas retenu, ni comme actif ni comme passif.
                    by_year = _by_year(values, years)
                    if by_year is not None:
                        passifs.append(t.value(*by_year, page, line, REGLE_EN_TETE_DATE))
                    else:
                        passifs.append(t.value(values[0], values[1] if len(values) > 1 else None, page, line))
            match = _TOTAL_ROMAN_ONLY.match(line.strip())
            if match:
                t = trace(page)
                t.regles.add(REGLE_TOTAL_ROMAIN_SEUL)
                stripped = line.strip()
                read = _read_zone(stripped, match, page, reader, t)
                values = [v for v in (read[0] if read else []) if abs(v) * factor >= _MIN_TOTAL]
                if values and _is_actif(values) is None:
                    roman_only.append(t.value(values[0], values[1] if len(values) > 1 else None,
                                              page, line))
            match = _NET_INCOME_BILAN.search(line)
            if match:
                t = trace(page)
                if match.group("pluriel"):
                    t.regles.add(REGLE_LIBELLE_PLURIEL)
                read = _read_zone(line, match, page, reader, t)
                if read is None:
                    net_bilan.append(t.value(None, None, page, line))
                elif read[0]:
                    values, years = read
                    by_year = _by_year(values, years)
                    if by_year is not None:
                        net_bilan.append(t.value(*by_year, page, line, REGLE_EN_TETE_DATE))
                    else:
                        net_bilan.append(t.value(values[0], values[1] if len(values) > 1 else None, page, line))
        if roman_only and len(passifs) == passifs_before and is_cgnc_passif(normalize(pages[page - 1])):
            passifs.append(roman_only[0])

    figures.total_actif = actifs[0] if actifs else None
    anchor = figures.total_actif.page if figures.total_actif else None
    figures.total_passif = _closest(passifs, anchor)
    # Ancrage : sans total de l'actif, le résultat du bilan n'est pas vérifiable.
    anchored = [v for v in net_bilan if anchor is not None and v.page in (anchor, anchor + 1)]
    figures.resultat_net_bilan = _closest(anchored, anchor)

    net_cpc: list[tuple[Value, bool | None, bool]] = []
    result_lines_zero: list[bool] = []  # (1) = (2) = 0, par ligne de résultat à quatre montants
    for page in where.cpc:
        for line in pages[page - 1].splitlines():
            result = _CPC_RESULT_LINE.search(line)
            if result:
                four = amounts_after(line, result.end())
                if len(four) == 4:
                    result_lines_zero.append(four[0] == 0 and four[1] == 0)
            match = _NET_INCOME_CPC.search(line)
            if not match:
                continue
            t = trace(page)
            read = _read_zone(line, match, page, reader, t)
            if read is None:
                net_cpc.append((t.value(None, None, page, line), None, False))
                continue
            values, years = read
            if len(values) < 2:
                continue
            by_year = _by_year(values, years)
            if by_year is not None:
                # En-tête daté (Maroc Telecom : 2020, 2019, 2018) : on suit les colonnes.
                net_cpc.append((t.value(*by_year, page, line, REGLE_EN_TETE_DATE), None, False))
                continue
            columns_ok = abs(values[0] + values[1] - values[2]) < _TOL if len(values) == 4 else None
            zero = len(values) == 4 and values[0] == 0 and values[1] == 0
            net_cpc.append((t.value(values[-2], values[-1], page, line), columns_ok, zero))
    chosen = _closest([v for v, _, _ in net_cpc], anchor)
    if chosen is not None:
        figures.resultat_net_cpc = chosen
        ok, zero = next((ok, zero) for v, ok, zero in net_cpc if v is chosen)
        # (1) + (2) = (3) n'est vérifié que si (1) ou (2) est rempli. Si le résultat net
        # n'est pas détaillé alors que d'autres lignes de résultat le sont, l'échec reste.
        if zero and result_lines_zero and all(result_lines_zero):
            figures.cpc_colonnes_ok = None
            figures.cpc_colonnes_non_detaillees = True
        else:
            figures.cpc_colonnes_ok = ok

    for value in figures.values():
        _to_dirhams(value, pages)
    figures.unite = report_unit(figures)
    return figures


def report_unit(figures: Figures) -> str | None:
    """Unité du rapport : « à confirmer » si un chiffre l'est, « mixte » si elles diffèrent."""
    units = {v.unite for v in figures.values()}
    if A_CONFIRMER in units:
        return A_CONFIRMER
    if len(units) == 1:
        return units.pop()
    return "mixte" if units else None
