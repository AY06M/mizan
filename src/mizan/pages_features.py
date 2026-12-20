"""Variables décrivant chaque page d'un rapport, pour le classifieur de pages.

Le classifieur doit dire si une page est le bilan actif, le bilan passif, le
CPC des comptes sociaux, ou autre chose. Les variables ne dépendent d'aucune
société : pas de nom, pas de numéro de page absolu, seulement ce que l'on lit
sur la page et sur ses voisines.

Familles de variables (une valeur par page) :
- libellés propres à chaque état du modèle normal CGNC, comptés ;
- structure : montants, lignes terminées par un montant, lignes numérotées en
  chiffres romains (I à XVI), longueur moyenne des lignes ;
- indices de commentaire : « variation », « % », « évolution », phrases ;
- indices de comptes consolidés : « consolidé », « goodwill », « part du
  groupe », « actifs/passifs non courants », « IFRS » ;
- position relative de la page dans le document ;
- les mêmes variables (sauf la position) pour la page précédente et la
  page suivante, préfixées « prec_ » et « suiv_ ».

« non courants » n'est compté que dans « actifs non courants » ou « passifs
non courants » (IFRS) : le CPC du CGNC a lui aussi des « produits non
courants » et des « charges non courantes ».
"""

from __future__ import annotations

import re

from .amounts import _AMOUNT
from .locate import normalize

# Pages scannées : en dessous de ce nombre de caractères, la page n'a pas de texte utile.
SEUIL_TEXTE = 200

_LIBELLES = {
    "actif": [
        r"IMMOBILISATIONS? EN NON[- ]?VALEURS?",
        r"IMMOBILISATIONS INCORPORELLES",
        r"IMMOBILISATIONS CORPORELLES",
        r"IMMOBILISATIONS FINANCIERES",
        r"ECARTS? DE CONVERSION\s*-?\s*ACTIF",
        r"CREANCES DE L\W?\s*ACTIF CIRCULANT",
        r"TITRES ET VALEURS DE PLACEMENT",
        r"TRESORERIE\s*-?\s*ACTIF",
        r"ACTIF CIRCULANT",
        r"AMORTISSEMENTS ET PROVISIONS",
        r"FRAIS PRELIMINAIRES",
        r"\bBRUT\b",
    ],
    "passif": [
        r"CAPITAUX PROPRES",
        r"CAPITAL SOCIAL",
        r"RESERVE LEGALE",
        r"REPORT A NOUVEAU",
        r"RESULTATS? NETS? DE L\W?\s*EXERCICE",
        r"CAPITAUX PROPRES ASSIMILES",
        r"DETTES DE FINANCEMENT",
        r"PROVISIONS DURABLES POUR RISQUES",
        r"DETTES DU PASSIF CIRCULANT",
        r"FOURNISSEURS ET COMPTES RATTACHES",
        r"TRESORERIE\s*-?\s*PASSIF",
        r"ECARTS? DE CONVERSION\s*-?\s*PASSIF",
    ],
    "cpc": [
        r"PRODUITS D\W?\s*EXPLOITATION",
        r"CHARGES D\W?\s*EXPLOITATION",
        r"RESULTAT D\W?\s*EXPLOITATION",
        r"PRODUITS FINANCIERS",
        r"CHARGES FINANCIERES",
        r"RESULTAT FINANCIER",
        r"RESULTAT COURANT",
        r"PRODUITS NON COURANTS",
        r"CHARGES NON COURANTES",
        r"RESULTAT NON COURANT",
        r"IMPOTS? SUR LES RESULTATS",
        r"ACHATS CONSOMMES",
        r"CHARGES DE PERSONNEL",
        r"DOTATIONS D\W?\s*EXPLOITATION",
    ],
}
_LIBELLES_RE = {k: [re.compile(p) for p in v] for k, v in _LIBELLES.items()}

_ROMAIN = re.compile(r"^\s*(?:[A-Z]\s+)?(?:XVI|XV|XIV|XIII|XII|XI|X|IX|VIII|VII|VI|V|IV|III|II|I)\b[\s.\-–:)]+[A-Za-zÀ-ÿ*]")
_FIN_MONTANT = re.compile(r"(?:\d{1,3}(?:[ .    ]\d{3})+|\d+),\d{1,2}\)?\s*$|\d{1,3}(?:[ .  ]\d{3})+\)?\s*$")
_MOT = re.compile(r"[A-Za-zÀ-ÿ]{2,}")

_CONSOLIDE = {
    "consolide": re.compile(r"CONSOLID"),
    "goodwill": re.compile(r"GOODWILL|ECARTS? D\W?\s*ACQUISITION"),
    "part_du_groupe": re.compile(r"PART DU GROUPE|INTERETS MINORITAIRES|PART DES MINORITAIRES"),
    "non_courants": re.compile(r"(?:ACTIFS?|PASSIFS?) NON COURANTS?"),
    "ifrs": re.compile(r"\bIFRS\b|\bIAS\b"),
}

# Variables d'une page, dans l'ordre des colonnes.
NOMS = (
    [f"lib_{k}" for k in _LIBELLES]
    + ["n_montants", "part_lignes_montant", "n_romains", "long_moy_lignes", "n_lignes", "n_caracteres"]
    + ["n_variation", "n_pourcent", "n_evolution", "part_phrases"]
    + [f"cons_{k}" for k in _CONSOLIDE]
)


def page_features(text: str) -> dict[str, float]:
    """Variables d'une page, d'après son texte (sans la position ni les voisines)."""
    norm = normalize(text)
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    f: dict[str, float] = {}
    for state, patterns in _LIBELLES_RE.items():
        f[f"lib_{state}"] = float(sum(len(p.findall(norm)) for p in patterns))
    f["n_montants"] = float(sum(1 for _ in _AMOUNT.finditer(text)))
    f["part_lignes_montant"] = _share(lines, lambda line: bool(_FIN_MONTANT.search(line)))
    f["n_romains"] = float(sum(bool(_ROMAIN.match(normalize(line))) for line in lines))
    f["long_moy_lignes"] = sum(len(line) for line in lines) / len(lines) if lines else 0.0
    f["n_lignes"] = float(len(lines))
    f["n_caracteres"] = float(len(text.strip()))
    f["n_variation"] = float(len(re.findall(r"VARIATION", norm)))
    f["n_pourcent"] = float(text.count("%"))
    f["n_evolution"] = float(len(re.findall(r"EVOLUTION", norm)))
    f["part_phrases"] = _share(lines, _is_sentence)
    for name, pattern in _CONSOLIDE.items():
        f[f"cons_{name}"] = float(len(pattern.findall(norm)))
    return f


def document_features(pages: list[str]) -> list[dict[str, float]]:
    """Variables de toutes les pages d'un document, avec position et voisines."""
    own = [page_features(t) for t in pages]
    empty = {name: 0.0 for name in NOMS}
    rows = []
    for i, f in enumerate(own):
        row = dict(f)
        row["position"] = i / (len(pages) - 1) if len(pages) > 1 else 0.0
        prev = own[i - 1] if i > 0 else empty
        nxt = own[i + 1] if i + 1 < len(own) else empty
        for name in NOMS:
            row[f"prec_{name}"] = prev[name]
            row[f"suiv_{name}"] = nxt[name]
        rows.append(row)
    return rows


def feature_names() -> list[str]:
    """Toutes les colonnes de variables, dans l'ordre du jeu de données."""
    return NOMS + ["position"] + [f"prec_{n}" for n in NOMS] + [f"suiv_{n}" for n in NOMS]


def is_scanned_page(text: str) -> bool:
    return len(text.strip()) < SEUIL_TEXTE


def _share(lines: list[str], predicate) -> float:
    return sum(predicate(line) for line in lines) / len(lines) if lines else 0.0


def _is_sentence(line: str) -> bool:
    """Ligne de texte rédigé : au moins dix mots, surtout en minuscules."""
    words = _MOT.findall(line)
    if len(words) < 10:
        return False
    lower = sum(w[0].islower() for w in words)
    return lower >= 0.6 * len(words)
