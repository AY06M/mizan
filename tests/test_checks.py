"""Tests des contrôles comptables."""

from pathlib import Path

import pytest

from mizan.checks import ECHEC, NON_VERIFIABLE, OK, check_continuite, run_checks
from mizan.extract import Figures, Value
from mizan.pipeline import company_key, parse_filename


def _v(n, n1=None):
    return Value(n, n1, page=1, line="")


def test_all_checks_pass():
    fig = Figures(_v(100.0, 90.0), _v(100.0, 90.0), _v(10.0, 8.0), _v(10.0, 8.0), cpc_colonnes_ok=True)
    assert [c.status for c in run_checks(fig)] == [OK, OK, OK, OK, OK]


def test_actif_passif_n1_mismatch_is_detected():
    fig = Figures(total_actif=_v(100.0, 90.0), total_passif=_v(100.0, 95.0))
    statuses = {c.name: c.status for c in run_checks(fig)}
    assert statuses["actif = passif"] == OK
    assert statuses["actif N-1 = passif N-1"] == ECHEC


def test_maroc_telecom_net_income_n1_fails():
    """Maroc Telecom 2020 (KDH) : le CPC donne en N-1 la colonne N-2 (6 300 721), le bilan 3 259 293."""
    bilan = Value(6_248_419_000.0, 3_259_293_000.0, page=201, line="", unite="milliers de dirhams", facteur=1000.0)
    cpc = Value(6_248_419_000.0, 6_300_721_000.0, page=202, line="", unite="milliers de dirhams", facteur=1000.0)
    statuses = {c.name: c.status for c in run_checks(Figures(resultat_net_bilan=bilan, resultat_net_cpc=cpc))}
    assert statuses["résultat net bilan = CPC"] == OK
    assert statuses["résultat net N-1 : bilan = CPC"] == ECHEC


def test_missing_n1_is_not_verifiable():
    fig = Figures(total_actif=_v(100.0), total_passif=_v(100.0))
    statuses = {c.name: c.status for c in run_checks(fig)}
    assert statuses["actif N-1 = passif N-1"] == NON_VERIFIABLE


def test_tolerance_scales_with_unit():
    """En milliers de dirhams, un arrondi d'une unité (1 000 DH) est accepté, pas deux."""
    k = dict(page=1, line="", unite="milliers de dirhams", facteur=1000.0)
    ok = Figures(total_actif=Value(39_841_922_000.0, None, **k), total_passif=Value(39_841_923_000.0, None, **k))
    ko = Figures(total_actif=Value(39_841_922_000.0, None, **k), total_passif=Value(39_841_924_000.0, None, **k))
    assert run_checks(ok)[0].status == OK
    assert run_checks(ko)[0].status == ECHEC


def test_net_income_without_total_actif_is_not_anchored():
    fig = Figures(resultat_net_cpc=_v(10.0))
    check = run_checks(fig)[1]
    assert check.status == NON_VERIFIABLE and "non ancré" in check.detail


def test_actif_passif_mismatch_is_detected():
    fig = Figures(total_actif=_v(1000.0), total_passif=_v(980.0))
    assert run_checks(fig)[0].status == ECHEC


def test_rounding_tolerance_of_one_dirham():
    fig = Figures(total_actif=_v(1000.00), total_passif=_v(1000.80))
    assert run_checks(fig)[0].status == OK


def test_missing_figure_is_not_verifiable():
    assert run_checks(Figures())[0].status == NON_VERIFIABLE


@pytest.mark.parametrize(
    "fig, result_index",
    [
        (Figures(total_actif=_v(None), total_passif=_v(100.0)), 0),
        (Figures(total_actif=_v(100.0), total_passif=_v(None)), 0),
        (Figures(resultat_net_bilan=_v(None), resultat_net_cpc=_v(10.0)), 1),
        (Figures(resultat_net_bilan=_v(10.0), resultat_net_cpc=_v(None)), 1),
    ],
)
def test_missing_numeric_amount_is_not_verifiable(fig, result_index):
    assert run_checks(fig)[result_index].status == NON_VERIFIABLE


def test_continuity_between_two_years():
    fig_2024 = Figures(total_actif=_v(3_921_073_795.93), resultat_net_bilan=_v(76_817_079.29))
    fig_2025 = Figures(total_actif=_v(5_646_901_866.67, 3_921_073_795.93),
                       resultat_net_bilan=_v(139_962_333.47, 76_817_079.29))
    assert [c.status for c in check_continuite(fig_2025, fig_2024)] == [OK, OK]


def test_filename_parsing():
    assert parse_filename(Path("Jet_Contractors_RFA_2025_compressed.pdf")) == ("Jet Contractors", 2025)
    assert company_key("Jet contractors") == company_key("Jet Contractors")


def test_filename_without_rfa_takes_first_20xx_year():
    societe, annee = parse_filename(Path("Maroc_Telecom_doc_enregistrement_universel_2020.pdf"))
    assert annee == 2020 and societe == "Maroc Telecom doc enregistrement universel"
    assert parse_filename(Path("SBM_RFA_2025_0.pdf")) == ("SBM", 2025)
    assert parse_filename(Path("rapport.pdf")) == ("rapport", None)


def test_cpc_columns_not_detailed_is_not_verifiable():
    from mizan.checks import check_cpc_colonnes
    result = check_cpc_colonnes(Figures(cpc_colonnes_non_detaillees=True))
    assert result.status == NON_VERIFIABLE
    assert "non détaillées" in result.detail and "à confirmer" in result.detail
