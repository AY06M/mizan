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


def _val(n, n1, page):
    from mizan.extract import Value
    return Value(n, n1, page=page, line="", unite="dirhams")


def test_combine_keeps_each_verified_pair():
    """Stokvis : le texte rapide lit le résultat net, la relecture lit le total du passif."""
    from mizan.extract import Figures
    from mizan.pipeline import combine
    fast = Figures(total_actif=_val(344.0, 385.0, 10), total_passif=None,
                   resultat_net_bilan=_val(18.0, -12.0, 11), resultat_net_cpc=_val(18.0, -12.0, 13))
    layout = Figures(total_actif=_val(344.0, 385.0, 10), total_passif=_val(344.0, 385.0, 11),
                     resultat_net_bilan=_val(18.0, -12.0, 11), resultat_net_cpc=None)
    merged = combine(fast, layout)
    assert merged.total_passif is layout.total_passif
    assert merged.resultat_net_cpc is fast.resultat_net_cpc
    assert merged.unite == "dirhams"


def test_combine_drops_unanchored_net_income():
    from mizan.extract import Figures
    from mizan.pipeline import combine
    fast = Figures(total_actif=None, resultat_net_bilan=_val(18.0, None, 40), resultat_net_cpc=_val(18.0, None, 41))
    layout = Figures(total_actif=_val(344.0, None, 10), total_passif=_val(344.0, None, 11))
    assert combine(fast, layout).resultat_net_bilan is None


def test_partial_scan_runs():
    from mizan.pipeline import partial_scan_status, scanned_runs
    text, scan = "x" * 1500, "x" * 31            # Maghreb Steel : 31 caractères sur les pages scannées
    pages = [text] * 3 + [scan] * 5 + [text] + [scan] * 4 + [text]
    assert scanned_runs(pages) == [(4, 8)]        # la suite de 4 pages ne compte pas
    assert partial_scan_status(pages).endswith("(pages 4-8)")
    assert scanned_runs([text] * 2 + [scan] * 6) == [(3, 8)]   # suite en fin de document
    assert partial_scan_status([text] * 10) is None
