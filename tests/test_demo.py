"""Page de démonstration (étape D1) : critères a), b) et c), vérifiables sans les PDF.

site/donnees.js est produit par scripts/construit_demo.py à partir de l'analyse de Mizan.
"""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
DONNEES = SITE / "donnees.js"
VERITE = ROOT / "eval" / "verite_terrain_chiffres.csv"
REFERENCE = ROOT / "eval" / "f3_reference.csv"
FACTEUR = {"dirhams": 1.0, "milliers de dirhams": 1000.0}
NOM_REFERENCE = {"dettes de financement / capitaux propres": "endettement"}
TOLERANCE = {"fraction": 1e-5, "jours": 1e-3, "dirhams": 0.01}

pytestmark = pytest.mark.skipif(not DONNEES.is_file(), reason="site/donnees.js absent")


def donnees() -> dict:
    texte = DONNEES.read_text(encoding="utf-8")
    m = re.search(r"window\.MIZAN_DEMO = (\{.*\});\s*$", texte, re.S)
    assert m, "donnees.js : affectation window.MIZAN_DEMO introuvable"
    return json.loads(m.group(1))


def verite() -> dict:
    with open(VERITE, encoding="utf-8") as fh:
        return {(r["societe"], int(r["annee"]), r["chiffre"], r["exercice"]): r for r in csv.DictReader(fh)}


def test_a_chaque_chiffre_cle_affiche_egale_la_verite_terrain():
    vt = verite()
    compares = 0
    for r in donnees()["rapports"]:
        for c in r["chiffres"]:
            for ex in ("N", "N-1"):
                x = c[ex]
                if x["statut"] != "retenu":
                    continue
                attendu = vt[(r["societe"], r["annee"], c["code"], ex)]
                if attendu["valeur"] == "cellule vide":
                    assert x["vide"] and x["valeur_dh"] is None, (r["societe"], c["code"], ex)
                else:
                    assert not x["vide"]
                    v = float(attendu["valeur"]) * FACTEUR[attendu["unite"]]
                    assert abs(x["valeur_dh"] - v) <= 0.005, (r["societe"], c["code"], ex, x["valeur_dh"], v)
                compares += 1
    assert compares == 82  # 28 + 28 + 26 : tous les chiffres affichés avec une valeur


def test_a_unite_affichee_comme_dans_le_rapport():
    """Diviseur = unité de la vérité terrain ; centimes seulement si le rapport en écrit."""
    vt = verite()
    for r in donnees()["rapports"]:
        lignes = [v for k, v in vt.items() if k[:2] == (r["societe"], r["annee"]) and v["valeur"] != "cellule vide"]
        assert {FACTEUR[v["unite"]] for v in lignes} == {r["affichage"]["diviseur"]}, r["societe"]
        centimes = any(abs(float(v["valeur"]) - round(float(v["valeur"]))) > 1e-9 for v in lignes)
        assert r["affichage"]["decimales"] == (2 if centimes else 0), r["societe"]


def test_a_evolutions_egales_a_la_reference():
    with open(REFERENCE, encoding="utf-8") as fh:
        ref = {(r["societe"], int(r["annee"]), r["nom"]): r for r in csv.DictReader(fh) if r["type"] == "variation"}
    n = 0
    for r in donnees()["rapports"]:
        for c in r["chiffres"]:
            e = c["evolution"]
            if e["statut"] != "calculé":
                assert e["valeur"] is None and e["montant_dh"] is None
                continue
            attendu = ref[(r["societe"], r["annee"], c["code"])]
            assert e["unite"] == attendu["unite"], (r["societe"], c["code"])
            assert abs(e["valeur"] - float(attendu["valeur"])) <= TOLERANCE[e["unite"]], (r["societe"], c["code"])
            assert abs(e["montant_dh"] - float(attendu["montant_dh"])) <= 0.01
            n += 1
    assert n == 41  # 14 + 14 + 13 : LafargeHolcim sans CA


def test_a_composants_egaux_aux_chiffres_affiches():
    for r in donnees()["rapports"]:
        chiffres = {c["libelle"]: c for c in r["chiffres"]}
        for i in r["indicateurs"]:
            for k in i["composants"]:
                if k["libelle"] == "Résultat net":
                    continue  # chiffre principal, confirmé par le contrôle bilan = CPC
                x = chiffres[k["libelle"]][i["exercice"]]
                assert (k["valeur_dh"], k["vide"]) == (x["valeur_dh"], x["vide"]), (r["societe"], i["nom"])


def test_a_indicateurs_affiches_egaux_a_la_reference():
    with open(REFERENCE, encoding="utf-8") as fh:
        ref = {(r["societe"], int(r["annee"]), r["nom"], r["exercice"]): r
               for r in csv.DictReader(fh) if r["type"] == "indicateur"}
    n = 0
    for r in donnees()["rapports"]:
        for i in r["indicateurs"]:
            if i["statut"] != "calculé":
                continue
            attendu = ref[(r["societe"], r["annee"], NOM_REFERENCE.get(i["nom"], i["nom"]), i["exercice"])]
            assert abs(i["valeur"] - float(attendu["valeur"])) <= TOLERANCE[i["unite"]], (r["societe"], i["nom"])
            n += 1
    assert n == 24  # 10 + 10 + 4 : chez LafargeHolcim, seuls DF / CP et trésorerie nette (sans CA)


def test_a_aucun_chiffre_ecrit_a_la_main_dans_la_page():
    page = (SITE / "index.html").read_text(encoding="utf-8")
    corps = page.split("</style>", 1)[1]
    # Ni montant (groupes de milliers, 4 chiffres ou plus), ni pourcentage écrit en dur.
    assert not re.search(r"\d{4,}|\d \d{3}|\d+,\d+ ?%", corps)
    assert '<script src="donnees.js"></script>' in page


def test_a_nombres_des_mesures_et_limites_repris_des_documents():
    d = donnees()
    for limite in d["mesures"] + d["limites"]:
        source = (ROOT / limite["source"]).read_text(encoding="utf-8")
        for nombre in re.findall(r"\d+(?:[,/]\d+)*(?: %)?", limite["texte"]):
            assert nombre in source, (nombre, limite["source"])


def test_b_non_verifiable_sans_valeur_avec_raison():
    vus = 0
    for r in donnees()["rapports"]:
        for c in r["chiffres"]:
            for ex in ("N", "N-1"):
                x = c[ex]
                if x["statut"] == "retenu":
                    continue
                assert x["valeur_dh"] is None and x["raison"], (r["societe"], c["code"], ex)
                assert not (c["extrait"] or {}).get(ex), "pas de montant entouré sans valeur retenue"
                vus += 1
        for i in r["indicateurs"]:
            if i["statut"] != "calculé":
                assert i["valeur"] is None and i["mention"]
    assert vus == 2  # chiffre d'affaires de LafargeHolcim, N et N-1
    page = (SITE / "index.html").read_text(encoding="utf-8")
    assert "non vérifiable" in page and "non calculable" in page


def test_chaque_chiffre_retenu_a_son_cercle_case_vide_comprise():
    vides = 0
    for r in donnees()["rapports"]:
        for c in r["chiffres"]:
            for ex in ("N", "N-1"):
                if c[ex]["statut"] != "retenu":
                    continue
                e = c["extrait"]
                assert e and (SITE / e["fichier"]).is_file(), (r["societe"], c["code"])
                b = e.get(ex)
                assert b, f"pas de cercle : {r['societe']} {c['code']} {ex}"
                assert 0 <= b["x"] and b["x"] + b["l"] <= 1 and 0 <= b["y"] and b["y"] + b["h"] <= 1
                assert b["vide"] == c[ex]["vide"]
                vides += c[ex]["vide"]
    assert vides >= 1  # Cimar, dettes de financement N-1


def test_c_page_autonome_legere_et_etroite():
    page = (SITE / "index.html").read_text(encoding="utf-8")
    # Aucune ressource externe : ni script, ni feuille de style, ni image, ni police, ni requête.
    assert not re.search(r"""(?:src|href)\s*=\s*["']?(?:https?:)?//""", page.replace('href="${D.depot}', ""))
    assert not re.search(r"@import|url\(|fetch\(|XMLHttpRequest|<link", page)
    assert 'name="viewport"' in page and "@media (max-width: 640px)" in page
    d = donnees()
    for r in d["rapports"]:
        for c in r["chiffres"]:
            if c["extrait"]:
                assert (SITE / c["extrait"]["fichier"]).is_file()
    taille = sum(p.stat().st_size for p in SITE.rglob("*") if p.is_file())
    assert taille < 2_000_000, taille


def test_textes_sans_jargon_du_projet():
    d = donnees()
    textes = " ".join(x["texte"] for x in d["mesures"] + d["limites"])
    page = (SITE / "index.html").read_text(encoding="utf-8")
    for mot in ("ancre", "scellé", "Qwen", "III", " CA ", " DF ", " CP ", "TRA", "TRP", "CLI"):
        assert mot not in textes, mot
    for i in (i for r in d["rapports"] for i in r["indicateurs"]):
        assert not re.search(r"\b(III|CA|DF|CP|TRA|TRP|CLI)\b", i["formule"]), i["formule"]
    assert "Qwen" not in page and "ancre" not in page and "scellé" not in page
