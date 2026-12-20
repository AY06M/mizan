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

# Termes propres aux comptes consolidés : intérêts minoritaires, écarts
# d'acquisition, titres mis en équivalence, part du groupe, opérations hors
# groupe. Les états sociaux du modèle CGNC n'en portent aucun (aucune des pages
# sociales de référence du dev) ; une page qui en porte un est classée avec les
# comptes consolidés, même si son titre ne le dit pas (états consolidés présentés
# au modèle normal CGNC : Jet Contractors, Label'Vie).
_CONSOLIDATION_TERMS = re.compile(
    r"INTERETS? MINORITAIRES?|HORS GROUPE|ECARTS? D\W?\s*ACQUISITION"
    r"|MISE?S? EN EQUIVALENCE|PART DU GROUPE"
)

# Libellés des masses du modèle normal CGNC (texte normalisé : majuscules, sans
# accents ; l'apostrophe typographique disparaît, d'où « D\W?\s* »). Ils
# reconnaissent un état même quand le titre « BILAN » ou « PRODUITS ET CHARGES »
# manque ou n'est pas lisible dans le texte du PDF (Stokvis, SBM).
_CGNC_ACTIF = [
    re.compile(r"IMMOBILISATIONS? EN NON[- ]?VALEURS?"),
    re.compile(r"ACTIF CIRCULANT"),
    re.compile(r"TRESORERIE\s*-?\s*ACTIF"),
]
_CGNC_CAPITAUX = re.compile(r"CAPITAUX PROPRES")
_CGNC_DETTES = re.compile(r"DETTES DE FINANCEMENT|DETTES DU PASSIF CIRCULANT")
_CGNC_PRODUITS = re.compile(r"PRODUITS D\W?\s*EXPLOITATION")
_CGNC_CHARGES = re.compile(r"CHARGES D\W?\s*EXPLOITATION")
# Deuxième page du CPC (le modèle normal tient souvent sur deux pages) : elle
# porte le résultat non courant et l'impôt, mais plus les libellés d'exploitation.
_CGNC_NON_COURANT = re.compile(r"RESULTAT NON COURANT")
_CGNC_IMPOTS = re.compile(r"IMPOTS? SUR LES RESULTATS")


def is_cgnc_passif(norm: str) -> bool:
    """Bilan passif du modèle CGNC : capitaux propres et dettes."""
    return bool(_CGNC_CAPITAUX.search(norm) and _CGNC_DETTES.search(norm))


def is_cgnc_bilan(norm: str) -> bool:
    """Bilan actif (au moins deux masses de l'actif) ou passif (capitaux propres et dettes)."""
    actif = sum(bool(p.search(norm)) for p in _CGNC_ACTIF) >= 2
    passif = bool(_CGNC_CAPITAUX.search(norm) and _CGNC_DETTES.search(norm))
    return actif or passif


def is_cgnc_cpc(norm: str) -> bool:
    """CPC : produits et charges d'exploitation, ou résultat non courant et impôts sur les résultats."""
    return bool(
        (_CGNC_PRODUITS.search(norm) and _CGNC_CHARGES.search(norm))
        or (_CGNC_NON_COURANT.search(norm) and _CGNC_IMPOTS.search(norm))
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
    consolidated = "CONSOLID" in title or bool(_CONSOLIDATION_TERMS.search(norm))
    kind = "consolides" if consolidated else "sociaux"
    excluded = bool(_EXCLUDED.search(norm))
    is_bilan = (not excluded) and (
        ("BILAN" in norm and ("ACTIF" in norm or "PASSIF" in norm)) or is_cgnc_bilan(norm)
    )
    # Le CPC partage parfois sa page avec l'état des soldes de gestion :
    # on ne l'exclut donc pas quand son titre est présent. Repéré par ses seuls
    # libellés, il doit en revanche ne pas être un tableau exclu.
    is_cpc = ("PRODUITS ET" in norm and "CHARGES" in norm) or (
        not excluded and is_cgnc_cpc(norm)
    )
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
