"""Repérage : combinaisons de pages, sécurité contre les jeux d'états cohérents multiples."""

import pytest

from mizan.checks import run_checks
from mizan.extract import Figures, Value
from mizan.pipeline import (_Essai, _cpc_group, _combinations, _eligible, header_names_issuer,
                            resolve_ambiguity, signature)


def _essai(actif, net, pages):
    a, p, c = pages
    fig = Figures(total_actif=Value(actif, actif, a, ""), total_passif=Value(actif, actif, p, ""),
                  resultat_net_bilan=Value(net, net, p, ""), resultat_net_cpc=Value(net, net, c, ""))
    return _Essai(fig, run_checks(fig), "pypdfium2")


def _doc(heads: dict[int, str], n=30):
    return [heads.get(i, "AUTRE SOCIETE\nTexte") for i in range(1, n + 1)]


def test_header_names_issuer_ignores_case_accents_and_punctuation():
    assert header_names_issuer("LABEL VIE S.A.\nBILAN (actif)", "Label'Vie")
    assert header_names_issuer("Société : LAFARGEHOLCIM MAROC\nBilan", "LafargeHolcim Maroc")
    assert not header_names_issuer("\n".join(["ligne"] * 10 + ["MICRODATA"]), "Microdata")


def test_single_coherent_set_is_not_ambiguous():
    pages = _doc({})
    chosen, coherent = resolve_ambiguity(
        [_essai(1e6, 1e5, (20, 21, 24)), _essai(1e6, 1e5, (44, 45, 47))], pages, "Microdata")
    assert chosen is None and coherent == []


def test_issuer_header_breaks_the_tie():
    pages = _doc({20: "MICRODATA SA\nBILAN", 21: "MICRODATA SA", 26: "DGSM\nBILAN"})
    social, filiale = _essai(1e6, 1e5, (20, 21, 24)), _essai(5e6, 2e5, (26, 27, 30))
    chosen, coherent = resolve_ambiguity([filiale, social], pages, "Microdata")
    assert chosen is social
    assert len(coherent) == 2


def test_remaining_tie_is_reported_as_ambiguous():
    pages = _doc({})
    chosen, coherent = resolve_ambiguity(
        [_essai(1e6, 1e5, (20, 21, 24)), _essai(5e6, 2e5, (26, 27, 30))], pages, "Microdata")
    assert chosen is None
    assert len(coherent) == 2 and "actif p. 26" in coherent[1]


def test_failing_sets_do_not_count():
    pages = _doc({})
    bad = _essai(5e6, 2e5, (26, 27, 30))
    bad.figures.total_passif = Value(4e6, 4e6, 27, "")
    bad.checks = run_checks(bad.figures)
    chosen, coherent = resolve_ambiguity([_essai(1e6, 1e5, (20, 21, 24)), bad], pages, "X")
    assert chosen is None and coherent == []


def test_signature_rounds_to_presentation_unit():
    a, b = _essai(1_000_000.4, 1e5, (1, 1, 2)), _essai(1_000_000.0, 1e5, (3, 3, 4))
    assert signature(a.figures) == signature(b.figures)


def test_cpc_group_adds_neighbouring_candidates():
    assert _cpc_group(24, [46, 23, 24]) == [23, 24]
    assert _cpc_group(46, [46, 23, 24]) == [46]


def test_combinations_deduplicate_and_sum_ranks():
    rang = {"actif": {20: 1, 21: 2}, "passif": {21: 1, 20: 2}, "cpc": {23: 1, 24: 2}}
    combos = _combinations([20, 21], [21, 20], [23, 24], rang)
    keys = [(tuple(w.bilan), tuple(w.cpc)) for w, _ in combos]
    assert len(keys) == len(set(keys))
    assert ((20, 21), (23, 24)) in keys
    assert combos[0][1] == 3


def test_eligible_pages_exclude_consolidated_titles_and_scans():
    body = "\n" + "IMMOBILISATIONS EN NON VALEURS 1 000 " * 10
    assert _eligible("BILAN ACTIF" + body)
    assert not _eligible("COMPTES CONSOLIDES\nBILAN ACTIF" + body)
    assert not _eligible("BILAN")


def test_classifier_roundtrip(tmp_path):
    pytest.importorskip("sklearn")
    from mizan.page_classifier import PageClassifier

    texts = ["bilan actif immobilisations circulant", "bilan passif capitaux propres dettes",
             "compte de produits et charges exploitation", "rapport de gestion activite",
             "bilan actif immobilisations tresorerie", "bilan passif capitaux dettes financement",
             "produits et charges resultat net", "gouvernance conseil activite"]
    labels = {"actif": [1, 0, 0, 0, 1, 0, 0, 0], "passif": [0, 1, 0, 0, 0, 1, 0, 0],
              "cpc": [0, 0, 1, 0, 0, 0, 1, 0]}
    model = PageClassifier.train(texts, labels)
    model.save(tmp_path / "m.joblib")
    again = PageClassifier.load(tmp_path / "m.joblib")
    scores = again.scores(["bilan actif immobilisations", "rapport activite"])
    assert scores["actif"][0] > scores["actif"][1]


def test_cli_reports_missing_classifier(tmp_path, monkeypatch, capsys):
    from mizan import cli, page_classifier

    (tmp_path / "rapport.pdf").touch()

    def unavailable(path=None):
        raise page_classifier.ClassifierUnavailable("Le repérage par classifieur demande scikit-learn.")

    monkeypatch.setattr(page_classifier.PageClassifier, "load", staticmethod(unavailable))
    assert cli.main(["analyse", str(tmp_path), "--reperage", "classifieur"]) == 2
    assert "scikit-learn" in capsys.readouterr().err
