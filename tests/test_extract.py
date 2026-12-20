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


# B1 : repérage par les libellés du modèle normal CGNC, sans le mot « BILAN ».
STOKVIS_ACTIF = """ETATS FINANCIERS
Comptes Sociaux
Immobilisations en non valeurs→[A] 30.460,80 121.843,20
Trésorerie-Actif 446.950,80 446.950,80 2.312.477,81
TOTAL GENERAL I+II+III 966.666.551,72 622.237.659,79 344.428.891,93 385.784.818,93
Créances de l'actif circulant→[G] 474.544.541,19
"""


def test_cgnc_actif_without_word_bilan():
    kind, is_bilan, is_cpc = classify_page(STOKVIS_ACTIF)
    assert (kind, is_bilan, is_cpc) == ("sociaux", True, False)


def test_cgnc_passif_without_word_bilan():
    page = "Capitaux propres\nDettes de financement (C)\nTOTAL GENERAL I+II+III"
    assert classify_page(page)[1] is True
    page = "Total des capitaux propres (A)\nDettes du passif circulant (F)"
    assert classify_page(page)[1] is True


def test_cgnc_cpc_without_title():
    page = "I PRODUITS D’EXPLOITATION\nII CHARGES D’EXPLOITATION\nXIII RÉSULTAT NET"
    assert classify_page(page)[2] is True


def test_one_cgnc_label_is_not_enough():
    assert classify_page("Actif circulant : commentaire du rapport de gestion")[1] is False
    assert classify_page("Capitaux propres en hausse de 10 %")[1] is False


def test_cgnc_labels_do_not_override_exclusions():
    page = "TABLEAU DE FINANCEMENT\nCapitaux propres\nDettes de financement"
    assert classify_page(page)[1] is False


def test_stokvis_total_actif_found():
    fig = extract_figures([STOKVIS_ACTIF], StatementPages(bilan=[1]))
    assert fig.total_actif.n == pytest.approx(344_428_891.93)
    assert fig.total_actif.n1 == pytest.approx(385_784_818.93)


# B2 : « TOTAL - ACTIF », « TOTAL ACTIF », « TOTAL PASSIF ».
@pytest.mark.parametrize("label", ["TOTAL - ACTIF", "TOTAL ACTIF", "TOTAL – ACTIF"])
def test_total_actif_labels(label):
    page = f"BILAN ACTIF\n{label} 1 000 000,00 400 000,00 600 000,00 500 000,00\n"
    fig = extract_figures([page], StatementPages(bilan=[1]))
    assert fig.total_actif.n == pytest.approx(600_000.0)


def test_total_passif_label():
    page = "BILAN PASSIF\nTOTAL - PASSIF 600 000,00 500 000,00\n"
    fig = extract_figures([page], StatementPages(bilan=[1]))
    assert fig.total_passif.n == pytest.approx(600_000.0)


@pytest.mark.parametrize("label", ["TOTAL ACTIF CIRCULANT", "TOTAL ACTIF IMMOBILISÉ",
                                   "TOTAL - ACTIF CIRCULANT", "TOTAL PASSIF CIRCULANT"])
def test_qualified_totals_are_not_balance_totals(label):
    page = f"BILAN\n{label} 1 000 000,00 400 000,00 600 000,00 500 000,00\n"
    fig = extract_figures([page], StatementPages(bilan=[1]))
    assert fig.total_actif is None and fig.total_passif is None


def test_total_actif_without_cgnc_structure_is_not_a_passif():
    """SBM p. 59 : « TOTAL - ACTIF » d'un tableau de synthèse (net seulement) n'est pas le passif."""
    page = "BILAN ACTIF ( EN MILLIERS DE DIRHAMS)\nTOTAL - ACTIF 2 460 508 2 390 746\n"
    fig = extract_figures([page], StatementPages(bilan=[1]))
    assert fig.total_actif is None and fig.total_passif is None


# B3 : sans relecture possible, une ligne ambiguë n'est pas lue.
class _AmbiguousReader:
    def amounts(self, page, label, zone_digits, rules=None):
        return "ambigu"


def test_ambiguous_net_income_is_not_verifiable():
    page = ("BILAN PASSIF\nRésultat net de l’exercice (2) 365 024 673 205 624 402\n")
    actif = "BILAN ACTIF\nTOTAL GÉNÉRAL 1 000 000,00 400 000,00 600 000,00 500 000,00\n"
    fig = extract_figures([actif, page], StatementPages(bilan=[1, 2]), _AmbiguousReader())
    assert fig.resultat_net_bilan is not None and fig.resultat_net_bilan.n is None
    assert fig.resultat_net_bilan.lecture == "pdfplumber positions"
    assert fig.resultat_net_bilan.regles == "séparation ambiguë"


def test_clean_lines_are_not_reread():
    """Montants à deux décimales : le texte brut suffit, la relecture n'est pas appelée."""
    class Fail:
        def amounts(self, *args):
            raise AssertionError("relecture inutile")
    pages = [BILAN_CTM_2025, CPC_CTM_2025]
    fig = extract_figures(pages, StatementPages(bilan=[1], cpc=[2]), Fail())
    assert fig.resultat_net_cpc.n == pytest.approx(70_171_925.75)


def test_cgnc_cpc_second_page():
    """Stokvis p. 13 : suite du CPC, sans libellés d'exploitation."""
    page = ("X RESULTAT NON COURANT (VIII-IX) 180.694.286,08 -66.733,03 180.627.553,05 12.166.306,85\n"
            "XII IMPOTS SUR LES RESULTATS 37.321,00 37.321,00 60.058,00\n"
            "XII RESULTAT NET (XI-XII) -551.005,42 18.030.296,39 -12.780.957,98\n")
    assert classify_page(page)[2] is True
    fig = extract_figures([page], StatementPages(cpc=[1]))
    assert fig.resultat_net_cpc.n == pytest.approx(18_030_296.39)
    assert fig.resultat_net_cpc.n1 == pytest.approx(-12_780_957.98)
    assert fig.cpc_colonnes_ok is None   # 3 valeurs : colonnes non traitées


# Traçabilité : méthode de lecture et règle de lecture des montants, par chiffre.
class _FakeReader:
    """Rend les montants déjà découpés et déclare les règles appliquées."""

    def __init__(self, amounts, rules):
        self._amounts, self._rules = amounts, rules

    def amounts(self, page, label, zone_digits, rules=None):
        rules.update(self._rules)
        return self._amounts


def test_trace_of_clean_line_is_fast_text_without_rule():
    fig = extract_figures([BILAN_CTM_2025, CPC_CTM_2025], StatementPages(bilan=[1], cpc=[2]))
    assert {(v.lecture, v.regles) for v in fig.values()} == {("pypdfium2", "")}


def test_trace_of_relayout_page():
    fig = extract_figures([BILAN_CTM_2025, CPC_CTM_2025], StatementPages(bilan=[1], cpc=[2]),
                          lecture={2: "pdfplumber mise en page"})
    assert fig.total_actif.lecture == "pypdfium2"
    assert fig.resultat_net_cpc.lecture == "pdfplumber mise en page"


def test_trace_of_position_rules_and_dated_header():
    from mizan.positions import Amount
    amounts = [Amount(6_248_419, 0, 1, 2020), Amount(3_259_293, 2, 3, 2019), Amount(6_300_721, 4, 5, 2018)]
    reader = _FakeReader(amounts, {"sans séparateurs"})
    page = "XVI- RÉSULTAT NET (TOTAL DES PRODUITS-TOTAL DES CHARGES) 6 248 419 3259293 6 300 721\n"
    fig = extract_figures([page], StatementPages(cpc=[1]), reader)
    assert fig.resultat_net_cpc.n1 == pytest.approx(3_259_293)
    assert fig.resultat_net_cpc.lecture == "pdfplumber positions"
    assert fig.resultat_net_cpc.regles == "en-tête daté ; sans séparateurs"


# --- v0.4-B -------------------------------------------------------------------

BILAN_MICRODATA_2024 = """BILAN ACTIF
TOTAL GENERAL I + II + III 478 670 872,02 13 150 409,11 465 520 462,91 375 148 331,31
BILAN PASSIF
E Résultats nets en instance d'affectation (2) 0,00 0,00
N Résultats net de l'exercice (2) 67 814 205,42 57 202 808,65
TOTAL GENERAL I + II + III 465 520 462,91 375 148 331,31
"""

# Microdata 2024, p. 23-24 : (1) rempli sur les lignes de détail et les totaux,
# (1) = (2) = 0 sur toutes les lignes de résultat.
CPC_MICRODATA_2024 = """COMPTE DE PRODUITS ET CHARGES
Total I 903 614 170,23 0,00 903 614 170,23 753 999 214,01
III RESULTAT D'EXPLOITATION ( I-II ) 0,00 0,00 96 527 062,74 90 432 098,98
VI RESULTAT FINANCIER (IV-V) 0,00 0,00 -2 062 337,23 -4 122 253,33
VII RESULTAT COURANT (III+VI) 0,00 0,00 94 464 725,51 86 309 845,65
X RESULTAT NON COURANT (VIII-IX) 0,00 0,00 -2 509 432,09 -5 834 874,00
XI RESULTAT AVANT IMPOT (VII ± X) 0,00 0,00 91 955 293,42 80 474 971,65
XIII RESULTAT NET (XI-XII) 0,00 0,00 67 814 205,42 57 202 808,65
XIV TOTAL DES PRODUITS (I+IV+VIII) 0,00 0,00 914 127 073,94 765 150 218,51
XVI RESULTAT NET 0,00 0,00 67 814 205,42 57 202 808,65
"""


def test_plural_net_income_label_and_reference_is_not_negative():
    """« Résultats net de l'exercice (2) » : libellé accepté, le renvoi (2) n'est pas un montant."""
    fig = extract_figures([BILAN_MICRODATA_2024], StatementPages(bilan=[1]))
    assert fig.resultat_net_bilan.n == pytest.approx(67_814_205.42)
    assert fig.resultat_net_bilan.n1 == pytest.approx(57_202_808.65)
    assert "à confirmer" in fig.resultat_net_bilan.regles


def test_singular_net_income_label_has_no_rule():
    fig = extract_figures([BILAN_CTM_2025, CPC_CTM_2025], StatementPages(bilan=[1], cpc=[2]))
    assert fig.resultat_net_bilan.regles == ""


def test_cpc_columns_not_detailed_on_any_result_line():
    fig = extract_figures([CPC_MICRODATA_2024], StatementPages(cpc=[1]))
    assert fig.resultat_net_cpc.n == pytest.approx(67_814_205.42)
    assert fig.cpc_colonnes_non_detaillees is True
    assert fig.cpc_colonnes_ok is None


def test_cpc_net_income_not_detailed_while_other_result_lines_are_fails():
    """Une seule ligne de résultat à (1) = (2) = 0 : l'échec reste."""
    page = CPC_MICRODATA_2024.replace(
        "III RESULTAT D'EXPLOITATION ( I-II ) 0,00 0,00",
        "III RESULTAT D'EXPLOITATION ( I-II ) 96 527 062,74 0,00")
    fig = extract_figures([page], StatementPages(cpc=[1]))
    assert fig.cpc_colonnes_non_detaillees is False
    assert fig.cpc_colonnes_ok is False


def test_cpc_columns_detailed_are_still_checked():
    page = CPC_MICRODATA_2024.replace(
        "XIII RESULTAT NET (XI-XII) 0,00 0,00", "XIII RESULTAT NET (XI-XII) 67 814 205,42 0,00")
    fig = extract_figures([page], StatementPages(cpc=[1]))
    assert fig.cpc_colonnes_non_detaillees is False
    assert fig.cpc_colonnes_ok is True
