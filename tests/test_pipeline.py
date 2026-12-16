"""Tests de la décision de relire les pages d'un rapport."""

from mizan.checks import ECHEC, NON_VERIFIABLE, OK, CheckResult
from mizan.pipeline import needs_retry


def test_needs_retry_on_column_check_failure():
    checks = [
        CheckResult("actif = passif", OK, ""),
        CheckResult("résultat net", OK, ""),
        CheckResult("colonnes du CPC", ECHEC, ""),
    ]
    assert needs_retry(checks) is True


def test_needs_retry_ignores_non_verifiable_columns():
    checks = [
        CheckResult("actif = passif", OK, ""),
        CheckResult("résultat net", OK, ""),
        CheckResult("colonnes du CPC", NON_VERIFIABLE, ""),
    ]
    assert needs_retry(checks) is False
