"""Lecture des montants tels qu'ils sont écrits dans les rapports marocains.

Les rapports utilisent deux conventions pour séparer les milliers :
    938 308 672,73       (espaces, parfois insécables ou fines)
    5.876.223.646,82     (points)
La virgule sert toujours de séparateur décimal. Une perte peut s'écrire
-50 266 102,93, −50 266 102,93 (signe moins typographique) ou (50 266 102,93).

On ne reconnaît comme montant qu'un nombre qui a un séparateur de milliers
ou une partie décimale. Ainsi « 2025 », « (2) » ou « 31/12/2025 » sont ignorés.

Un tiret séparé du montant par une espace (« - 3 007 221,79 », Cimar 2025)
peut être un signe moins ou le tiret d'une cellule vide : le texte brut ne
permet pas de trancher. is_clean_zone rejette ces zones : la position du
tiret décide (voir positions.py), pour ne jamais lire un tel montant positif
en silence.

Point décimal (règle à confirmer, vue chez une seule société : Addoha 2025) :
« 19.099.559.579.37 » ou « 15 593 839.45 » se lisent avec un point décimal
quand le dernier groupe a exactement deux chiffres et que les groupes
précédents sont bien formés (1 à 3 chiffres, puis groupes de 3). Il faut au
moins un séparateur de milliers, sauf pour « 0.00 ». Texte seulement : la
lecture par l'image (positions.py, ocr.py) ne l'accepte jamais.

Limite : deux montants entiers sans décimales, séparés par une seule espace
(« 365 024 673 205 624 402 »), ne peuvent pas être distingués d'un seul grand
nombre dans le texte brut. is_clean_zone repère ces zones ; elles sont alors
relues d'après la position des mots (voir positions.py).
"""

from __future__ import annotations

import re

# Caractères acceptés entre deux groupes de trois chiffres : espace, point,
# espace insécable (U+00A0), espace fine insécable (U+202F), espace fine
# (U+2009, Microdata 2024) et espace tabulaire (U+2007, largeur d'un chiffre).
_THOUSANDS = "[ .\u00a0\u202f\u2009\u2007]"

# Tiret (ou moins typographique, tiret moyen, tiret long) suivi d'une espace puis d'un chiffre.
_DETACHED_DASH = re.compile(r"[-−–—]" + _THOUSANDS + r"+(?=\d)")
_DETACHED_DASH_END = re.compile(r"(?<![\d,])[-−–—]" + _THOUSANDS + r"+$")

_AMOUNT = re.compile(
    r"(?<![\w/.,])"                 # pas collé à un mot, une date ou un autre nombre
    r"(?P<sign>[-−])?"         # signe moins éventuel (tiret ou moins typographique)
    r"(?P<open>\()?"                # ou parenthèse ouvrante (montant négatif)
    r"(?P<body>"
    r"(?P<pointdec>\d{1,3}(?:" + _THOUSANDS + r"\d{3})+\.\d{2}|0\.00)(?![.,]?\d)"  # 19.099.559.579.37
    r"|\d{1,3}(?:" + _THOUSANDS + r"\d{3})+(?:,\d{1,2})?"   # 938 308 672,73 ou 5.876.223.646
    r"|\d+,\d{1,2}"                                         # 672,73
    r")"
    r"(?P<close>\))?"
    r"(?![\w/])"
)


def parse_amount(text: str) -> float | None:
    """Convertit un montant écrit à la marocaine en nombre, ou renvoie None."""
    match = _AMOUNT.fullmatch(text.strip())
    if match is None:
        return None
    return _to_float(match)


def find_amounts(text: str) -> list[float]:
    """Renvoie, dans l'ordre, tous les montants présents dans un texte."""
    return [_to_float(m) for m in _AMOUNT.finditer(text)]


def is_clean_zone(text: str) -> bool:
    """Vrai si une zone de montants se lit sans ambiguïté dans le texte brut.

    Il faut que chaque montant ait des décimales (sinon deux entiers séparés par
    une espace se confondent) et que tous les chiffres appartiennent à un
    montant reconnu (sinon un nombre sans séparateur, « 3259293 », ou des
    décimales collées, « 507,992 877 », ont été mal lus). Un tiret détaché
    devant un montant rend aussi la zone ambiguë (signe ou cellule vide).
    """
    return not has_detached_dash(text) and _covered(text)


def is_clean_except_dashes(text: str) -> bool:
    """Vrai si la zone serait propre sans ses tirets détachés : seul leur sens reste à trancher."""
    return has_detached_dash(text) and _covered(_DETACHED_DASH.sub(" ", text))


def after_detached_dash(text: str) -> list[bool]:
    """Pour chaque montant de la zone, dans l'ordre : est-il précédé d'un tiret détaché ?"""
    return [_DETACHED_DASH_END.search(text[: m.start()]) is not None for m in _AMOUNT.finditer(text)]


def _covered(text: str) -> bool:
    """Chaque montant a des décimales et tous les chiffres appartiennent à un montant."""
    matches = list(_AMOUNT.finditer(text))
    if any(not (re.search(r",\d{1,2}$", m.group("body")) or m.group("pointdec")) for m in matches):
        return False
    covered = "".join(re.sub(r"\D", "", m.group(0)) for m in matches)
    return covered == re.sub(r"\D", "", text)


REGLE_POINT_DECIMAL = "point décimal (à confirmer)"


def has_decimal_point(text: str) -> bool:
    """Vrai si un montant de la zone est écrit avec un point décimal (« 17.689.795.961.24 »)."""
    return any(m.group("pointdec") for m in _AMOUNT.finditer(text))


def has_detached_dash(text: str) -> bool:
    """Vrai si un tiret séparé par une espace précède un chiffre (« - 3 007 »)."""
    return _DETACHED_DASH.search(text) is not None


def _to_float(match: re.Match) -> float:
    if match.group("pointdec"):
        entier, dec = match.group("pointdec").rsplit(".", 1)
        body = re.sub(_THOUSANDS, "", entier) + "." + dec
    else:
        body = re.sub(_THOUSANDS, "", match.group("body")).replace(",", ".")
    value = float(body)
    negative = bool(match.group("sign")) or bool(match.group("open") and match.group("close"))
    return -value if negative else value
