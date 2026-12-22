"""Lecture OCR (étape E2) : libellés approchés, zone et format des montants,
confirmation par un calcul. Sans docTR : les lignes de mots sont fabriquées."""

from mizan.checks import NON_CONFIRME_OCR, NON_VERIFIABLE, OK, run_checks
from mizan.extract import (LECTURE_OCR, _OCR_BILAN, _OCR_CPC, _ocr_line, extract_figures,
                           format_ok)
from mizan.locate import StatementPages
from mizan.ocr import classe_libelle, normalise_libelle

CW = 5.0  # largeur d'un chiffre, en points


def row(*cells, top=100.0, conf=0.9):
    """Une ligne de mots : chaque cellule est (x0, texte)."""
    return [{"text": t, "x0": x, "x1": x + CW * len(t), "top": top, "bottom": top + 8,
             "confiance": conf} for x, t in cells]


def words(x, text, gap=CW * 0.4):
    """Les mots d'un montant écrit avec séparateurs, à partir de x."""
    out = []
    for piece in text.split():
        out.append((x, piece))
        x += CW * len(piece) + gap
    return out


# --- Libellés -------------------------------------------------------------------

def test_confusion_table_applies_to_labels():
    assert normalise_libelle("TOTAL 1+11+111") == normalise_libelle("TOTAL I+II+III")
    assert normalise_libelle("T0TAL GENERAL") == normalise_libelle("TOTAL GENERAL")


def test_approximate_label_matching():
    assert classe_libelle("RESULTAT NET DEL L'EXERCICE", _OCR_BILAN) == "rn"
    assert classe_libelle("RÉSULTAT NON COURANT", _OCR_CPC) == "_non_courant"
    assert classe_libelle("RESULTAT NET", _OCR_CPC) == "rn"
    assert classe_libelle("IMMOBILISATIONS CORPORELLES", _OCR_BILAN) is None


# --- Format ---------------------------------------------------------------------

def test_format_with_separators():
    assert format_ok(["47", "339", "183,21"])
    assert format_ok(["1545389769"])  # sans séparateurs : non jugé
    assert not format_ok(["473391", "183,21"])
    assert not format_ok(["47", "3391", "183,21"])
    assert not format_ok(["4700", "339", "183"])


# --- Zone des montants ----------------------------------------------------------

def test_zone_starts_at_first_amount_and_skips_note_references():
    r = row((10, "RESULTAT"), (60, "NET"), (90, "(1)"), *words(200, "56 509 255,67"),
            *words(320, "47 339 183,21"))
    key, amounts, _, _ = _ocr_line(r, _OCR_CPC)
    assert key == "rn"
    assert [a.value for a in amounts] == [56509255.67, 47339183.21]


def test_invalid_format_makes_line_unverifiable():
    r = row((10, "TOTAL"), (50, "GENERAL"), *words(200, "473391 183,21"))
    key, amounts, _, _ = _ocr_line(r, _OCR_BILAN)
    assert key == "total" and amounts is None


# --- Confirmation par un calcul -------------------------------------------------

def _bilan_rows(net_n="689 819 897,57", rn="56 509 255,67"):
    actif = row((10, "TOTAL"), (50, "GENERAL"), *words(150, "889 458 327,68"),
                *words(250, "199 638 430,11"), *words(350, net_n), *words(450, "680 111 341,80"),
                top=100)
    passif = row((10, "TOTAL"), (50, "GENERAL"), *words(350, net_n), *words(450, "680 111 341,80"),
                 top=200)
    rnb = row((10, "RESULTAT"), (60, "NET"), (90, "DE"), (110, "L"), (120, "EXERCICE"),
              *words(350, rn), *words(450, "47 339 183,21"), top=150)
    return [actif, rnb, passif]


def _cpc_rows(impots="5 000 000,00"):
    return [
        row((10, "RESULTAT"), (60, "AVANT"), (100, "IMPOTS"), *words(350, "61 509 255,67"),
            *words(450, "52 339 183,21"), top=100),
        row((10, "IMPOTS"), (50, "SUR"), (70, "LES"), (90, "RESULTATS"), *words(350, impots),
            *words(450, "5 000 000,00"), top=120),
        row((10, "RESULTAT"), (60, "NET"), *words(350, "56 509 255,67"),
            *words(450, "47 339 183,21"), top=140),
    ]


def _figures(cpc=None):
    pages = ["x" * 10, "y" * 10]
    where = StatementPages(bilan=[1], cpc=[2])
    return extract_figures(pages, where, None, {1: LECTURE_OCR, 2: LECTURE_OCR},
                           {1: _bilan_rows(), 2: cpc or _cpc_rows()})


def test_ocr_figures_confirmed_by_calculation():
    fig = _figures()
    assert fig.total_actif.lecture == LECTURE_OCR and fig.total_actif.confiance == 0.9
    assert fig.ocr_confirmation == {"bilan": True, "resultat_n": True, "resultat_n1": True}
    status = {c.name: c.status for c in run_checks(fig)}
    assert status["actif = passif"] == OK
    assert status["résultat net bilan = CPC"] == OK
    assert status["résultat net N-1 : bilan = CPC"] == OK


def test_unconfirmed_ocr_result_is_not_verifiable():
    fig = _figures(_cpc_rows(impots="4 000 000,00"))  # RAI − impôts ≠ résultat net en N
    assert fig.ocr_confirmation["resultat_n"] is False
    checks = {c.name: c for c in run_checks(fig)}
    assert checks["résultat net bilan = CPC"].status == NON_VERIFIABLE
    assert checks["résultat net bilan = CPC"].detail.startswith(NON_CONFIRME_OCR)
    assert checks["résultat net N-1 : bilan = CPC"].status == OK


def test_unconfirmed_failure_shows_gap():
    fig = _figures(_cpc_rows(impots="4 000 000,00"))
    fig.resultat_net_cpc.n += 1000.0  # bilan et CPC lus différents, sans confirmation
    c = {c.name: c for c in run_checks(fig)}["résultat net bilan = CPC"]
    assert c.status == NON_VERIFIABLE
    assert c.detail.startswith("écart de 1 000.00 DH, non tenu au centime (chiffre lu par l'image)")


def test_n1_balance_without_indirect_mention():
    c = {c.name: c for c in run_checks(_figures())}["actif N-1 = passif N-1"]
    assert c.status == OK
    assert "indirecte" not in c.detail


def test_ocr_status_gives_pages_and_reason():
    from mizan.checks import run_checks as rc
    from mizan.extract import Figures
    from mizan.pipeline import OCR_SANS_OK, Reperage, ReportResult, _ranges, ocr_status

    assert _ranges([5, 6, 7, 9, 12, 13]) == "5-7, 9, 12-13"
    r = ReportResult(file="x.pdf", societe="X", annee=2025, nb_pages=20, methode="m",
                     pages=StatementPages(bilan=[9, 10], cpc=[11]), figures=Figures(),
                     checks=rc(Figures()), reperage=Reperage(ocr_pages=[9, 10, 11]))
    s = ocr_status(r, [5, 6, 7, 8, 9, 10, 11])
    assert s.startswith(OCR_SANS_OK)
    assert "pages lues à 150 DPI : 5-11 ; états lus à 300 DPI : 9-11" in s
    assert "actif = passif : total de l'actif ou du passif introuvable" in s


def test_unconfirmed_ocr_figures_are_set_apart():
    from mizan.checks import retenir_confirmes

    fig = _figures()  # tout est confirmé
    retenir_confirmes(fig, run_checks(fig))
    assert fig.non_confirmes == []
    assert "indirecte" not in fig.total_actif.regles

    fig = _figures()  # actif N-1 lu par l'image : retenu seulement si actif N-1 = passif N-1
    fig.total_passif.n1 += 1000.0
    retenir_confirmes(fig, run_checks(fig))
    moved = {(x["chiffre"], x["colonne"]) for x in fig.non_confirmes}
    assert ("total_actif", "N-1") in moved and ("total_passif", "N-1") in moved

    fig = _figures(_cpc_rows(impots="4 000 000,00"))  # résultat N non confirmé
    retenir_confirmes(fig, run_checks(fig))
    moved = {(x["chiffre"], x["colonne"]) for x in fig.non_confirmes}
    assert moved == {("resultat_net_cpc", "N"), ("resultat_net_bilan", "N")}
    assert fig.resultat_net_cpc.n is None and fig.resultat_net_cpc.n1 == 47339183.21
    assert all(x["page"] and x["confiance"] for x in fig.non_confirmes)


def test_passif_without_actif_is_not_kept():
    # HPS : total du passif lu par OCR, total de l'actif introuvable.
    from mizan.checks import retenir_confirmes

    fig = _figures()
    fig.total_actif = None
    fig.ocr_confirmation["bilan"] = False
    retenir_confirmes(fig, run_checks(fig))
    assert fig.total_passif is None
    assert {(x["chiffre"], x["colonne"]) for x in fig.non_confirmes} >= {
        ("total_passif", "N"), ("total_passif", "N-1")}
