"""Unité des montants des états de synthèse.

Le CGNC n'impose pas l'unité de présentation : beaucoup de sociétés publient
leurs états en dirhams avec centimes, d'autres en milliers (Maroc Telecom :
« en milliers de MAD ») ou en millions. L'unité est annoncée dans le titre ou
l'en-tête de l'état. On la lit sur la page même du chiffre, jamais sur une
page voisine : les pages de commentaires mélangent souvent MDH et KMAD.

Si la page n'annonce rien :
- montants avec deux décimales : ce sont des dirhams (on n'écrit pas de
  centimes de milliers de dirhams) ;
- montants entiers : l'unité est « à confirmer », et on ne convertit pas.
"""

from __future__ import annotations

import re

from .locate import normalize

DIRHAMS = "dirhams"
MILLIERS = "milliers de dirhams"
MILLIONS = "millions de dirhams"
A_CONFIRMER = "à confirmer"

FACTEURS = {DIRHAMS: 1.0, MILLIERS: 1_000.0, MILLIONS: 1_000_000.0, A_CONFIRMER: 1.0}

_MONNAIE = r"(?:DIRHAMS?|DHS?|MAD)"
# Sur du texte normalisé (majuscules, sans accents). L'ordre compte : « en
# milliers de dirhams » contient aussi « dirhams ».
_PATTERNS = [
    (MILLIONS, re.compile(rf"EN MILLIONS? DE {_MONNAIE}\b|\bMDHS?\b|\bMMAD\b")),
    (MILLIERS, re.compile(rf"EN MILLIERS? DE {_MONNAIE}\b|\bKDHS?\b|\bKMAD\b")),
    (DIRHAMS, re.compile(rf"\b(?:MONTANTS? )?EN {_MONNAIE}\b")),
]
_DECIMALES = re.compile(r"\d,\d{2}(?!\d)")


def units_announced(text: str) -> set[str]:
    """Unités annoncées sur une page (normalement zéro ou une)."""
    norm = normalize(text)
    found = set()
    for label, pattern in _PATTERNS:
        if pattern.search(norm):
            found.add(label)
            # « en milliers de dirhams » ne doit pas compter aussi comme « en dirhams ».
            norm = pattern.sub(" ", norm)
    return found


def has_decimals(line: str) -> bool:
    """Vrai si la ligne contient au moins un montant écrit avec deux décimales."""
    return bool(_DECIMALES.search(line))


def unit_of(page_text: str, line: str) -> str:
    """Unité d'un chiffre, d'après sa page et sa ligne d'origine.

    Plusieurs unités différentes sur la même page : « à confirmer », sans deviner.
    """
    announced = units_announced(page_text)
    if len(announced) == 1:
        return announced.pop()
    if not announced and has_decimals(line):
        return DIRHAMS
    return A_CONFIRMER
