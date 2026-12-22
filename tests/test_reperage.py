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
    coherent = resolve_ambiguity(
        [_essai(1e6, 1e5, (20, 21, 24)), _essai(1e6, 1e5, (44, 45, 47))], pages, "Microdata")
    assert coherent == []


def test_issuer_header_is_shown_but_does_not_decide():
    pages = _doc({20: "MICRODATA SA\nBILAN", 21: "MICRODATA SA", 26: "DGSM\nBILAN"})
    social, filiale = _essai(1e6, 1e5, (20, 21, 24)), _essai(5e6, 2e5, (26, 27, 30))
    coherent = resolve_ambiguity([filiale, social], pages, "Microdata")
    assert len(coherent) == 2
    assert "actif p. 26" in coherent[0] and "(0 en-tête(s)" in coherent[0]
    assert "actif p. 20" in coherent[1] and "(2 en-tête(s)" in coherent[1]


def test_failing_sets_do_not_count():
    pages = _doc({})
    bad = _essai(5e6, 2e5, (26, 27, 30))
    bad.figures.total_passif = Value(4e6, 4e6, 27, "")
    bad.checks = run_checks(bad.figures)
    assert resolve_ambiguity([_essai(1e6, 1e5, (20, 21, 24)), bad], pages, "X") == []


def test_consolidation_terms_classify_page_as_consolidated():
    from mizan.locate import classify_page

    body = "BILAN ACTIF\nIMMOBILISATIONS EN NON VALEURS\nACTIF CIRCULANT\n"
    assert classify_page(body)[0] == "sociaux"
    for term in ("Ecarts d'acquisition", "Titres mis en équivalence", "Intérêts minoritaires",
                 "Résultat net part du groupe", "Clients hors groupe"):
        assert classify_page(body + term + " 1 000")[0] == "consolides", term


def test_candidates_above_threshold_or_best_one(monkeypatch):
    from mizan import pipeline

    class Fake:
        def scores(self, texts):
            n = len(texts)
            return {"actif": [0.9, 0.6, 0.55, 0.52][:n] + [0.0] * (n - 4),
                    "passif": [0.2, 0.4] + [0.0] * (n - 2),
                    "cpc": [0.0, 0.0, 0.7] + [0.0] * (n - 3)}

    text = "texte lisible " * 30
    monkeypatch.setattr(pipeline, "_Extracteur", None)  # aucune extraction ne doit être lancée
    monkeypatch.setattr(pipeline, "_combinations", lambda *a, **k: [])
    monkeypatch.setattr(pipeline, "partial_scan_status", lambda pages: None)
    base = dict(file="f.pdf", societe="X", annee=2025, nb_pages=6)
    r = pipeline._analyse_classifier(None, [text] * 6, base, "sociaux", Fake())
    tried = {e: [x.page for x in v] for e, v in r.reperage.essayees.items()}
    assert tried == {"actif": [1, 2, 3], "passif": [2], "cpc": [3]}


def test_roman_only_total_on_cgnc_passif_page():
    from mizan.extract import REGLE_TOTAL_ROMAIN_SEUL, extract_figures
    from mizan.locate import StatementPages

    actif = ("BILAN ACTIF\nTOTAL GENERAL I+II+III 1 311 443 008,50 140 448 527,88 "
             "1 170 994 480,62 1 147 071 774,97\n")
    passif = ("BILAN PASSIF\nCAPITAUX PROPRES\nDETTES DE FINANCEMENT\n"
              "TOTAL I+II+III 1 170 994 480,62 1 147 071 774,97\n")
    fig = extract_figures([actif, passif], StatementPages(bilan=[1, 2]))
    assert fig.total_passif.n == 1_170_994_480.62 and fig.total_passif.page == 2
    assert REGLE_TOTAL_ROMAIN_SEUL in fig.total_passif.regles
    # Sans les masses du passif CGNC, la ligne n'est pas un total du passif.
    other = "TABLEAU\nTOTAL I+II+III 1 170 994 480,62 1 147 071 774,97\n"
    assert extract_figures([actif, other], StatementPages(bilan=[1, 2])).total_passif is None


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
    from mizan.page_classifier import PageClassifier, sha256

    texts = ["bilan actif immobilisations circulant", "bilan passif capitaux propres dettes",
             "compte de produits et charges exploitation", "rapport de gestion activite",
             "bilan actif immobilisations tresorerie", "bilan passif capitaux dettes financement",
             "produits et charges resultat net", "gouvernance conseil activite"]
    labels = {"actif": [1, 0, 0, 0, 1, 0, 0, 0], "passif": [0, 1, 0, 0, 0, 1, 0, 0],
              "cpc": [0, 0, 1, 0, 0, 0, 1, 0]}
    model = PageClassifier.train(texts, labels)
    model.save(tmp_path / "m.joblib")
    again = PageClassifier.load(tmp_path / "m.joblib", empreinte=sha256(tmp_path / "m.joblib"))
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


def test_model_with_another_fingerprint_is_refused(tmp_path):
    from mizan.page_classifier import ClassifierUnavailable, PageClassifier

    (tmp_path / "autre.joblib").write_bytes(b"pas le modele evalue")
    with pytest.raises(ClassifierUnavailable, match="empreinte SHA-256"):
        PageClassifier.load(tmp_path / "autre.joblib")


def test_default_model_is_the_evaluated_one():
    from mizan.page_classifier import EMPREINTE_MODELE, MODELE_PAR_DEFAUT, sha256

    assert sha256(MODELE_PAR_DEFAUT) == EMPREINTE_MODELE
    assert EMPREINTE_MODELE.startswith("eb2cf05a") and EMPREINTE_MODELE.endswith("56db28")


def test_other_sklearn_version_warns(monkeypatch):
    sklearn = pytest.importorskip("sklearn")
    from mizan.page_classifier import PageClassifier

    monkeypatch.setattr(sklearn, "__version__", "0.0.1")
    with pytest.warns(UserWarning, match="1.9.1"):
        PageClassifier.load()


def test_classifier_is_the_default_mode():
    import contextlib
    import inspect
    import io

    from mizan import cli, pipeline

    assert inspect.signature(pipeline.analyse_report).parameters["reperage"].default == "classifieur"
    with contextlib.redirect_stdout(io.StringIO()) as out, pytest.raises(SystemExit):
        cli.main(["analyse", "--help"])
    assert "classifieur (par défaut)" in out.getvalue()


def test_security_search_uses_all_pages_above_threshold(monkeypatch):
    """Risma : une autre entité au même modèle, hors des 3 premières candidates."""
    from mizan import pipeline

    seen = {}

    def fake_security(extracteur, pages, actifs, passifs, cpcs, skip=None):
        seen.update(actif=actifs, passif=passifs, cpc=cpcs)
        return []

    class FakeExtracteur:
        def __init__(self, path, pages, ocr=None):
            pass

        def run(self, where):
            fig = Figures()
            return fig, run_checks(fig), "pypdfium2"

        def close(self):
            pass

    class Fake:
        def scores(self, texts):
            n = len(texts)
            return {"actif": [0.98] * 5 + [0.1] * (n - 5), "passif": [0.97] * 5 + [0.1] * (n - 5),
                    "cpc": [0.2] * 5 + [0.96] * 5 + [0.1] * (n - 10)}

    monkeypatch.setattr(pipeline, "_Extracteur", FakeExtracteur)
    monkeypatch.setattr(pipeline, "_security_sets", fake_security)
    monkeypatch.setattr(pipeline, "partial_scan_status", lambda pages: None)
    base = dict(file="f.pdf", societe="X", annee=2024, nb_pages=12)
    r = pipeline._analyse_classifier(None, ["texte lisible " * 30] * 12, base, "sociaux", Fake())
    assert len(r.reperage.essayees["actif"]) == 3
    assert seen["actif"] == [1, 2, 3, 4, 5] and seen["cpc"] == [6, 7, 8, 9, 10]
