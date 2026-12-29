"""Tests de l'étape F3 : indicateurs et variations, règles de calcul."""

from mizan.ratios import CALCULE, NON_CALCULABLE, calculer

OK = [{"name": n, "status": "ok"} for n in ("actif = passif", "résultat net bilan = CPC",
                                             "actif N-1 = passif N-1", "résultat net N-1 : bilan = CPC")]


def _c(code, n, n1, force="forte", page=10, facteur=1.0, statut="retenu"):
    def col(v):
        if v == "absent":
            return {"statut": "absent", "raison": "ligne introuvable", "valeur": None, "vide": False, "force": ""}
        return {"statut": statut, "valeur": None if v is None else v, "vide": v is None, "force": force,
                "raison": "" if statut == "retenu" else "aucun calcul ne tient"}
    return {"code": code, "page": page, "facteur": facteur, "n": col(n), "n1": col(n1)}


def _base(**changes):
    d = {"CA": _c("CA", 1000.0, 800.0, "faible"), "III": _c("III", 200.0, 100.0),
         "XI": _c("XI", 150.0, 90.0), "XII": _c("XII", 50.0, 30.0, "moyenne"),
         "CP": _c("CP", 500.0, 400.0), "DF": _c("DF", 250.0, None), "CLI": _c("CLI", 100.0, 80.0, "moyenne"),
         "TRA": _c("TRA", 30.0, 20.0), "TRP": _c("TRP", 50.0, 10.0)}
    d.update(changes)
    return list(d.values())


FIG = {"resultat_net_cpc": {"n": 100.0, "n1": 60.0, "page": 11, "facteur": 1.0}}


def _get(res, nom, ex):
    return next(i for i in res if i.nom == nom and i.exercice == ex)


def test_formules_et_force_la_plus_faible():
    res = calculer(_base(), OK, FIG)
    m = _get(res, "marge d'exploitation", "N")
    assert m.statut == CALCULE and m.valeur == 0.2 and m.force == "faible"  # CA faible
    assert "III N 200,00 (p. 10, forte)" in m.composants
    mn = _get(res, "marge nette", "N")
    assert mn.valeur == 0.1 and mn.force == "faible" and "résultat net N 100,00 (p. 11" in mn.composants
    assert _get(res, "dettes de financement / capitaux propres", "N").valeur == 0.5
    assert _get(res, "trésorerie nette", "N").valeur == -20.0
    assert _get(res, "créances clients en jours de CA", "N").valeur == 36.0


def test_cellule_vide_compte_pour_zero_avec_mention():
    e = _get(calculer(_base(), OK), "dettes de financement / capitaux propres", "N-1")
    assert e.statut == CALCULE and e.valeur == 0.0 and "DF N-1 cellule vide, compte pour zéro" in e.mention


def test_denominateur_vide_nul_ou_negatif():
    for v in (None, 0.0, -5.0):
        e = _get(calculer(_base(CP=_c("CP", v, 400.0)), OK), "dettes de financement / capitaux propres", "N")
        assert e.statut == NON_CALCULABLE and e.valeur is None and "dénominateur" in e.mention


def test_composant_absent_ou_non_confirme():
    r = _get(calculer(_base(CA=_c("CA", "absent", 800.0)), OK), "marge d'exploitation", "N")
    assert r.statut == NON_CALCULABLE and "CA N absent (ligne introuvable)" in r.mention
    r = _get(calculer(_base(III=_c("III", 200.0, 100.0, statut="lu, non confirmé")), OK),
             "marge d'exploitation", "N")
    assert r.statut == NON_CALCULABLE and "lu, non confirmé" in r.mention


def test_deux_etats_seulement_si_le_controle_qui_les_relie_est_ok():
    checks = [c if c["name"] != "actif = passif" else {"name": c["name"], "status": "non_verifiable"} for c in OK]
    res = calculer(_base(), checks)
    assert _get(res, "trésorerie nette", "N").statut == NON_CALCULABLE  # actif et passif
    assert _get(res, "créances clients en jours de CA", "N").statut == NON_CALCULABLE  # actif et CPC
    assert _get(res, "trésorerie nette", "N-1").statut == CALCULE  # contrôle N-1 OK
    assert _get(res, "dettes de financement / capitaux propres", "N").statut == CALCULE  # un seul état


def test_variation_relative_ou_en_montant():
    res = calculer(_base(XII=_c("XII", -50.0, 30.0), TRP=_c("TRP", 50.0, None)), OK)
    ca = _get(res, "CA", "N-1 → N")
    assert ca.unite == "fraction" and ca.valeur == 0.25 and ca.montant_dh == 200.0
    xii = _get(res, "XII", "N-1 → N")
    assert xii.unite == "dirhams" and xii.valeur == -80.0
    trp = _get(res, "TRP", "N-1 → N")
    assert trp.unite == "dirhams" and trp.valeur == 50.0 and "TRP N-1 cellule vide" in trp.mention


def test_milliers_convertis_en_dirhams():
    # Maroc Telecom publie en milliers : trésorerie nette et variations en dirhams.
    res = calculer(_base(TRA=_c("TRA", 30.0, 20.0, facteur=1000.0), TRP=_c("TRP", 50.0, 10.0, facteur=1000.0)), OK)
    assert _get(res, "trésorerie nette", "N").valeur == -20000.0
    assert _get(res, "TRA", "N-1 → N").montant_dh == 10000.0


def test_aucun_jugement():
    for i in calculer(_base(), OK):
        texte = f"{i.mention} {i.formule}".lower()
        assert not any(m in texte for m in ("bon", "anormal", "mauvais", "alerte", "seuil"))


def test_marge_nette_avec_le_resultat_net_confirme_du_cpc():
    # Le résultat net est le chiffre principal du CPC, pas XI − XII (réservé à la référence).
    res = calculer(_base(XI=_c("XI", "absent", 90.0)), OK, FIG)
    assert _get(res, "marge nette", "N").valeur == 0.1
    assert _get(res, "marge nette", "N-1").valeur == 0.075
    sans = [c if c["name"] != "résultat net N-1 : bilan = CPC" else {"name": c["name"], "status": "echec"} for c in OK]
    r = _get(calculer(_base(), sans, FIG), "marge nette", "N-1")
    assert r.statut == NON_CALCULABLE and "non confirmé" in r.mention
    assert _get(calculer(_base(), OK), "marge nette", "N").statut == NON_CALCULABLE  # sans chiffres principaux
    # Chiffres principaux en dirhams, CA en milliers sur la page : même unité au calcul.
    fig = {"resultat_net_cpc": {"n": 100000.0, "n1": 60000.0, "page": 11, "facteur": 1000.0}}
    m = _get(calculer(_base(CA=_c("CA", 1000.0, 800.0, facteur=1000.0)), OK, fig), "marge nette", "N")
    assert m.valeur == 0.1 and "résultat net N 100,00" in m.composants
