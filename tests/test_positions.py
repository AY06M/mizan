"""Tests de la relecture par position (positions relevées avec pdfplumber sur les vrais rapports)."""

import re

import pytest

from mizan.extract import _NET_INCOME_BILAN, _NET_INCOME_CPC, _TOTAL_LABEL
from mizan.positions import AMBIGU, read_line, segment


def _w(text, x0, x1, top=100.0):
    return {"text": text, "x0": x0, "x1": x1, "top": top}


def _row(spec, top=100.0):
    """spec : « texte@x0-x1 texte@x0-x1 … », comme dans l'exploration des PDF."""
    words = []
    for item in spec.split():
        text, pos = item.rsplit("@", 1)
        x0, x1 = pos.split("-")
        words.append(_w(text, float(x0), float(x1), top))
    return words


AKDITAL_RN_BILAN = _row(
    "Résultat@671.1-700.5 net@702.4-713.9 de@715.8-724.6 l’exercice@726.5-758.2 (2)@762.1-771.8 "
    "365@1004.5-1018.9 024@1020.9-1035.3 673@1037.4-1051.8 205@1083.8-1098.2 624@1100.3-1114.7 402@1116.7-1131.1",
    top=373)

AKDITAL_RN_CPC = _row(
    "XIII@680.1-693.2 RÉSULTAT@701.3-741.8 NET@744.1-760.2 (XI@762.5-773.9 -@776.2-779.8 XII)@782.1-795.9 "
    "363@880.9-895.3 939@897.6-912.0 611@914.3-928.7 1@958.5-963.3 085@965.6-980.0 062@982.3-996.7 "
    "365@1016.9-1031.3 024@1033.6-1048.0 673@1050.3-1064.7 205@1085.0-1099.4 624@1101.7-1116.1 402@1118.4-1132.8",
    top=660)

MT_HEADER = _row("31/12/2020@365.5-406.8 31/12/2019@436.4-477.6 31/12/2018@507.3-548.5", top=152)
MT_RN_CPC = _row(
    "XVI-@70.9-85.7 RÉSULTAT@87.5-122.2 NET@124.0-137.7 (TOTAL@139.5-164.6 DES@166.5-180.3 "
    "PRODUITS-TOTAL@182.1-242.1 DES@243.9-257.7 CHARGES)@259.6-295.8 "
    "6@373.5-377.7 248@379.5-392.2 419@394.0-406.8 3259293@444.3-477.6 6@515.2-519.4 300@521.2-534.0 721@535.8-548.5",
    top=783)


def test_akdital_two_integer_amounts_separated_by_position():
    amounts = read_line([AKDITAL_RN_BILAN], _NET_INCOME_BILAN, "365024673205624402")
    assert [a.value for a in amounts] == [365_024_673, 205_624_402]


def test_akdital_cpc_four_columns():
    amounts = read_line([AKDITAL_RN_CPC], _NET_INCOME_CPC, "3639396111085062365024673205624402")
    assert [a.value for a in amounts] == [363_939_611, 1_085_062, 365_024_673, 205_624_402]


def test_maroc_telecom_amount_without_separator_and_header_years():
    amounts = read_line([MT_HEADER, MT_RN_CPC], _NET_INCOME_CPC, "624841932592936300721")
    assert [a.value for a in amounts] == [6_248_419, 3_259_293, 6_300_721]
    assert [a.year for a in amounts] == [2020, 2019, 2018]


def test_sbm_decimals_glued_to_next_amount():
    """SBM : « 2 995 223 507,992 877 896 279,50 » = 2 995 223 507,99 et 2 877 896 279,50."""
    row = _row("TOTAL@10-30 GÉNÉRAL@32-60 4@300-305 213@307-322 806@324-339 203,75@341-366 "
               "2@600-605 995@607-622 223@624-639 507,992@641-676 877@678-693 896@695-710 279,50@712-737")
    amounts = read_line([row], _TOTAL_LABEL, "421380620375" + "29952235079928778962795" + "0")
    assert [a.value for a in amounts] == pytest.approx([4_213_806_203.75, 2_995_223_507.99, 2_877_896_279.50])


def test_intermediate_gap_is_ambiguous():
    """Écart entre une et deux largeurs de chiffre : on ne devine pas."""
    zone = [_w("365", 0, 15), _w("024", 22, 37)]   # largeur d'un chiffre 5 ; écart 7
    assert segment(zone) == AMBIGU


def test_small_gap_before_non_group_is_ambiguous():
    """« 365 24 » collés : 24 ne peut pas être un groupe de milliers."""
    assert segment([_w("365", 0, 15), _w("24", 17, 27)]) == AMBIGU


def test_dash_is_an_empty_column():
    zone = [_w("-", 0, 4), _w("70", 40, 50), _w("171", 52, 67), _w("925,75", 69, 99)]
    assert [a.value for a in segment(zone)] == [70_171_925.75]


def test_numbers_outside_the_amount_zone_are_ignored():
    """Les chiffres du libellé (« (2) ») et ce qui suit un mot ne font pas partie de la zone."""
    row = AKDITAL_RN_BILAN + [_w("Page", 1140, 1160, 373), _w("2025", 1162, 1182, 373)]
    amounts = read_line([row], _NET_INCOME_BILAN, "365024673205624402")
    assert len(amounts) == 2


def test_line_not_found_is_ambiguous():
    assert read_line([AKDITAL_RN_BILAN], _NET_INCOME_BILAN, "123") == AMBIGU


def test_same_year_twice_is_not_a_column_header():
    """Akdital : « du 01/01/2025 au 31/12/2025 » répété n'est pas un en-tête de colonnes."""
    header = _row("01/01/2025@400-450 31/12/2025@480-530 01/01/2025@1000-1050 31/12/2025@1080-1131", top=50)
    amounts = read_line([header, AKDITAL_RN_BILAN], _NET_INCOME_BILAN, "365024673205624402")
    assert [a.year for a in amounts] == [None, None]


def test_rules_are_reported():
    rules = set()
    read_line([AKDITAL_RN_BILAN], _NET_INCOME_BILAN, "365024673205624402", rules)
    assert rules == {"séparation par position"}
    rules = set()
    read_line([MT_HEADER, MT_RN_CPC], _NET_INCOME_CPC, "624841932592936300721", rules)
    assert rules == {"sans séparateurs"}   # l'en-tête daté est noté par l'extraction
    rules = set()
    row = _row("TOTAL@10-30 GÉNÉRAL@32-60 4@300-305 213@307-322 806@324-339 203,75@341-366 "
               "2@600-605 995@607-622 223@624-639 507,992@641-676 877@678-693 896@695-710 279,50@712-737")
    read_line([row], _TOTAL_LABEL, "4213806203752995223507992877896279" + "50", rules)
    assert rules == {"décimales collées"}
