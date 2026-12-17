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


def test_scanned_document_detection():
    from mizan.pipeline import SEUIL_SCAN, is_scanned
    assert is_scanned(["", "  ", "12"]) is True                   # Dari Couspate : 0 caractère/page
    assert is_scanned(["x" * 1073] * 3) is False                  # Stokvis : le plus bas du jeu dev
    assert is_scanned(["x" * (SEUIL_SCAN - 1)]) is True


def test_identify_reads_sources_csv(tmp_path):
    from mizan.pipeline import identify
    (tmp_path / "sources.csv").write_text(
        "societe,annee,fichier,type_comptes,url_ammc,jeu\n"
        "Maroc Telecom,2020,Maroc_Telecom_doc_enregistrement_universel_2020.pdf,sociaux,,dev\n",
        encoding="utf-8",
    )
    raw = tmp_path / "raw"
    raw.mkdir()
    assert identify(raw / "Maroc_Telecom_doc_enregistrement_universel_2020.pdf") == (
        "Maroc Telecom", 2020, "sociaux")
    # Fichier absent de sources.csv : le nom du fichier.
    assert identify(raw / "Total_RFA_2024_0.pdf") == ("Total", 2024, None)
