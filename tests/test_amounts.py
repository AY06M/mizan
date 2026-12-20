"""Tests de la lecture des montants (cas tirés des vrais rapports)."""

import pytest

from mizan.amounts import find_amounts, parse_amount


@pytest.mark.parametrize(
    "text, expected",
    [
        ("938 308 672,73", 938_308_672.73),          # espaces (CTM)
        ("5.876.223.646,82", 5_876_223_646.82),      # points (Marsa Maroc)
        ("12 983 162 971,90", 12_983_162_971.90),  # espaces insécables
        ("-50 266 102,93", -50_266_102.93),           # perte (Lesieur Cristal)
        ("−50 266 102,93", -50_266_102.93),      # signe moins typographique
        ("(1 234,56)", -1_234.56),                    # négatif entre parenthèses
        ("672,73", 672.73),
        ("231 277 196", 231_277_196.0),               # entier avec séparateurs
        ("465\u2009520\u2009462,91", 465_520_462.91),  # espace fine U+2009 (Microdata)
        ("465\u2007520\u2007462,91", 465_520_462.91),  # espace tabulaire U+2007
    ],
)
def test_parse_amount(text, expected):
    assert parse_amount(text) == pytest.approx(expected)


@pytest.mark.parametrize("text", ["2025", "(2)", "31/12/2025", "abc", "1 + 2"])
def test_ignore_non_amounts(text):
    assert parse_amount(text) is None


def test_find_amounts_on_a_total_line():
    line = "TOTAL GÉNÉRAL I + II + III 1 607 329 226,48 669 020 553,75 938 308 672,73 1 047 882 072,55"
    assert find_amounts(line) == pytest.approx(
        [1_607_329_226.48, 669_020_553.75, 938_308_672.73, 1_047_882_072.55]
    )


def test_find_amounts_ignores_dates_and_years():
    line = "Exercice du 01/01/2025 au 31/12/2025 : 70 171 925,75"
    assert find_amounts(line) == pytest.approx([70_171_925.75])


@pytest.mark.parametrize(
    "zone, clean",
    [
        (" 938 308 672,73 1 047 882 072,55", True),
        (" - - 70 171 925,75 69 887 786,57", False),  # CTM : tiret détaché devant un montant, relu par position
        (" 365 024 673 205 624 402", False),          # Akdital : entiers collés
        (" 6 248 419 3259293  6 300 721", False),     # Maroc Telecom : sans séparateur
        (" 2 995 223 507,992 877 896 279,50", False),  # SBM : décimales collées
        ("", True),
    ],
)
def test_is_clean_zone(zone, clean):
    from mizan.amounts import is_clean_zone
    assert is_clean_zone(zone) is clean


def test_thin_space_line_is_clean():
    """Microdata : une ligne à espaces fines se lit dans le texte brut, sans relecture."""
    from mizan.amounts import is_clean_zone
    zone = " 478\u2009670\u2009872,02 13\u2009150\u2009409,11 465\u2009520\u2009462,91 375\u2009148\u2009331,31"
    assert is_clean_zone(zone) is True
    assert find_amounts(zone) == pytest.approx([478_670_872.02, 13_150_409.11, 465_520_462.91, 375_148_331.31])


def test_detached_dash_makes_zone_unclean():
    from mizan.amounts import has_detached_dash, is_clean_zone
    assert has_detached_dash("1 245 682 101,94 - 3 007 221,79") is True
    assert is_clean_zone(" 1 245 682 101,94 - 3 007 221,79 1 242 674 880,15") is False
    assert has_detached_dash("-3 007 221,79") is False          # signe collé : lu par le texte
    assert is_clean_zone(" -3 007 221,79 1 242 674 880,15") is True
    assert has_detached_dash("- -") is False                    # tirets seuls, sans montant derrière
