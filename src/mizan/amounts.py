"""Lecture des montants tels qu'ils sont écrits dans les rapports marocains.

Les rapports utilisent deux conventions pour séparer les milliers :
    938 308 672,73       (espaces, parfois insécables ou fines)
    5.876.223.646,82     (points)
La virgule sert toujours de séparateur décimal. Une perte peut s'écrire
-50 266 102,93, −50 266 102,93 (signe moins typographique) ou (50 266 102,93).

On ne reconnaît comme montant qu'un nombre qui a un séparateur de milliers
ou une partie décimale. Ainsi « 2025 », « (2) » ou « 31/12/2025 » sont ignorés.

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

_AMOUNT = re.compile(
    r"(?<![\w/.,])"                 # pas collé à un mot, une date ou un autre nombre
    r"(?P<sign>[-−])?"         # signe moins éventuel (tiret ou moins typographique)
    r"(?P<open>\()?"                # ou parenthèse ouvrante (montant négatif)
    r"(?P<body>"
    r"\d{1,3}(?:" + _THOUSANDS + r"\d{3})+(?:,\d{1,2})?"   # 938 308 672,73 ou 5.876.223.646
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
    décimales collées, « 507,992 877 », ont été mal lus).
    """
    matches = list(_AMOUNT.finditer(text))
    if any(not re.search(r",\d{1,2}$", m.group("body")) for m in matches):
        return False
    covered = "".join(re.sub(r"\D", "", m.group(0)) for m in matches)
    return covered == re.sub(r"\D", "", text)


def _to_float(match: re.Match) -> float:
    body = re.sub(_THOUSANDS, "", match.group("body")).replace(",", ".")
    value = float(body)
    negative = bool(match.group("sign")) or bool(match.group("open") and match.group("close"))
    return -value if negative else value
