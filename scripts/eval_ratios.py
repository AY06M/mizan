"""Mesure de l'étape F3 : indicateurs et variations face à la référence (dev seulement).

Usage : python scripts/eval_ratios.py RESULTATS.json [--csv SORTIE.csv]

RESULTATS.json est la sortie de `mizan analyse data/raw --json …` (chiffres principaux
et contrôles). Les chiffres clés sont recalculés depuis data/raw (jamais data/test),
puis les indicateurs et variations, comparés à eval/f3_reference.csv sur les 8
rapports de la vérité terrain : écart maximal de 0,00001 pour les fractions, 0,001
jour pour les créances, 0,01 DH pour les montants, sur les valeurs non arrondies.
Couverture des autres rapports du dev : publiée sans seuil.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter, defaultdict
from dataclasses import asdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from mizan.chiffres_cles import extraire_pdf  # noqa: E402
from mizan.pipeline import identify  # noqa: E402
from mizan.ratios import CALCULE, CHIFFRES, INDICATEURS, calculer  # noqa: E402

REFERENCE = ROOT / "eval" / "f3_reference.csv"
TOLERANCE = {"fraction": 0.00001, "jours": 0.001, "dirhams": 0.01}
# Nom affiché depuis la décision F3 ; la référence commitée avant le code garde l'ancien.
NOM_REFERENCE = {"dettes de financement / capitaux propres": "endettement"}


def juge(i, ref: dict) -> str:
    if i.statut != CALCULE:
        return "non rendu"
    if i.unite != ref["unite"]:
        return "faux (unité)"
    if abs(i.valeur - float(ref["valeur"])) > TOLERANCE[i.unite] + 1e-12:
        return "faux"
    if i.type == "variation" and abs(i.montant_dh - float(ref["montant_dh"])) > 0.01 + 1e-9:
        return "faux (montant)"
    return "juste"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("resultats")
    ap.add_argument("--csv")
    args = ap.parse_args()
    with open(REFERENCE, encoding="utf-8") as fh:
        ref = {(r["societe"], int(r["annee"]), r["type"], r["nom"], r["exercice"]): r for r in csv.DictReader(fh)}
    rapports_ref = {(k[0], k[1]) for k in ref}
    resultats = json.loads(Path(args.resultats).read_text(encoding="utf-8"))
    lignes, classes, autres = [], defaultdict(Counter), defaultdict(Counter)
    for res in resultats:
        pdf = ROOT / "data" / "raw" / res["file"]
        if not pdf.is_file():
            continue
        societe, annee, _ = identify(pdf)
        chiffres = [asdict(c) for c in extraire_pdf(pdf, res["figures"], res["checks"])]
        for i in calculer(chiffres, res["checks"], res["figures"]):
            cle = (societe, annee, i.type, NOM_REFERENCE.get(i.nom, i.nom), i.exercice)
            g = ref.get(cle)
            k = juge(i, g) if g else ""
            if (societe, annee) in rapports_ref:
                classes[i.type][k] += 1
            else:
                autres[(i.type, i.nom if i.type == "indicateur" else "variation")][i.statut] += 1
            lignes.append(dict(fichier=res["file"], societe=societe, annee=annee, type=i.type, nom=i.nom,
                               exercice=i.exercice, statut=i.statut,
                               valeur="" if i.valeur is None else repr(i.valeur), unite=i.unite,
                               montant_dh="" if i.montant_dh is None else f"{i.montant_dh:.2f}",
                               force=i.force, formule=i.formule, composants=i.composants, mention=i.mention,
                               reference="" if not g else g["valeur"], unite_reference="" if not g else g["unite"],
                               classe=k))
    print("== 8 rapports de la vérité terrain, face à la référence ==")
    for t, total in (("indicateur", 80), ("variation", 112)):
        c = classes[t]
        print(f"  {t}s : rendus {c['juste'] + sum(v for k, v in c.items() if k.startswith('faux'))}/{total}"
              f" ; justes {c['juste']} ; faux {sum(v for k, v in c.items() if k.startswith('faux'))}"
              f" ; non rendus {c['non rendu']}")
    print("\nNon rendus et faux :")
    for r in lignes:
        if r["classe"] and r["classe"] != "juste":
            print(f"  {r['societe']} {r['annee']} {r['nom']} {r['exercice']} : {r['classe']} ; {r['mention']}"
                  + (f" ; lu {r['valeur']} {r['unite']}, référence {r['reference']}" if r["valeur"] else ""))
    print("\nForce des rendus (8 rapports) :",
          dict(Counter(r["force"] for r in lignes if r["classe"] == "juste")))
    print("\n== Autres rapports du dev : couverture, sans seuil ==")
    n_autres = len({r["fichier"] for r in lignes if not r["classe"]})
    print(f"  {n_autres} rapports")
    for nom in INDICATEURS:
        c = autres[("indicateur", nom)]
        print(f"  {nom:32s} calculés {c[CALCULE]:2d}/{sum(c.values())}")
    c = autres[("variation", "variation")]
    print(f"  {'variations (14 chiffres)':32s} calculées {c[CALCULE]:3d}/{sum(c.values())}")
    raisons = Counter(r["mention"].split(" : ", 1)[1].split(" (")[0][:60] for r in lignes
                      if not r["classe"] and r["statut"] != CALCULE)
    print("\n  Raisons des non-calculs (autres rapports) :")
    for k, v in raisons.most_common(12):
        print(f"   {v:3d} {k}")
    if args.csv:
        with open(args.csv, "w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(lignes[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(lignes)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
