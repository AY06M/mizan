"""Points de milliers (« 1.219.927.998,22 ») dans le lecteur par position.

Mêmes exigences de format que les espaces : premier groupe de 1 à 3 chiffres,
puis groupes de 3 exactement. Lignes réelles (mots et positions relevés) :
Marsa Maroc 2025 (texte, pdfplumber) et Promopharm 2025 (OCR docTR).
"""

from mizan.extract import _OCR_BILAN, _ocr_line
from mizan.positions import AMBIGU, REGLE_POINTS_MILLIERS, segment


def words(*cells):
    return [{"text": t, "x0": x0, "x1": x1, "top": 100.0, "bottom": 108.0, "confiance": 0.99}
            for t, x0, x1 in cells]


# Marsa Maroc 2025, CPC p. 137 : « XIII RESULTAT NET (XI - XII) », zone des montants.
MARSA = words(("1.393.703.488,45", 387.5, 427.0), ("0,00", 544.0, 553.9),
              ("1.393.703.488,45", 648.6, 688.1), ("939.699.721,39", 782.0, 817.4))

# Promopharm 2025, bilan passif p. 10, lu par docTR à 300 DPI.
PROMOPHARM = words(("TOTAL", 121.9, 145.1), ("GENI", 145.1, 162.1), ("ERAL", 159.8, 179.1),
                   ("I+I1+I1", 178.3, 200.8), ("1.219.927.998,22", 369.4, 427.5),
                   ("1.157.262.504,47", 446.0, 504.1))


def test_marsa_dotted_amounts():
    rules = set()
    amounts = segment(MARSA, rules)
    assert [a.value for a in amounts] == [1393703488.45, 0.0, 1393703488.45, 939699721.39]
    assert REGLE_POINTS_MILLIERS in rules


def test_promopharm_ocr_line():
    key, amounts, _, _ = _ocr_line(PROMOPHARM, _OCR_BILAN)
    assert key == "total"
    assert [a.value for a in amounts] == [1219927998.22, 1157262504.47]


def test_dotted_groups_must_be_well_formed():
    # Lectures OCR réelles de Promopharm (CPC p. 11), mal formées : refusées.
    for bad in ("1.065509.909.91", "11583.919.41", "1.157-262.504,47", "98.375.645."):
        assert segment(words((bad, 400.0, 440.0))) == AMBIGU
