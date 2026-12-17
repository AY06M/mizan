"""Tests de l'extraction, sur des lignes recopiées des vrais rapports."""

import pytest

from mizan.extract import extract_figures
from mizan.locate import StatementPages, classify_page

BILAN_CTM_2025 = """BILAN ACTIF
TOTAL GÉNÉRAL I + II + III 1 607 329 226,48 669 020 553,75 938 308 672,73 1 047 882 072,55
BILAN PASSIF
Résultat net de l’exercice (2) 70 171 925,75 69 887 786,57
TOTAL GÉNÉRAL I + II + III 938 308 672,73 1 047 882 072,55
"""

CPC_CTM_2025 = """COMPTE DE PRODUITS ET CHARGES
XIII RÉSULTAT NET (XI - XII) - - 70 171 925,75 69 887 786,57
"""


def test_extract_actif_passif_and_net_income():
    pages = [BILAN_CTM_2025, CPC_CTM_2025]
    fig = extract_figures(pages, StatementPages(bilan=[1], cpc=[2]))
    assert fig.total_actif.n == pytest.approx(938_308_672.73)
    assert fig.total_actif.n1 == pytest.approx(1_047_882_072.55)
    assert fig.total_passif.n == pytest.approx(938_308_672.73)
    assert fig.resultat_net_bilan.n == pytest.approx(70_171_925.75)
    assert fig.resultat_net_cpc.n == pytest.approx(70_171_925.75)
    assert fig.total_actif.page == 1 and fig.resultat_net_cpc.page == 2


def test_jet_contractors_labels():
    """Jet Contractors écrit « TOTAL ACTIF (I + II + III) » au lieu de « TOTAL GÉNÉRAL »."""
    page = """BILAN ACTIF BILAN PASSIF
TOTAL ACTIF ( I + II + III) 5 827 659 777,17 180 757 910,50 5 646 901 866,67 3 921 073 795,93
TOTAL PASSIF (I + II + III) 5 646 901 866,67 3 921 073 795,93
"""
    fig = extract_figures([page], StatementPages(bilan=[1]))
    assert fig.total_actif.n == pytest.approx(5_646_901_866.67)
    assert fig.total_passif.n == pytest.approx(5_646_901_866.67)


def test_actif_and_passif_on_the_same_line():
    """Quand actif et passif sont côte à côte, leurs totaux finissent sur une seule ligne."""
    page = ("BILAN ACTIF PASSIF\nTOTAL GÉNÉRAL 6 719 655 193,88 2 720 098 374,91 3 999 556 818,97 "
            "3 920 874 414,72 3 999 556 818,97 3 920 874 414,72\n")
    fig = extract_figures([page], StatementPages(bilan=[1]))
    assert fig.total_actif.n == pytest.approx(3_999_556_818.97)
    assert fig.total_passif.n == pytest.approx(3_999_556_818.97)


def test_total_followed_by_another_label():
    """LafargeHolcim : le total du passif et le résultat du CPC partagent une ligne."""
    page = ("BILAN PASSIF\nTOTAL GÉNÉRAL I+II+III 16 426 195 969,31 16 679 022 669,46 "
            "XIII RÉSULTAT NET (XI-XII) 1 940 785 515,45 1 680 975 704,46\n")
    fig = extract_figures([page], StatementPages(bilan=[1]))
    assert fig.total_passif.n == pytest.approx(16_426_195_969.31)
    assert fig.total_passif.n1 == pytest.approx(16_679_022_669.46)


def test_cpc_four_columns():
    """Colonnes (1) exercice + (2) exercices précédents = (3) total ; (4) exercice précédent."""
    page = ("COMPTE DE PRODUITS ET CHARGES\nXIII RÉSULTAT NET (XI-XII) 631 797 096,52 "
            "62 886 357,74 694 683 454,26 937 554 578,11\n")
    fig = extract_figures([page], StatementPages(cpc=[1]))
    assert fig.resultat_net_cpc.n == pytest.approx(694_683_454.26)
    assert fig.resultat_net_cpc.n1 == pytest.approx(937_554_578.11)
    assert fig.cpc_colonnes_ok is True


def test_cpc_net_income_below_one_thousand():
    page = (
        "XIII RÉSULTAT NET (XI-XII) 499,20 32,90 532,10 1 000,00\n"
    )
    fig = extract_figures([page], StatementPages(cpc=[1]))
    assert fig.resultat_net_cpc.n == pytest.approx(532.10)
    assert fig.resultat_net_cpc.n1 == pytest.approx(1_000.00)
    assert fig.cpc_colonnes_ok is True


def test_social_balance_with_consolidated_reference_in_footer():
    page = "BILAN ACTIF\n" + "\n".join(
        f"Ligne {number}" for number in range(2, 11)
    ) + "\nVoir comptes consolidés"
    kind, is_bilan, _ = classify_page(page)
    assert kind == "sociaux"
    assert is_bilan is True


def test_classify_excludes_soldes_de_gestion():
    kind, is_bilan, _ = classify_page("ÉTAT DES SOLDES DE GESTION ... BILAN ... ACTIF ... TOTAL GÉNÉRAL")
    assert kind == "sociaux" and is_bilan is False


def test_classify_consolidated():
    kind, is_bilan, _ = classify_page("BILAN CONSOLIDÉ (ACTIF)")
    assert kind == "consolides" and is_bilan is True


def test_net_income_of_bilan_anchored_on_total_actif_page():
    """Un « résultat net de l'exercice » éloigné du total de l'actif (synthèse) est ignoré."""
    synthese = "BILAN\nRésultat net de l'exercice 343 357 215 357\n"
    actif = "BILAN ACTIF\nTOTAL GÉNÉRAL 1 000 000,00 400 000,00 600 000,00 500 000,00\n"
    passif = "BILAN PASSIF\nRésultat net de l'exercice 70 171,75 69 887,57\nTOTAL GÉNÉRAL 600 000,00 500 000,00\n"
    fig = extract_figures([synthese, "", actif, passif], StatementPages(bilan=[1, 3, 4]))
    assert fig.resultat_net_bilan.page == 4
    assert fig.resultat_net_bilan.n == pytest.approx(70_171.75)


def test_net_income_of_bilan_not_verifiable_without_total_actif():
    """SBM v0.2 : sans total de l'actif, le résultat du bilan n'est pas retenu."""
    page = "BILAN PASSIF\nRésultat net de l'exercice 343 357 215 357\n"
    fig = extract_figures([page], StatementPages(bilan=[1]))
    assert fig.total_actif is None and fig.resultat_net_bilan is None
