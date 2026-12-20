"""Tests des variables de page (classifieur de pages), sur des extraits de vrais rapports."""

import pytest

from mizan.pages_features import (
    NOMS,
    document_features,
    feature_names,
    is_scanned_page,
    page_features,
)

# Microdata 2024, p. 24 (CPC, suite).
CPC_MICRODATA = """COMPTE DE PRODUITS ET CHARGES (suite)
VII RESULTAT COURANT (reports) 0,00 0,00 94 464 725,51 86 309 845,65
TOTAL VIII 1 798 526,24 0,00 1 798 526,24 2 094 859,51
X RESULTAT NON COURANT (VIII-IX) 0,00 0,00 -2 509 432,09 -5 834 874,00
XII IMPOTS SUR LES RESULTATS 0,00 0,00 24 141 088,00 23 272 163,00
XIII RESULTAT NET (XI-XII) 0,00 0,00 67 814 205,42 57 202 808,65
"""

# HPS 2024, p. 62 : commentaire de gestion.
COMMENTAIRE_HPS = """ANALYSE DES CHARGES
La dynamique des activités et de l’élan commercial en 2024 s’est traduite par une croissance globale des charges de 11,9%
par rapport à 2023. Cette progression est principalement portée par l’élargissement du volume d’affaires, ayant entraîné
EN MAD 2024 2023 Variation
CHARGES D'EXPLOITATION 1 113 835 625 995 107 851 11,9%
"""

# Sothema 2025, p. 71 : bilan passif consolidé (IFRS).
CONSOLIDE_SOTHEMA = """BILAN PASSIF - KMAD IFRS
Capitaux propres part du Groupe 213 705
Intérêts minoritaires
Passifs non courants 120 000
"""


def test_cgnc_labels_are_counted_by_state():
    f = page_features(CPC_MICRODATA)
    assert f["lib_cpc"] == 3          # résultat courant, résultat non courant, impôts sur les résultats
    assert f["lib_actif"] == 0
    assert f["lib_passif"] == 0


def test_structure_of_a_statement():
    f = page_features(CPC_MICRODATA)
    assert f["n_romains"] == 4        # VII, X, XII, XIII (« TOTAL VIII » n'est pas en tête de ligne)
    assert f["n_montants"] == 20
    assert f["part_lignes_montant"] == pytest.approx(5 / 6)
    assert f["part_phrases"] == 0


def test_commentary_clues():
    f = page_features(COMMENTAIRE_HPS)
    assert f["n_variation"] == 1
    assert f["n_pourcent"] == 2
    assert f["part_phrases"] == pytest.approx(2 / 5)


def test_consolidated_clues():
    f = page_features(CONSOLIDE_SOTHEMA)
    assert f["cons_ifrs"] == 1
    assert f["cons_part_du_groupe"] == 2      # part du groupe, intérêts minoritaires
    assert f["cons_non_courants"] == 1


def test_cgnc_non_current_items_are_not_ifrs_clues():
    """« produits non courants » du CPC CGNC ne compte pas comme « non courants » IFRS."""
    f = page_features("VIII PRODUITS NON COURANTS 2,79 0,00\nIX CHARGES NON COURANTES 1,00 0,00\n")
    assert f["cons_non_courants"] == 0


def test_position_and_neighbours():
    pages = ["Sommaire", CPC_MICRODATA, COMMENTAIRE_HPS]
    rows = document_features(pages)
    assert [r["position"] for r in rows] == [0.0, 0.5, 1.0]
    assert rows[1]["prec_n_caracteres"] == len("Sommaire")
    assert rows[1]["suiv_n_variation"] == 1
    assert rows[0]["prec_n_caracteres"] == 0      # pas de page précédente
    assert rows[2]["suiv_lib_cpc"] == 0           # pas de page suivante


def test_no_company_specific_variable():
    names = feature_names()
    assert len(names) == 3 * len(NOMS) + 1
    assert not any(n in names for n in ("page", "societe", "annee"))


def test_scanned_page():
    assert is_scanned_page("MAGHREB STEEL FINANCIER 2025") is True
    assert is_scanned_page("x" * 200) is False
