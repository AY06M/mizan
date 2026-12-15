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
