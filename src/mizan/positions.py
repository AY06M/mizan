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
- si les montants de la ligne ont deux décimales, « 507,992 877 » se lit
  « 507,99 » puis « 2 877 » (SBM : décimales collées au montant suivant).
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
REGLE_DECIMALES_COLLEES = "décimales collées"
REGLE_EN_TETE_DATE = "en-tête daté"

_ALPHA_WORD = re.compile(r"[A-Za-zÀ-ÿ]{2,}")
_DASH = {"-", "–", "—", "−"}
_PIECE = re.compile(r"(?P<open>\()?(?P<sign>[-−])?(?P<int>\d+)(?:,(?P<dec>\d{1,2}))?(?P<close>\))?")
_GLUED = re.compile(r"(?P<head>\(?[-−]?\d{1,3}),(?P<dec>\d{2})(?P<tail>\d{1,3}\)?)")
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


def _pieces(zone: list[dict], two_decimals: bool, rules: set[str]) -> list[_Piece | None]:
    """Mots de la zone des montants ; None marque un tiret (colonne vide)."""
    out: list[_Piece | None] = []
    for w in zone:
        text = w["text"]
        if text in _DASH:
            out.append(None)
            continue
        glued = _GLUED.fullmatch(text) if two_decimals else None
        if glued:
            head = f"{glued['head']},{glued['dec']}"
            width = (w["x1"] - w["x0"]) / len(text)
            cut = w["x0"] + width * len(head)
            rules.add(REGLE_DECIMALES_COLLEES)
            out.append(_Piece(head, w["x0"], cut))
            out.append(_Piece(glued["tail"], cut, w["x1"]))
        else:
            out.append(_Piece(text, w["x0"], w["x1"]))
    return out


def segment(zone: list[dict], rules: set[str] | None = None) -> list[Amount] | str:
    """Découpe les mots d'une zone de montants en montants, ou renvoie AMBIGU.

    rules, s'il est fourni, reçoit le nom des règles qui ont servi.
    """
    rules = set() if rules is None else rules
    two_decimals = any(re.search(r",\d{2}\)?$", w["text"]) for w in zone)
    amounts: list[Amount] = []
    current: list[_Piece] = []

    def close() -> bool:
        if not current:
            return True
        text = " ".join(p.text for p in current)
        m = re.fullmatch(r"(\()?([-−])?([\d ]+)(?:,(\d{1,2}))?(\))?", text)
        if not m:
            return False
        value = float(m.group(3).replace(" ", "") + "." + (m.group(4) or "0"))
        if m.group(2) or (m.group(1) and m.group(5)):
            value = -value
        amounts.append(Amount(value, current[0].x0, current[-1].x1))
        current.clear()
        return True

    for piece in _pieces(zone, two_decimals, rules):
        if piece is None:
            if not close():
                return AMBIGU
            continue
        m = _PIECE.fullmatch(piece.text)
        if not m:
            return AMBIGU
        if len(m["int"]) > 3:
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
    """Lit les mots positionnés des pages d'un PDF (avec cache), via pdfplumber."""

    def __init__(self, pdf_path: str | Path):
        self.pdf_path = str(pdf_path)
        self._rows: dict[int, list[list[dict]]] = {}

    def rows(self, page: int) -> list[list[dict]]:
        if page not in self._rows:
            with pdfplumber.open(self.pdf_path) as pdf:
                self._rows[page] = _rows(pdf.pages[page - 1].extract_words())
        return self._rows[page]

    def amounts(self, page: int, label: re.Pattern, zone_digits: str,
                rules: set[str] | None = None) -> list[Amount] | str:
        """Montants de la ligne de ce libellé dont les chiffres sont zone_digits.

        Renvoie AMBIGU si la ligne est introuvable ou si la séparation est incertaine.
        """
        return read_line(self.rows(page), label, zone_digits, rules)


def read_line(rows: list[list[dict]], label: re.Pattern, zone_digits: str,
              rules: set[str] | None = None) -> list[Amount] | str:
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
            amounts = segment(zone, rules)
            if amounts == AMBIGU:
                return AMBIGU
            header = _header_above(rows, index)
            if header:
                _assign_years(amounts, header)
            return amounts
    return AMBIGU


def _header_above(rows: list[list[dict]], index: int) -> list[dict] | None:
    """Ligne d'en-tête la plus proche au-dessus : au moins deux dates de clôture d'années différentes."""
    for row in reversed(rows[:index]):
        dates = [w for w in row if _DATE.fullmatch(w["text"])]
        years = {int(_DATE.fullmatch(w["text"]).group(1)) for w in dates}
        if len(dates) >= 2 and len(years) == len(dates):
            return dates
    return None
