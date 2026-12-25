"""Relecture d'une ligne d'état financier d'après la position des mots.

Le texte brut d'un PDF perd parfois la frontière entre deux montants entiers :
« 365 024 673 205 624 402 » (Akdital) peut se lire comme un seul nombre. Les
positions horizontales, elles, ne mentent pas : entre deux groupes de trois
chiffres d'un même montant, l'écart est une espace (moins de la largeur d'un
chiffre) ; entre deux colonnes, il vaut plusieurs chiffres.

Règles, appliquées seulement dans la zone des montants d'une ligne repérée par
son libellé (jamais ailleurs : années, numéros de page) :
- écart inférieur à la largeur d'un chiffre : même montant ;
- écart supérieur à deux largeurs de chiffre : montant suivant ;
- entre les deux : ambigu, on ne devine pas ;
- un nombre écrit sans séparateur de milliers (« 3259293 ») est un montant ;
- un mot qui n'a pas la forme d'un montant (« 507,992 », décimales collées
  au montant suivant) rend la ligne ambiguë ;
- un tiret isolé devant un montant : écart inférieur à la largeur d'un
  chiffre, c'est le signe moins du montant ; écart supérieur à deux largeurs,
  c'est le tiret d'une cellule vide ; entre les deux, ambigu.
Quand l'en-tête de la page donne une date de clôture par colonne
(« 31/12/2020 31/12/2019 31/12/2018 »), chaque montant reçoit l'année de la
colonne sur laquelle il est aligné.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import pdfplumber

AMBIGU = "ambigu"

# Noms des règles, enregistrés avec chaque chiffre pour la traçabilité.
REGLE_POSITION = "séparation par position"
REGLE_SANS_SEPARATEURS = "sans séparateurs"
REGLE_POINTS_MILLIERS = "points de milliers"
REGLE_EN_TETE_DATE = "en-tête daté"
REGLE_SIGNE_DETACHE = "signe détaché"
REGLE_TIRET_CELLULE_VIDE = "tiret de cellule vide"

_ALPHA_WORD = re.compile(r"[A-Za-zÀ-ÿ]{2,}")
_DASH = {"-", "–", "—", "−"}
# Partie entière : des chiffres, ou des groupes séparés par des points de milliers
# (« 1.219.927.998 ») : premier groupe de 1 à 3 chiffres, puis groupes de 3 exactement.
_PIECE = re.compile(r"(?P<open>\()?(?P<sign>[-−])?(?P<int>\d{1,3}(?:\.\d{3})+|\d+)"
                    r"(?:,(?P<dec>\d{1,2}))?(?P<close>\))?")
_DATE = re.compile(r"\d{1,2}/\d{1,2}/(20\d{2})")

# Seuils en largeurs de chiffre.
_SAME = 1.0
_NEXT = 2.0


@dataclass
class Amount:
    value: float
    x0: float
    x1: float
    year: int | None = None
    centimes: bool = False  # écrit avec une partie décimale (« ,45 »)


@dataclass
class _Piece:
    text: str
    x0: float
    x1: float


def digits(text: str) -> str:
    return re.sub(r"\D", "", text)


def _rows(words: list[dict], tolerance: float = 3.0) -> list[list[dict]]:
    """Regroupe les mots par ligne (même ordonnée, à la tolérance près)."""
    rows: list[list[dict]] = []
    for w in sorted(words, key=lambda w: (w["top"], w["x0"])):
        if rows and abs(rows[-1][0]["top"] - w["top"]) <= tolerance:
            rows[-1].append(w)
        else:
            rows.append([w])
    return [sorted(r, key=lambda w: w["x0"]) for r in rows]


def _words(page) -> list[dict]:
    """Mots pdfplumber, chacun marqué « vertical » si ses caractères sont tournés.

    L'orientation vient de la matrice de chaque caractère (|b| > |a| : rotation d'un
    quart de tour), pas du drapeau « upright » de pdfplumber, faux sur certaines pages
    horizontales (Stokvis p. 13). Les titres de marge écrits verticalement
    (« FINANCEMENT PERMANENT », Lesieur p. 70, Marsa p. 136) sont ainsi reconnus.
    """
    words = page.extract_words(return_chars=True)
    for w in words:
        chars = w.pop("chars", [])
        tournes = sum(1 for c in chars if abs(c["matrix"][1]) > abs(c["matrix"][0]))
        w["vertical"] = bool(chars) and tournes * 2 > len(chars)
    return words


def dash_kinds(zone: list[dict], rules: set[str] | None = None) -> list[bool] | str:
    """Pour chaque tiret isolé suivi d'un nombre : True s'il est le signe de ce nombre.

    Écart inférieur à la largeur d'un chiffre : signe ; supérieur à deux
    largeurs : tiret de cellule vide ; entre les deux : AMBIGU.
    """
    rules = set() if rules is None else rules
    kinds = []
    for i, dash in enumerate(zone):
        if dash["text"][:1] in _DASH and dash["text"][1:2].isdigit():
            # Tiret et chiffres réunis en un seul mot par pdfplumber : signe collé.
            rules.add(REGLE_SIGNE_DETACHE)
            kinds.append(True)
            continue
        nxt = zone[i + 1] if i + 1 < len(zone) else None
        if dash["text"] not in _DASH or nxt is None or not nxt["text"][:1].isdigit():
            continue
        width = (nxt["x1"] - nxt["x0"]) / len(nxt["text"])
        gap = nxt["x0"] - dash["x1"]
        if gap < _SAME * width:
            rules.add(REGLE_SIGNE_DETACHE)
            kinds.append(True)
        elif gap > _NEXT * width:
            rules.add(REGLE_TIRET_CELLULE_VIDE)
            kinds.append(False)
        else:
            return AMBIGU
    return kinds


def _pieces(zone: list[dict], rules: set[str] | None = None) -> list[_Piece | None] | str:
    """Mots de la zone des montants ; None marque un tiret de cellule vide.

    Un tiret isolé suivi d'un nombre est rattaché à ce nombre comme signe moins
    s'il en est collé (écart inférieur à un chiffre), traité comme cellule vide
    s'il est dans sa propre colonne (plus de deux chiffres), sinon AMBIGU.
    """
    rules = set() if rules is None else rules
    pieces: list[_Piece | None] = []
    sign: dict | None = None  # tiret qui attend de savoir s'il est un signe
    for w in zone:
        if w["text"] in _DASH:
            if sign is not None:
                pieces.append(None)
            sign = w
            continue
        if sign is not None:
            width = (w["x1"] - w["x0"]) / len(w["text"])
            gap = w["x0"] - sign["x1"]
            if w["text"][0].isdigit() and gap < _SAME * width:
                rules.add(REGLE_SIGNE_DETACHE)
                pieces.append(_Piece("-" + w["text"], sign["x0"], w["x1"]))
                sign = None
                continue
            if gap <= _NEXT * width:
                return AMBIGU
            rules.add(REGLE_TIRET_CELLULE_VIDE)
            pieces.append(None)
            sign = None
        pieces.append(_Piece(w["text"], w["x0"], w["x1"]))
    if sign is not None:
        pieces.append(None)
    return pieces


def segment(zone: list[dict], rules: set[str] | None = None) -> list[Amount] | str:
    """Découpe les mots d'une zone de montants en montants, ou renvoie AMBIGU.

    rules, s'il est fourni, reçoit le nom des règles qui ont servi.
    """
    rules = set() if rules is None else rules
    amounts: list[Amount] = []
    current: list[_Piece] = []

    def close() -> bool:
        if not current:
            return True
        text = " ".join(p.text for p in current)
        m = re.fullmatch(r"(\()?([-−])?([\d .]+)(?:,(\d{1,2}))?(\))?", text)
        if not m:
            return False
        value = float(m.group(3).replace(" ", "").replace(".", "") + "." + (m.group(4) or "0"))
        if m.group(2) or (m.group(1) and m.group(5)):
            value = -value
        amounts.append(Amount(value, current[0].x0, current[-1].x1, centimes=m.group(4) is not None))
        current.clear()
        return True

    pieces = _pieces(zone, rules)
    if pieces == AMBIGU:
        return AMBIGU
    for piece in pieces:
        if piece is None:
            if not close():
                return AMBIGU
            continue
        m = _PIECE.fullmatch(piece.text)
        if not m:
            return AMBIGU
        if "." in m["int"]:
            rules.add(REGLE_POINTS_MILLIERS)
        elif len(m["int"]) > 3:
            rules.add(REGLE_SANS_SEPARATEURS)
        if current:
            last = _PIECE.fullmatch(current[-1].text)
            # Des décimales ou une parenthèse fermante terminent forcément un montant.
            ended = last["dec"] is not None or last["close"] is not None
            can_continue = (
                len(last["int"]) <= 3
                and m["open"] is None and m["sign"] is None
                and len(m["int"]) == 3
            )
            width = (piece.x1 - piece.x0) / len(piece.text)
            gap = piece.x0 - current[-1].x1
            if not ended and gap < _SAME * width:
                if not can_continue:
                    return AMBIGU
                current.append(piece)
                continue
            if not ended and gap <= _NEXT * width:
                return AMBIGU
            if not ended and can_continue:
                # Le texte seul aurait fusionné les deux montants : c'est l'écart qui tranche.
                rules.add(REGLE_POSITION)
            if not close():
                return AMBIGU
        current.append(piece)
    if not close():
        return AMBIGU
    return amounts


def _assign_years(amounts: list[Amount], header: list[dict]) -> None:
    """Donne à chaque montant l'année de la date d'en-tête avec laquelle il est aligné."""
    columns = [(w["x0"], w["x1"], int(_DATE.fullmatch(w["text"]).group(1))) for w in header]
    years = []
    for a in amounts:
        hits = [y for x0, x1, y in columns if a.x0 < x1 and x0 < a.x1]
        if len(hits) != 1:
            return
        years.append(hits[0])
    if len(set(years)) != len(years):
        return
    for a, y in zip(amounts, years):
        a.year = y


class PositionReader:
    """Lit les pages d'un PDF avec pdfplumber : mots positionnés et texte en mise en page.

    Le document est ouvert une seule fois, et chaque lecture est mémorisée par
    page : une page n'est lue qu'une fois, quel que soit le nombre de jeux de
    pages essayés. Appeler close() à la fin de l'analyse.
    """

    def __init__(self, pdf_path: str | Path):
        self.pdf_path = str(pdf_path)
        self._rows: dict[int, list[list[dict]]] = {}
        self._layout: dict[int, str] = {}
        self._pdf = None

    def _read(self, page: int, how):
        if self._pdf is None:
            self._pdf = pdfplumber.open(self.pdf_path)
        plumber_page = self._pdf.pages[page - 1]
        try:
            return how(plumber_page)
        finally:
            flush = getattr(plumber_page, "close", None)  # libère le cache des caractères
            if flush:
                flush()

    def rows(self, page: int) -> list[list[dict]]:
        if page not in self._rows:
            self._rows[page] = self._read(page, lambda pg: _rows(_words(pg)))
        return self._rows[page]

    def layout(self, page: int) -> str:
        """Texte de la page en respectant la mise en page (comme read_page_layout)."""
        if page not in self._layout:
            self._layout[page] = self._read(page, lambda pg: pg.extract_text(layout=True) or "")
        return self._layout[page]

    def close(self) -> None:
        if self._pdf is not None:
            self._pdf.close()
            self._pdf = None

    def amounts(self, page: int, label: re.Pattern, zone_digits: str,
                rules: set[str] | None = None) -> list[Amount] | str:
        """Montants de la ligne de ce libellé dont les chiffres sont zone_digits.

        Renvoie AMBIGU si la ligne est introuvable ou si la séparation est incertaine.
        """
        return read_line(self.rows(page), label, zone_digits, rules)

    def dashes(self, page: int, label: re.Pattern, zone_digits: str,
               rules: set[str] | None = None) -> list[bool] | str:
        """Sens des tirets isolés de la ligne de ce libellé (voir dash_kinds), ou AMBIGU."""
        found = _find_zone(self.rows(page), label, zone_digits)
        return AMBIGU if found is None else dash_kinds(found[1], rules)


def read_line(rows: list[list[dict]], label: re.Pattern, zone_digits: str,
              rules: set[str] | None = None) -> list[Amount] | str:
    found = _find_zone(rows, label, zone_digits)
    if found is None:
        return AMBIGU
    index, zone = found
    amounts = segment(zone, rules)
    if amounts == AMBIGU:
        return AMBIGU
    header = _header_above(rows, index)
    if header:
        _assign_years(amounts, header)
    return amounts


def _find_zone(rows: list[list[dict]], label: re.Pattern,
               zone_digits: str) -> tuple[int, list[dict]] | None:
    """(indice de la ligne, mots de la zone des montants) du libellé dont les chiffres sont zone_digits."""
    for index, row in enumerate(rows):
        text, starts = "", []
        for w in row:
            starts.append(len(text) + (1 if text else 0))
            text = f"{text} {w['text']}" if text else w["text"]
        for match in label.finditer(text):
            zone = []
            for w, start in zip(row, starts):
                if start < match.end():
                    continue
                if _ALPHA_WORD.search(w["text"]):
                    break
                zone.append(w)
            if not zone or digits("".join(w["text"] for w in zone)) != zone_digits:
                continue
            return index, zone
    return None


def _header_above(rows: list[list[dict]], index: int) -> list[dict] | None:
    """Ligne d'en-tête la plus proche au-dessus : au moins deux dates de clôture d'années différentes."""
    for row in reversed(rows[:index]):
        dates = [w for w in row if _DATE.fullmatch(w["text"])]
        years = {int(_DATE.fullmatch(w["text"]).group(1)) for w in dates}
        if len(dates) >= 2 and len(years) == len(dates):
            return dates
    return None
