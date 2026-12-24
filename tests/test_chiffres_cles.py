"""Tests de l'extraction des chiffres clés (étape F2), sur des lignes relevées dans les vrais rapports."""

from mizan.chiffres_cles import (L, REGLE_CARACTERES_ESPACES, REGLE_LIBELLE_DESSUS, Calcul, MODELE,
                                 _lignes, ancre, compact, montants, recolle, segments)


def _row(spec, top=100.0, bottom=None):
    """spec : « texte@x0-x1 … », positions pdfplumber relevées sur la page."""
    words = []
    for item in spec.split():
        text, pos = item.rsplit("@", 1)
        x0, x1 = pos.split("-")
        words.append({"text": text, "x0": float(x0), "x1": float(x1), "top": top,
                      "bottom": top + 8 if bottom is None else bottom})
    return words


def _zone(row):
    last = max(i for i, w in enumerate(row) if any(c.isalpha() for c in w["text"]))
    return row[last + 1:]


# LafargeHolcim 2025 p. 62 : tiret de cellule vide devant un montant négatif.
LAFARGE_X = _row("X@646.2-651.5 RÉSULTAT@666.0-707.2 NON@709.5-727.3 COURANT@729.6-769.9 (VIII-IX)@772.2-800.0 "
                 "-@1001.2-1003.9 -165@1013.5-1029.6 486@1031.9-1045.4 925,13@1047.7-1072.3 "
                 "-164@1082.0-1098.1 577@1100.4-1113.8 842,13@1116.1-1140.8")
# Addoha 2025 p. 27 : points de milliers et point décimal ; signe détaché.
ADDOHA_III = _row("III@40.2-46.5 RÉSULTAT@52.2-91.5 D'EXPLOITATIONS@93.2-162.3 (I-II)@164.2-179.9 "
                  "-123.773.822.22@265.7-328.4 -4.813.536.51@352.9-404.9 -128.587.358.73@419.0-481.5 "
                  "85.707.502.46@502.5-558.0")
ADDOHA_XI = _row("X@40.9-45.9 RESULTAT@52.2-91.5 AVANT@93.0-120.0 IMPOTS@121.7-151.7 (VII+/-X)@153.6-185.1 "
                 "-@266.7-270.5 84@272.4-282.8 123@284.7-298.4 850.92@300.3-328.4 -@351.5-355.3 4@357.2-362.3 "
                 "768@364.2-379.2 251.12@381.1-404.9 -@419.2-423.0 88@424.9-435.7 892@437.6-453.4 "
                 "102.04@455.3-481.4 59@502.0-512.3 939@514.2-530.0 139.92@531.9-558.0")
# Stokvis 2025 p. 13 : couche texte à caractères espacés.
STOKVIS_VIII = _row("T@90.3-94.1 o@94.8-100.5 ta@100.8-108.9 l@109.0-111.1 V@113.5-119.8 III@119.5-127.9 "
                    "1@265.8-270.8 9@271.0-276.1 9@276.2-281.3 .2@281.5-288.8 2@289.0-294.0 3@294.2-299.2 "
                    ".1@299.4-306.7 9@306.9-312.0 8@312.1-317.2 ,7@317.4-324.7 6@324.9-329.9 2@361.8-366.8 "
                    "1@367.0-372.1 .4@372.3-379.5 4@379.7-384.8 2@385.0-390.0 ,4@390.2-397.5 5@397.7-402.7 "
                    "1@411.3-416.3 9@416.5-421.6 9@421.8-426.8 .2@427.0-434.3 4@434.5-439.5 4@439.7-444.7 "
                    ".6@444.9-452.2 4@452.4-457.5 1@457.7-462.7 ,2@462.9-470.2 1@470.4-475.4 1@488.5-493.6 "
                    "3@493.7-498.8 .0@499.0-506.3 5@506.5-511.5 7@511.7-516.7 .5@516.9-524.2 2@524.4-529.5 "
                    "6@529.7-534.7 ,2@534.9-542.2 0@542.4-547.4")


def test_tiret_de_cellule_vide_devant_un_negatif():
    regles = set()
    ms = montants(_zone(LAFARGE_X), regles)
    assert [m.value for m in ms] == [-165486925.13, -164577842.13]


def test_point_decimal_et_signe_detache():
    assert [m.value for m in montants(_zone(ADDOHA_III), set())] == [
        -123773822.22, -4813536.51, -128587358.73, 85707502.46]
    assert [m.value for m in montants(_zone(ADDOHA_XI), set())] == [
        -84123850.92, -4768251.12, -88892102.04, 59939139.92]


def test_caracteres_espaces_recolles():
    regles = set()
    ms = montants(recolle(_zone(STOKVIS_VIII), regles), regles)
    assert [m.value for m in ms] == [199223198.76, 21442.45, 199244641.21, 13057526.20]
    assert REGLE_CARACTERES_ESPACES in regles
    assert L["TOTAL"].search(compact("T o ta l V III"))


def test_libelle_compact_sans_numero_romain():
    # Addoha imprime « X » sur le résultat avant impôts : le libellé seul décide.
    assert L["XI"].search(compact("X RESULTAT AVANT IMPOTS (VII+/-X)"))
    assert not L["X"].search(compact("X RESULTAT AVANT IMPOTS (VII+/-X)"))
    assert L["III"].search(compact("III RÉSULTAT D'EXPLOITATIONS (I-II)"))
    assert L["XIII"].search(compact("XII RESULTAT NET (XI-XII)"))  # Cimar, Stokvis
    assert L["X"].search(compact("R E S U L T A T N O N C O U R A N T ( V III- IX )"))
    assert not L["VII"].search(compact("RESULTAT NON COURANT"))


def test_faux_amis():
    assert not L["DF"].search(compact("Augmentation des dettes de financement"))
    assert not L["CP"].search(compact("Capitaux propres assimilés (B)"))
    assert L["CP"].search(compact("Total des capitaux propres (A)"))
    assert L["CP"].search(compact("Capitaux propres (A)"))  # Jet, Maroc Telecom
    assert not L["FRN"].search(compact("Fournisseurs débiteurs, avances et acomptes"))
    assert not L["CLI"].search(compact("Clients créditeurs, avances et acomptes"))
    assert L["XII"].search(compact("XII IMPÔTS SUR LES SOCIÉTÉS"))  # LafargeHolcim
    assert L["TOTAL"].search(compact("TOTAL I (A+B+C+D+E+F)"))  # Label'Vie
    assert not L["TOTAL"].search(compact("TOTAL DES CAPITAUX PROPRES"))


def test_libelle_sur_la_ligne_precedente():
    # LafargeHolcim 2025 p. 61 : écarts de conversion-actif (I), montants sur la ligne suivante.
    rows = [
        _row("ÉCARTS@646.5-676.9 DE@678.7-689.3 CONVERSION-ACTIF@690.6-763.4 (I)@764.6-771.2 "
             "(Éléments@773.5-807.9", top=653.1, bottom=661.1),
        _row("1@872.8-877.3 850@879.6-893.0 844,27@895.3-920.0 1@1020.2-1024.7 850@1027.0-1040.4 "
             "844,27@1042.7-1067.4 920@1100.7-1114.1 796,00@1116.4-1141.1", top=658.3, bottom=666.3),
    ]
    lignes = _lignes(rows, 61, 595, 1200)
    assert len(lignes) == 1
    assert L["ECA"].search(lignes[0].cle)
    assert [m.value for m in lignes[0].montants] == [1850844.27, 1850844.27, 920796.00]
    assert REGLE_LIBELLE_DESSUS in lignes[0].regles


def test_segments_double_page():
    row = _row("TOTAL@40-60 GENERAL@62-100 10,00@300-330 4,00@350-370 6,00@400-420 5,00@450-470 "
               "TOTAL@640-660 GENERAL@662-700 6,00@900-920 5,00@950-970")
    segs = segments(row)
    assert len(segs) == 2
    assert [w["text"] for w in segs[1][0]] == ["TOTAL", "GENERAL"]


def test_ancre_du_passif_ecarte_la_ligne_de_l_actif():
    # Même page (double page) : l'actif porte aussi N et N-1 à droite de brut et amortissements.
    rows = [_row("TOTAL@40-60 GENERAL@62-100 10,00@300-330 4,00@350-370 6,00@400-420 5,00@450-470 "
                 "TOTAL@640-660 GENERAL@662-700 6,00@900-920 5,00@950-970")]
    index, cols = ancre(rows, L["TG"], 6.0, 5.0, actif=False)
    assert cols.spans["N"] == (900, 920) and cols.spans["N-1"] == (950, 970)
    assert cols.left == 470  # après les montants de l'actif : la zone du passif commence là
    index, cols = ancre(rows, L["TG"], 6.0, 5.0, actif=True)
    assert cols.spans["brut"] == (300, 330) and cols.right < 640


def test_tolerance_une_unite_par_terme():
    assert Calcul("III = I − II", MODELE, ["III"], 2.0, 2.0).tient
    assert not Calcul("III = I − II", MODELE, ["III"], 2.01, 2.0).tient
    assert Calcul("x", MODELE, ["x"], -0.01, 0.03).tient


def test_ancre_du_cpc_ecarte_l_esg_voisin():
    # SBM 2025 p. 68, Jet Contractors 2024 p. 39 : l'ESG, à droite, répète le résultat net
    # plus haut sur la page que le CPC. Le tableau retenu est celui qui a le plus de lignes.
    rows = [_row("PRODUITS@60-120 1,00@500-520 2,00@560-580 MARGE@700-760 1,00@900-920 2,00@960-980", top=100),
            _row("RESULTAT@700-760 NET@762-780 7,00@900-920 8,00@960-980", top=110)]
    rows += [_row(f"Ligne@60-90 {k},00@500-520 {k},00@560-580", top=120 + 10 * k) for k in range(1, 6)]
    rows.append(_row("XIII@40-55 RESULTAT@60-100 NET@102-120 7,00@500-520 8,00@560-580", top=200))
    index, cols = ancre(rows, L["XIII"], 7.0, 8.0)
    assert index == len(rows) - 1 and cols.spans["N"] == (500, 520)
