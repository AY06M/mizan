"""Tests de l'unité des montants (titres recopiés des vrais rapports)."""

import pytest

from mizan.extract import extract_figures
from mizan.locate import StatementPages
from mizan.units import A_CONFIRMER, DIRHAMS, MILLIERS, MILLIONS, unit_of, units_announced


@pytest.mark.parametrize(
    "title, unit",
    [
        ("BILAN ACTIF (EN MILLIERS DE MAD)", MILLIERS),             # Maroc Telecom 2020
        ("BILAN ACTIF ( EN MILLIERS DE DIRHAMS)", MILLIERS),        # SBM, tableau de synthèse
        ("Compte de résultat (en KDH)", MILLIERS),
        ("Chiffre d'affaires en KMAD", MILLIERS),
        ("Comptes (en millions de dirhams)", MILLIONS),
        ("BILAN ACTIF (MONTANTS EN DHS)", DIRHAMS),                 # Akdital, Sothema
        ("BILAN PASSIF AU 31 DÉCEMBRE 2025 (EN DIRHAMS)", DIRHAMS),  # LafargeHolcim
        ("ACTIF (EN MAD)", DIRHAMS),                                # Marsa Maroc
    ],
)
def test_unit_announced(title, unit):
    assert units_announced(title) == {unit}


def test_thousands_is_not_also_dirhams():
    assert units_announced("en milliers de dirhams") == {MILLIERS}


def test_no_unit_with_decimals_is_dirhams():
    assert unit_of("BILAN PASSIF", "TOTAL GÉNÉRAL 938 308 672,73 1 047 882 072,55") == DIRHAMS


def test_no_unit_without_decimals_is_to_confirm():
    assert unit_of("BILAN PASSIF", "TOTAL GÉNÉRAL 39 841 922 41 505 461") == A_CONFIRMER


def test_two_different_units_on_a_page_is_to_confirm():
    page = "Bilan (en dirhams)\nCommentaire : chiffre d'affaires en millions de dirhams"
    assert unit_of(page, "TOTAL 1 234,56") == A_CONFIRMER


def test_maroc_telecom_total_converted_to_dirhams():
    """Maroc Telecom 2020 : total du bilan 39 841 922 KDH, soit environ 39,8 milliards de dirhams."""
    actif = ("BILAN ACTIF (EN MILLIERS DE MAD)\n"
             "TOTAL GÉNÉRAL 50 123 456 10 281 534 39 841 922 41 505 461\n")
    passif = ("BILAN PASSIF (EN MILLIERS DE MAD)\n"
              "Résultat net de l'exercice 6 248 419 3 259 293\n"
              "TOTAL GÉNÉRAL 39 841 922 41 505 461\n")
    fig = extract_figures([actif, passif], StatementPages(bilan=[1, 2]))
    assert fig.total_actif.n == pytest.approx(39_841_922_000.0)
    assert fig.total_actif.n1 == pytest.approx(41_505_461_000.0)
    assert fig.total_passif.n == pytest.approx(39_841_922_000.0)
    assert fig.resultat_net_bilan.n1 == pytest.approx(3_259_293_000.0)
    assert fig.unite == MILLIERS and fig.total_actif.facteur == 1000.0


def test_millions_totals_are_not_filtered_out():
    """En millions, un total de 39 842 est bien un total de bilan (seuil appliqué en dirhams)."""
    page = "BILAN (EN MILLIONS DE DIRHAMS)\nTOTAL GÉNÉRAL 50 123 10 281 39 842 41 505\n"
    fig = extract_figures([page], StatementPages(bilan=[1]))
    assert fig.total_actif.n == pytest.approx(39_842_000_000.0)
    assert fig.unite == MILLIONS
