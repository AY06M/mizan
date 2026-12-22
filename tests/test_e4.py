"""Étape E4 : tolérance au centime pour les chiffres lus par l'image, double page,
second lecteur Qwen. Sans docTR, sans Ollama, sans PDF : lignes fabriquées."""

import sys
from pathlib import Path

import pytest

from mizan import second_lecteur as qwen
from mizan.checks import EGALITE_MIXTE, NON_VERIFIABLE, OK, check_actif_passif, check_cpc_colonnes, run_checks
from mizan.extract import (CALCUL_LIGNE_ACTIF, LECTURE_OCR, LECTURE_QWEN, Figures, Value, _ocr_bilan,
                           _ocr_cpc, extract_figures)
from mizan.locate import StatementPages
from mizan.pipeline import (FIGURES_PRINCIPALES, SECOND_QWEN, Reperage, ReportResult, _manquants,
                            _second_lecteur)


def ligne(*cellules, moitie=None):
    return qwen._mots(list(cellules), 0.0, moitie)


# --- Point 1 : tolérance au centime ------------------------------------------------

def _fig(actif, passif, lecture=LECTURE_OCR, centimes=True):
    a = Value(actif, None, 1, "", lecture=lecture, centimes=centimes)
    p = Value(passif, None, 1, "", lecture=lecture, centimes=centimes)
    return Figures(total_actif=a, total_passif=p, ocr_confirmation={"bilan": True})


def test_image_with_cents_must_match_to_the_cent():
    r = check_actif_passif(_fig(7_086_494_747.48, 7_086_494_747.46))
    assert r.status == NON_VERIFIABLE
    assert "écart de 0.02 DH" in r.detail and "centime" in r.detail


def test_text_pages_keep_the_rounding_tolerance():
    assert check_actif_passif(_fig(1000.48, 1000.46, lecture="pypdfium2", centimes=False)).status == OK


def test_image_any_gap_is_not_verifiable_even_above_tolerance():
    r = check_actif_passif(_fig(2_044_852_010.0, 2_228_293_484.0, centimes=False))
    assert r.status == NON_VERIFIABLE and "écart de 183 441 474.00 DH" in r.detail
    assert check_actif_passif(_fig(2_044_852_010.0, 2_044_852_010.0, centimes=False)).status == OK


def test_actif_line_confirmation_to_the_cent():
    actifs, passifs, rn = [], [], []
    _ocr_bilan([ligne("TOTAL GENERAL", "10 117 244 373,32", "3 056 343 992,26", "7 060 900 381,04",
                      "7 086 494 747,46")], 1, 1.0, actifs, passifs, rn)
    assert actifs and actifs[0].centimes
    assert actifs[0].ecarts[CALCUL_LIGNE_ACTIF] == pytest.approx(0.02, abs=1e-6)
    fig = extract_figures([""], StatementPages(bilan=[1]), ocr_rows={1: [ligne(
        "TOTAL GENERAL", "10 117 244 373,32", "3 056 343 992,26", "7 060 900 381,04", "7 086 494 747,46")]})
    assert fig.ocr_confirmation["bilan"] is False
    assert fig.ocr_ecarts["bilan"] == pytest.approx(0.02, abs=1e-6)


def test_cpc_columns_to_the_cent():
    net = []
    _ocr_cpc([ligne("RESULTAT NET", "100,00", "0,02", "100,00", "90,00")], 1, net, [])
    v, columns_ok, _ = net[0]
    assert columns_ok is None
    fig = Figures(resultat_net_cpc=v, cpc_colonnes_ok=None, cpc_colonnes_ecart=v.ecarts["(1) + (2) = (3)"])
    r = check_cpc_colonnes(fig)
    assert r.status == NON_VERIFIABLE and "écart de 0.02 DH" in r.detail


# --- Point 2 : double page ------------------------------------------------------------

def test_double_page_passif_never_from_the_actif_half():
    # HPS : le tiret décoratif de la cellule lu comme un moins casse brut − amortissements = net ;
    # la ligne de l'actif ne doit pas devenir le total du passif.
    rows = [ligne("TOTAL GENERAL I+II+III", "2 228 293 484", "- 183 441 474", "2 044 852 010",
                  "1 555 989 769", moitie=0),
            ligne("TOTAL GENERAL (I+II+III)", "2 044 852 010", "1 555 989 769", moitie=1)]
    actifs, passifs, rn = [], [], []
    _ocr_bilan(rows, 95, 1.0, actifs, passifs, rn, LECTURE_QWEN, moities_actif={0})
    assert [(p.n, p.n1) for p in passifs] == [(2_044_852_010.0, 1_555_989_769.0)]
    assert not actifs


def test_actif_half_found_from_its_own_lines():
    from mizan.extract import moities_actif_de
    rows = [ligne("TOTAL GENERAL", "300,00", "100,00", "200,00", "150,00", moitie=0),
            ligne("TOTAL GENERAL", "200,00", "150,00", moitie=1)]
    assert moities_actif_de(rows) == {0}
    assert moities_actif_de([ligne("TOTAL GENERAL", "200,00", "150,00")]) == set()


# --- Point 3 : première cellule qui répète le libellé ----------------------------------

def test_repeated_label_cell_is_dropped():
    l = ["RESULTAT NET DE L'EXERCICE", "RESULTAT NET DE L'EXERCICE", "103.810.954,20", "103.459.197,75"]
    assert qwen.sans_libelle_repete(l) == ["RESULTAT NET DE L'EXERCICE", "103.810.954,20", "103.459.197,75"]
    autre = ["RESULTAT NET", "=", "RESULTAT NET", "86 907 511"]
    assert qwen.sans_libelle_repete(autre) == autre
    assert qwen.sans_libelle_repete(["TOTAL GENERAL", "1 000,00"]) == ["TOTAL GENERAL", "1 000,00"]


def test_frozen_prompt_and_settings_are_those_of_e3():
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
    import e3_lecteurs
    assert qwen.CONSIGNE == e3_lecteurs.QWEN_CONSIGNE
    assert qwen.OPTIONS == e3_lecteurs.QWEN_OPTIONS
    assert qwen.DPI == e3_lecteurs.DPI["qwen3-vl"]
    assert qwen.MODELE == e3_lecteurs.QWEN_MODELE


# --- Point 4 : second lecteur -----------------------------------------------------------

def _resultat(fig: Figures, pages=(1,)) -> ReportResult:
    return ReportResult(file="x.pdf", societe="X", annee=2025, nb_pages=2, methode="m",
                        pages=StatementPages(bilan=[1, 2]), figures=fig, checks=run_checks(fig),
                        reperage=Reperage(ocr_pages=list(pages)))


def test_without_ollama_docTR_alone_with_a_clear_message(monkeypatch):
    def indisponible(pdf, page):
        raise qwen.Indisponible("Ollama ne répond pas à http://localhost:11434")
    monkeypatch.setattr(qwen, "lire_page", indisponible)
    out = _resultat(Figures())
    _second_lecteur(Path("x.pdf"), ["", ""], out, Figures())
    assert out.second_lecteur.appele
    assert "indisponible" in out.second_lecteur.message and "docTR seul" in out.second_lecteur.message
    assert out.figures.total_actif is None


def test_not_called_when_docTR_confirms_everything(monkeypatch):
    v = Value(1.0, 1.0, 1, "")
    fig = Figures(**{n: v for n in FIGURES_PRINCIPALES})
    assert _manquants(fig) == []
    monkeypatch.setattr(qwen, "lire_page", lambda pdf, page: pytest.fail("Qwen appelé"))
    out = _resultat(fig)
    _second_lecteur(Path("x.pdf"), ["", ""], out, fig)
    assert not out.second_lecteur.appele


def test_mixed_equality_traced_and_agreement_not_a_confirmation(monkeypatch):
    import mizan.ocr as ocr
    actif_doctr = [ligne("TOTAL GENERAL", "300 000,00", "100 000,00", "200 000,00", "150 000,00")]
    # docTR : actif lu (confirmé par sa ligne), passif illisible ; Qwen : passif lu.
    doctr = {1: [[dict(w, confiance=0.9) for w in actif_doctr[0]]], 2: []}
    lignes_qwen = {1: [ligne("TOTAL GENERAL", "300 000,00", "100 000,00", "200 000,00", "150 000,00")],
                   2: [ligne("TOTAL GENERAL", "200 000,00", "150 000,00")]}
    monkeypatch.setattr(ocr, "read_page", lambda pdf, page, dpi: doctr[page])
    monkeypatch.setattr(qwen, "lire_page", lambda pdf, page: lignes_qwen[page])
    brut = extract_figures(["", ""], StatementPages(bilan=[1, 2]), ocr_rows=doctr)
    import copy
    out = _resultat(copy.deepcopy(brut), pages=(1, 2))
    from mizan.checks import retenir_confirmes
    retenir_confirmes(out.figures, out.checks)
    _second_lecteur(Path("x.pdf"), ["", ""], out, brut)
    s = out.second_lecteur
    assert out.figures.total_passif.lecture == LECTURE_QWEN
    assert out.figures.total_actif.lecture == LECTURE_OCR
    assert out.checks[0].status == OK and EGALITE_MIXTE in out.checks[0].detail
    assert s.retenus == ["total_passif N", "total_passif N-1"]
    assert "actif = passif" in s.egalites_mixtes
    # Même chiffre lu par les deux lecteurs : affiché, ne compte pas comme confirmation.
    assert any(a.startswith("total_actif N =") for a in s.accords)


def test_cli_without_ollama_says_so_and_runs_docTR_alone(monkeypatch, tmp_path, capsys):
    import mizan.cli as cli
    (tmp_path / "a.pdf").write_bytes(b"%PDF-1.4")
    vus = []

    def analyse(pdf, **options):
        vus.append(options)
        return _resultat(Figures())
    monkeypatch.setattr(cli, "analyse_report", analyse)
    monkeypatch.setattr(qwen, "disponible", lambda: "Ollama ne répond pas à http://localhost:11434")
    assert cli.main(["analyse", str(tmp_path), "--reperage", "regles", "--second-lecteur", "qwen"]) == 0
    assert "second_lecteur" not in vus[0]
    assert "Second lecteur Qwen indisponible" in capsys.readouterr().err
    vus.clear()
    cli.main(["analyse", str(tmp_path), "--reperage", "regles"])
    assert "second_lecteur" not in vus[0]  # désactivé par défaut
