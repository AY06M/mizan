"""v0.6-C : lignes OCR par distance au centre, point décimal (texte seulement),
déclenchement de l'OCR."""

from mizan.amounts import find_amounts, has_decimal_point, is_clean_zone
from mizan.extract import Figures, Value
from mizan.locate import StatementPages
from mizan.ocr import rows_from_words
from mizan.pipeline import SCAN_PARTIEL, ReportResult, _needs_ocr
from mizan.positions import AMBIGU, segment


def w(text, x0, x1, top, bottom):
    return {"text": text, "x0": x0, "x1": x1, "top": top, "bottom": bottom, "confiance": 0.99}


def test_vertical_margin_letter_does_not_merge_two_lines():
    # Stroc 2025, passif p. 15 (docTR, 300 DPI) : la lettre « N » de l'intitulé
    # vertical de la marge chevauche le résultat net et le total des capitaux propres.
    words = [
        w("Résultat", 120, 160, 244.2, 255.7), w("net", 162, 175, 245.8, 254.9),
        w("476019,82", 430, 470, 244.2, 255.7), w("-12577347,63", 500, 550, 244.2, 255.7),
        w("N", 60, 66, 251.6, 261.5),
        w("Total", 120, 140, 255.7, 267.2), w("capitaux", 150, 185, 255.7, 268.0),
        w("-340892435,83", 420, 470, 255.7, 267.2), w("-341368455,65", 495, 550, 255.7, 267.2),
    ]
    rows = [" ".join(x["text"] for x in r) for r in rows_from_words(words)]
    assert "Résultat net 476019,82 -12577347,63" in rows
    assert not any("476019,82" in r and "Total" in r for r in rows)


def test_decimal_point_on_text_pages():
    # Addoha 2025, bilan actif p. 25 (texte).
    zone = "19.099.559.579.37 1.409.763.618.13 17.689.795.961.24 17.027.405.040.16"
    assert find_amounts(zone) == [19099559579.37, 1409763618.13, 17689795961.24, 17027405040.16]
    assert is_clean_zone(zone) and has_decimal_point(zone)
    assert find_amounts("15 593 839.45") == [15593839.45]
    # Pas de point décimal sans séparateur de milliers (dates, pourcentages).
    assert find_amounts("31.12.24 12.50") == []
    assert not has_decimal_point("5.876.223.646,82")


def test_decimal_point_never_in_ocr_reader():
    zone = [w("17.689.795.961.24", 400, 460, 100, 108)]
    assert segment(zone) == AMBIGU


def _result(where, figures, statut="analysé"):
    return ReportResult(file="x.pdf", societe="X", annee=2025, nb_pages=30, methode="m",
                        pages=where, figures=figures, statut=statut)


def test_ocr_trigger():
    pages = ["texte " * 50] * 30
    pages[27] = ""  # p. 28 scannée
    pages[4] = ""   # p. 5 scannée, loin des états
    v = Value(1.0, 1.0, 26, "l")
    complet = Figures(total_actif=v, total_passif=v, resultat_net_bilan=v, resultat_net_cpc=v)
    sans_cpc = Figures(total_actif=v, total_passif=v, resultat_net_bilan=v)
    # ALM : CPC commencé p. 27, résultat net sur la p. 28 scannée, voisine.
    assert _needs_ocr(_result(StatementPages(bilan=[25, 26], cpc=[27]), sans_cpc), pages)
    # États lus en texte loin des pages scannées : pas d'OCR, même s'il manque un chiffre.
    assert not _needs_ocr(_result(StatementPages(bilan=[12, 13], cpc=[14]), sans_cpc), pages)
    # Rien ne manque : pas d'OCR.
    assert not _needs_ocr(_result(StatementPages(bilan=[25, 26], cpc=[27]), complet), pages)
    # Colorado (règles) : aucune page de CPC repérée, pages scannées ailleurs : OCR.
    assert _needs_ocr(_result(StatementPages(bilan=[7, 12], cpc=[]), Figures()), pages)
    # Aucun bilan lu, pages scannées : OCR.
    assert _needs_ocr(_result(StatementPages(), Figures(), f"{SCAN_PARTIEL} (pages 5)"), pages)
