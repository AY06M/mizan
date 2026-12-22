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
from dataclasses import dataclass, field

from .amounts import (REGLE_POINT_DECIMAL, after_detached_dash, find_amounts, has_decimal_point,
                      is_clean_except_dashes, is_clean_zone)
from .locate import _CGNC_ACTIF, StatementPages, is_cgnc_passif, normalize
from .positions import _PIECE, AMBIGU, REGLE_EN_TETE_DATE, PositionReader, digits, segment
from .units import A_CONFIRMER, FACTEURS, unit_of, units_announced

# Le bilan d'une société cotée dépasse toujours largement 100 000 DH ; ce seuil écarte les nombres parasites.
_MIN_TOTAL = 100_000
# Tolérance d'arrondi, en dirhams.
_TOL = 1.0
# Chiffres lus par l'image : les égalités et les calculs de confirmation doivent tenir
# au centime près (étape E4). Tout écart non nul laisse le contrôle non vérifiable,
# avec l'écart.
TOL_CENTIME = 0.005
CALCUL_LIGNE_ACTIF = "brut − amortissements = net"
CALCUL_COLONNES = "(1) + (2) = (3)"


def tolerance(centimes: bool) -> float:
    """Écart accepté : au centime pour un chiffre lu par l'image avec centimes, sinon _TOL."""
    return TOL_CENTIME if centimes else _TOL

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
    confiance: float | None = None  # lecture OCR : plus faible confiance des mots du montant
    centimes: bool = False  # lecture par l'image : un des montants utilisés est écrit avec centimes
    ecarts: dict[str, float] = field(default_factory=dict)  # écart de chaque calcul de la ligne


@dataclass
class Figures:
    """Chiffres clés extraits d'un rapport, pour un type de comptes."""

    total_actif: Value | None = None
    total_passif: Value | None = None
    resultat_net_bilan: Value | None = None
    resultat_net_cpc: Value | None = None
    cpc_colonnes_ok: bool | None = None  # (1) + (2) = (3) sur la ligne du résultat net
    cpc_colonnes_non_detaillees: bool = False  # (1) = (2) = 0 sur toutes les lignes de résultat
    cpc_colonnes_ecart: float | None = None  # |(1) + (2) − (3)| sur la ligne du résultat net
    unite: str | None = None  # unité des états, ou « mixte » si elle varie d'un chiffre à l'autre
    # Lecture OCR : contrôles arithmétiques sur d'autres nombres (clés « bilan »,
    # « resultat_n », « resultat_n1 »), vrais s'ils confirment la lecture.
    ocr_confirmation: dict[str, bool] = field(default_factory=dict)
    # Écart du calcul de confirmation quand il ne tient pas au centime (même clés).
    ocr_ecarts: dict[str, float] = field(default_factory=dict)
    # Chiffres lus par OCR qu'aucun calcul ni contrôle OK ne confirme : gardés à
    # part (chiffre, colonne, valeur, page, confiance, ligne), hors de tout score.
    non_confirmes: list[dict] = field(default_factory=list)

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
    if has_decimal_point(zone):
        trace.regles.add(REGLE_POINT_DECIMAL)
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
                    lecture: dict[int, str] | None = None,
                    ocr_rows: dict[int, list[list[dict]]] | None = None,
                    moities_actif: dict[int, set[int]] | None = None) -> Figures:
    """Extrait les totaux du bilan et le résultat net à partir des pages repérées.

    reader, s'il est fourni, sert à relire d'après la position des mots les
    lignes dont les montants sont ambigus dans le texte brut. lecture donne,
    par page, la méthode qui a produit le texte (par défaut LECTURE_RAPIDE).
    ocr_rows donne, pour les pages scannées lues par l'image, les lignes de mots
    de l'OCR : ces pages sont lues par _ocr_lines (libellés approchés, format).
    Leur lecteur est donné par lecture (LECTURE_OCR par défaut, ou LECTURE_QWEN).
    moities_actif donne, par double page, les moitiés qui portent l'actif ; à
    défaut, elles sont déduites des lignes elles-mêmes (moities_actif_de).
    """
    lecture = lecture or {}
    ocr_rows = ocr_rows or {}
    moities_actif = moities_actif or {}

    def lecteur(page: int) -> str:
        return lecture[page] if lecture.get(page) in LECTURES_IMAGE else LECTURE_OCR
    ocr_cpc: dict[int, dict[str, list[tuple[float, float | None]]]] = {}

    def trace(page: int) -> _Trace:
        return _Trace(lecture.get(page, LECTURE_RAPIDE), set())

    figures = Figures()
    actifs: list[Value] = []
    passifs: list[Value] = []
    net_bilan: list[Value] = []

    for page in where.bilan:
        factor = _page_factor(pages[page - 1])
        if page in ocr_rows:
            _ocr_bilan(ocr_rows[page], page, factor, actifs, passifs, net_bilan, lecteur(page),
                       moities_actif.get(page))
            continue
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
        if page in ocr_rows:
            ocr_cpc[page] = _ocr_cpc(ocr_rows[page], page, net_cpc, result_lines_zero, lecteur(page))
            continue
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
            v = t.value(values[-2], values[-1], page, line)
            if len(values) == 4:
                v.ecarts[CALCUL_COLONNES] = abs(values[0] + values[1] - values[2])
            net_cpc.append((v, columns_ok, zero))
    chosen = _closest([v for v, _, _ in net_cpc], anchor)
    if chosen is not None:
        figures.resultat_net_cpc = chosen
        figures.cpc_colonnes_ecart = chosen.ecarts.get(CALCUL_COLONNES)
        ok, zero = next((ok, zero) for v, ok, zero in net_cpc if v is chosen)
        # (1) + (2) = (3) n'est vérifié que si (1) ou (2) est rempli. Si le résultat net
        # n'est pas détaillé alors que d'autres lignes de résultat le sont, l'échec reste.
        if zero and result_lines_zero and all(result_lines_zero):
            figures.cpc_colonnes_ok = None
            figures.cpc_colonnes_non_detaillees = True
        else:
            figures.cpc_colonnes_ok = ok

    if any(v.lecture in LECTURES_IMAGE for v in figures.values()):
        figures.ocr_confirmation, figures.ocr_ecarts = _ocr_confirmation(figures, ocr_cpc)
    for value in figures.values():
        _to_dirhams(value, pages)
    figures.unite = report_unit(figures)
    return figures


# --- Pages lues par l'image (OCR) -------------------------------------------------

LECTURE_OCR = "ocr-doctr"
LECTURE_QWEN = "ocr-qwen"  # second lecteur (option --second-lecteur qwen, étape E4)
LECTURES_IMAGE = (LECTURE_OCR, LECTURE_QWEN)
REGLE_LIBELLE_OCR = "libellé OCR approché"
REGLE_FORMAT_OCR = "format OCR invalide"

# Libellés de référence, par état. Les libellés voisins sont là pour que chaque
# ligne reçoive le plus proche (un « résultat non courant » n'est pas un
# « résultat net »).
_OCR_BILAN = {
    "total": "TOTAL GENERAL", "total_actif": "TOTAL ACTIF", "total_passif": "TOTAL PASSIF",
    "rn": "RESULTAT NET DE L EXERCICE",
    "_instance": "RESULTATS NETS EN INSTANCE D AFFECTATION",
    "_capitaux": "TOTAL DES CAPITAUX PROPRES", "_t1": "TOTAL I", "_t2": "TOTAL II",
    "_t3": "TOTAL III", "_report": "REPORT A NOUVEAU",
}
_OCR_CPC = {
    "rn": "RESULTAT NET", "rai": "RESULTAT AVANT IMPOTS", "impots": "IMPOTS SUR LES RESULTATS",
    "_exploitation": "RESULTAT D EXPLOITATION", "_financier": "RESULTAT FINANCIER",
    "_courant": "RESULTAT COURANT", "_non_courant": "RESULTAT NON COURANT",
    "_produits": "TOTAL DES PRODUITS", "_charges": "TOTAL DES CHARGES",
}
_FOOTNOTE = re.compile(r"\(\d{1,2}\)")
_DASHES = {"-", "–", "—", "−"}


def _is_amount_word(text: str) -> bool:
    return bool(_PIECE.fullmatch(text)) and not _FOOTNOTE.fullmatch(text)


def format_ok(pieces: list[str]) -> bool:
    """Montant écrit avec séparateurs : premier groupe de 1 à 3 chiffres, puis groupes de 3."""
    groups = [re.sub(r"[^\d,]", "", p).split(",")[0] for p in pieces]
    groups = [g for g in groups if g]
    if len(groups) <= 1:
        return True  # sans séparateurs : rien à vérifier
    return 1 <= len(groups[0]) <= 3 and all(len(g) == 3 for g in groups[1:])


def _ocr_line(row: list[dict], refs: dict[str, str]):
    """(clé du libellé, montants, mots de la zone, texte) d'une ligne OCR, ou None."""
    from .ocr import classe_libelle, row_text

    start = next((i for i, w in enumerate(row) if _is_amount_word(w["text"])), None)
    if start is None:
        return None
    if start > 0 and row[start - 1]["text"] in _DASHES:
        start -= 1
    key = classe_libelle(" ".join(w["text"] for w in row[:start]), refs)
    if key is None or key.startswith("_"):
        return None
    zone = []
    for w in row[start:]:
        if _WORD.search(w["text"]):
            break
        zone.append(w)
    text = row_text(row)
    amounts = segment(zone)
    if amounts == AMBIGU:
        return key, None, zone, text
    for a in amounts:
        pieces = [w["text"] for w in zone if w["x0"] >= a.x0 - 0.01 and w["x1"] <= a.x1 + 0.01
                  and w["text"] not in _DASHES]
        if not format_ok(pieces):
            return key, None, zone, text
    return key, amounts, zone, text


def _ocr_value(n, n1, page, text, zone, amounts=None, *rules, lecteur: str = LECTURE_OCR) -> Value:
    used = zone if amounts is None else [
        w for w in zone if any(w["x0"] >= a.x0 - 0.01 and w["x1"] <= a.x1 + 0.01 for a in amounts)]
    conf = min((w.get("confiance", 1.0) for w in used if "confiance" in w), default=None)
    return Value(n, n1, page, text.strip(), lecture=lecteur,
                 regles=" ; ".join(sorted({REGLE_LIBELLE_OCR, *rules})),
                 confiance=None if conf is None else round(conf, 3),
                 centimes=any(a.centimes for a in amounts or []))


def moities_actif_de(rows: list[list[dict]]) -> set[int]:
    """Moitiés d'une double page qui portent l'actif (ensemble vide pour une page simple).

    Une moitié porte l'actif si son texte a au moins deux masses de l'actif du modèle
    CGNC sans être un passif (capitaux propres et dettes), ou si une de ses lignes
    « TOTAL GÉNÉRAL » a la structure brut − amortissements = net.
    """
    from .ocr import row_text

    moities: dict[int, list[list[dict]]] = {}
    for row in rows:
        m = row[0].get("moitie") if row else None
        if m is not None:
            moities.setdefault(m, []).append(row)
    if len(moities) < 2:
        return set()
    out = set()
    for m, lignes in moities.items():
        norm = normalize("\n".join(row_text(r) for r in lignes))
        if sum(bool(p.search(norm)) for p in _CGNC_ACTIF) >= 2 and not is_cgnc_passif(norm):
            out.add(m)
            continue
        for row in lignes:
            found = _ocr_line(row, _OCR_BILAN)
            if found and found[1] and found[0] != "total_passif" \
                    and _is_actif([a.value for a in found[1]]) is not None:
                out.add(m)
                break
    return out


REGLE_MOITIE_PASSIF = "double page : total du passif hors de la moitié de l'actif"


def _ocr_bilan(rows, page, factor, actifs, passifs, net_bilan, lecteur=LECTURE_OCR,
               moities_actif: set[int] | None = None) -> None:
    """Lit les totaux et le résultat net d'une page de bilan en OCR.

    Double page (mots marqués « moitie ») : le total du passif n'est jamais pris dans
    la moitié qui porte l'actif (CGNC : l'actif et le passif sont deux tableaux
    distincts ; vu chez HPS, où la ligne « TOTAL GÉNÉRAL » de l'actif était prise
    pour celle du passif).
    """
    if moities_actif is None:
        moities_actif = moities_actif_de(rows)
    for row in rows:
        found = _ocr_line(row, _OCR_BILAN)
        if found is None:
            continue
        key, amounts, zone, text = found
        if amounts is None:
            if key == "rn":
                net_bilan.append(_ocr_value(None, None, page, text, zone, None, REGLE_FORMAT_OCR,
                                            lecteur=lecteur))
            continue
        if key == "rn":
            values = [a.value for a in amounts]
            if values:
                net_bilan.append(_ocr_value(values[0], values[1] if len(values) > 1 else None,
                                            page, text, zone, amounts[:2], lecteur=lecteur))
            continue
        kept = [a for a in amounts if abs(a.value) * factor >= _MIN_TOTAL]
        values = [a.value for a in kept]
        if not values:
            continue
        k = _is_actif(values) if key != "total_passif" else None
        if k is not None:
            n1 = values[k + 3] if len(values) > k + 3 else None
            actif = _ocr_value(values[k + 2], n1, page, text, zone, kept[k:k + 4], lecteur=lecteur)
            actif.ecarts[CALCUL_LIGNE_ACTIF] = abs(values[k] - values[k + 1] - values[k + 2])
            actifs.append(actif)
            if len(values) >= k + 6:
                passifs.append(_ocr_value(values[k + 4], values[k + 5], page, text, zone,
                                          kept[k + 4:k + 6], lecteur=lecteur))
        elif key != "total_actif":
            moitie = row[0].get("moitie")
            if moitie is not None and moitie in moities_actif:
                continue
            regles = (REGLE_MOITIE_PASSIF,) if moitie is not None and moities_actif else ()
            passifs.append(_ocr_value(values[0], values[1] if len(values) > 1 else None,
                                      page, text, zone, kept[:2], *regles, lecteur=lecteur))


def _ocr_cpc(rows, page, net_cpc, result_lines_zero, lecteur=LECTURE_OCR) -> dict[str, list[tuple]]:
    """Lit le résultat net d'une page de CPC en OCR ; renvoie les lignes du calcul de confirmation
    (N, N-1, écrit avec centimes).

    (1) + (2) = (3) : au centime si un des quatre montants est écrit avec centimes ;
    tout écart au-delà laisse le contrôle non vérifiable (columns_ok None), avec l'écart.
    """
    lines: dict[str, list[tuple]] = {"rai": [], "impots": [], "rn": []}
    for row in rows:
        found = _ocr_line(row, _OCR_CPC)
        if found is None:
            continue
        key, amounts, zone, text = found
        if amounts is None:
            if key == "rn":
                net_cpc.append((_ocr_value(None, None, page, text, zone, None, REGLE_FORMAT_OCR,
                                           lecteur=lecteur), None, False))
            continue
        values = [a.value for a in amounts]
        if len(values) < 2:
            continue
        lines[key].append((values[-2], values[-1], any(a.centimes for a in amounts[-2:])))
        if key == "rn":
            v = _ocr_value(values[-2], values[-1], page, text, zone, amounts[-2:], lecteur=lecteur)
            columns_ok = None
            if len(values) == 4:
                ecart = abs(values[0] + values[1] - values[2])
                v.ecarts[CALCUL_COLONNES] = ecart
                if ecart <= tolerance(any(a.centimes for a in amounts[:3])):
                    columns_ok = True
            zero = len(values) == 4 and values[0] == 0 and values[1] == 0
            net_cpc.append((v, columns_ok, zero))
    return lines


def _ocr_confirmation(figures: Figures, ocr_cpc: dict) -> tuple[dict[str, bool], dict[str, float]]:
    """Contrôles sur d'autres nombres qui confirment une lecture OCR, et leurs écarts.

    bilan : le total de l'actif retenu vient d'une ligne où brut − amortissements
    = net (c'est la condition pour qu'un total soit pris comme actif) ; au centime
    si ces montants, lus par l'image, sont écrits avec centimes.
    resultat_n, resultat_n1 : sur la page du résultat net du CPC retenu, résultat
    avant impôts − impôts = résultat net, pour la colonne N et la colonne N-1 ; au
    centime si un des trois montants, lus par l'image, est écrit avec centimes.
    Un calcul qui ne tient pas au centime ne confirme rien ; son écart est rendu.
    """
    ecarts: dict[str, float] = {}
    actif = figures.total_actif
    out = {"bilan": actif is not None}
    if actif is not None and actif.lecture in LECTURES_IMAGE:
        e = actif.ecarts.get(CALCUL_LIGNE_ACTIF)
        if e is not None and e > tolerance(actif.centimes):
            out["bilan"] = False
            ecarts["bilan"] = e
    rn = figures.resultat_net_cpc
    lines = ocr_cpc.get(rn.page) if rn is not None else None
    for col, key in ((0, "resultat_n"), (1, "resultat_n1")):
        ok, proche = False, None
        if lines and rn is not None:
            target = rn.n if col == 0 else rn.n1
            for rai in lines["rai"]:
                for imp in lines["impots"]:
                    if target is None or rai[col] is None or imp[col] is None:
                        continue
                    e = abs(rai[col] - imp[col] - target)
                    if e <= tolerance(rn.centimes or rai[2] or imp[2]):
                        ok = True
                    elif e < _TOL:
                        proche = e if proche is None else min(proche, e)
        out[key] = ok
        if not ok and proche is not None:
            ecarts[key] = proche
    return out, ecarts


def report_unit(figures: Figures) -> str | None:
    """Unité du rapport : « à confirmer » si un chiffre l'est, « mixte » si elles diffèrent."""
    units = {v.unite for v in figures.values()}
    if A_CONFIRMER in units:
        return A_CONFIRMER
    if len(units) == 1:
        return units.pop()
    return "mixte" if units else None
