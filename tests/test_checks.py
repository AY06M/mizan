"""Tests des contrôles comptables."""

from pathlib import Path

import pytest

from mizan.checks import ECHEC, NON_VERIFIABLE, OK, check_continuite, run_checks
from mizan.extract import Figures, Value
from mizan.pipeline import company_key, parse_filename


def _v(n, n1=None):
    return Value(n, n1, page=1, line="")


def test_all_checks_pass():
    fig = Figures(_v(100.0), _v(100.0), _v(10.0), _v(10.0), cpc_colonnes_ok=True)
    assert [c.status for c in run_checks(fig)] == [OK, OK, OK]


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
