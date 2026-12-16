"""Repérage des pages du bilan et du CPC dans un rapport annuel.

Un rapport financier annuel contient souvent plusieurs bilans : les comptes
sociaux (la société seule), les comptes consolidés (le groupe) et des tableaux
de synthèse dans le rapport de gestion. Ce module classe chaque page.

Attention au piège de vocabulaire : dans le plan comptable marocain (CGNC),
« ESG » désigne aussi l'état des soldes de gestion, sans rapport avec
l'environnement, le social et la gouvernance.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field

# Tableaux qui contiennent eux aussi des lignes « TOTAL GÉNÉRAL » mais ne sont
# pas le bilan : on les écarte pour ne pas se tromper de total.
_EXCLUDED = re.compile(
    r"SOLDES DE GESTION|TABLEAU DE FINANCEMENT|SYNTHESE DES MASSES|HONORAIRES|"
    r"DEROGATIONS|TABLEAU DES IMMOBILISATIONS|ETAT DETAILLE DES STOCKS|ANALYSE DETAILLEE"
)


def normalize(text: str) -> str:
    """Majuscules, sans accents, espaces multiples réduites (pour chercher des mots-clés)."""
    ascii_text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"\s+", " ", ascii_text.upper())


@dataclass
class StatementPages:
    """Numéros de pages (à partir de 1) des états de synthèse, par type de comptes."""

    bilan: list[int] = field(default_factory=list)
    cpc: list[int] = field(default_factory=list)


def classify_page(text: str) -> tuple[str, bool, bool]:
    """Renvoie (type de comptes, est un bilan ?, est un CPC ?) pour une page."""
    norm = normalize(text)
    title_lines = [line.strip() for line in text.splitlines() if line.strip()]
    title = normalize("\n".join(title_lines[:10]))
    kind = "consolides" if "CONSOLID" in title else "sociaux"
    excluded = bool(_EXCLUDED.search(norm))
    is_bilan = (not excluded) and "BILAN" in norm and ("ACTIF" in norm or "PASSIF" in norm)
    # Le CPC partage parfois sa page avec l'état des soldes de gestion :
    # on ne l'exclut donc pas.
    is_cpc = "PRODUITS ET" in norm and "CHARGES" in norm
    return kind, is_bilan, is_cpc


def find_statement_pages(pages: list[str]) -> dict[str, StatementPages]:
    """Classe toutes les pages d'un rapport."""
    found = {"sociaux": StatementPages(), "consolides": StatementPages()}
    for number, text in enumerate(pages, start=1):
        kind, is_bilan, is_cpc = classify_page(text)
        if is_bilan:
            found[kind].bilan.append(number)
        if is_cpc:
            found[kind].cpc.append(number)
    return found
