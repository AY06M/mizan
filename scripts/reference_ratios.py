"""Référence de l'étape F3 : indicateurs et variations attendus, depuis la vérité terrain.

Usage : python scripts/reference_ratios.py [--csv eval/f3_reference.csv]

Calcule, sans importer mizan, pour les 8 rapports de eval/verite_terrain_chiffres.csv :
- cinq indicateurs, pour N et N-1 :
  marge d'exploitation = III / CA ; marge nette = (XI − XII) / CA ;
  endettement = DF / CP ; trésorerie nette = TRA − TRP, en dirhams ;
  créances clients en jours de CA = CLI / CA × 360 ;
- la variation de N-1 à N de chacun des 14 chiffres clés.

Règles (celles de F3) :
- dénominateur vide, nul ou négatif : non calculable ;
- cellule vide ailleurs : compte pour zéro, avec la mention ;
- variation relative seulement si N et N-1 sont strictement positifs, sinon en
  montant (dirhams) ;
- aucun seuil, aucun jugement.

Unités des valeurs écrites : marges, endettement et variations relatives en
fraction (0,1234 = 12,34 %) ; jours en jours ; trésorerie nette et variations en
montant en dirhams (Maroc Telecom publie en milliers). Chaque variation porte aussi
son montant en dirhams (colonne montant_dh). Le critère F3 compare les valeurs non
arrondies avec un écart maximal de 0,00001 pour les fractions (0,001 point), 0,001
jour pour les créances et 0,01 DH pour les montants ; les fractions sont écrites avec
8 décimales.
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERITE = ROOT / "eval" / "verite_terrain_chiffres.csv"
VIDE = "cellule vide"
FACTEUR = {"dirhams": 1.0, "milliers de dirhams": 1000.0}
CHIFFRES = ("CA", "III", "VI", "VII", "X", "XI", "XII", "CP", "DF", "STK", "CLI", "FRN", "TRA", "TRP")
INDICATEURS = ("marge d'exploitation", "marge nette", "endettement", "trésorerie nette",
               "créances clients en jours de CA")


class NonCalculable(Exception):
    pass


def lire() -> dict:
    """{(société, année): {(chiffre, exercice): (valeur ou None si vide, facteur, page)}}"""
    out: dict = {}
    with open(VERITE, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            v = None if r["valeur"] == VIDE else float(r["valeur"])
            out.setdefault((r["societe"], int(r["annee"])), {})[(r["chiffre"], r["exercice"])] = (
                v, FACTEUR[r["unite"]], r["page"])
    return out


def indicateurs(d: dict, ex: str) -> list[tuple[str, float | None, str, str, str]]:
    """(indicateur, valeur, unité, calcul, mention) pour un exercice."""
    mentions: list[str] = []

    def num(code):  # numérateur ou terme : une cellule vide compte pour zéro
        v, f, _ = d[(code, ex)]
        if v is None:
            mentions.append(f"{code} cellule vide, compte pour zéro")
            return 0.0, f
        return v, f

    def den(code):
        v, f, _ = d[(code, ex)]
        if v is None:
            raise NonCalculable(f"{code} cellule vide (dénominateur)")
        if v <= 0:
            raise NonCalculable(f"{code} nul ou négatif (dénominateur) : {v:.2f}")
        return v, f

    def calc(nom, unite, f):
        mentions.clear()
        try:
            valeur, texte = f()
            return nom, valeur, unite, texte, " ; ".join(mentions)
        except NonCalculable as e:
            return nom, None, unite, "", f"non calculable : {e}"

    def marge_exploitation():
        a, _ = num("III"); b, _ = den("CA")
        return a / b, f"III {a:.2f} / CA {b:.2f}"

    def marge_nette():
        xi, _ = num("XI"); xii, _ = num("XII"); b, _ = den("CA")
        return (xi - xii) / b, f"(XI {xi:.2f} − XII {xii:.2f}) / CA {b:.2f}"

    def endettement():
        a, _ = num("DF"); b, _ = den("CP")
        return a / b, f"DF {a:.2f} / CP {b:.2f}"

    def tresorerie():
        a, f = num("TRA"); b, _ = num("TRP")
        return (a - b) * f, f"(TRA {a:.2f} − TRP {b:.2f}) × {f:g}"

    def creances():
        a, _ = num("CLI"); b, _ = den("CA")
        return a / b * 360, f"CLI {a:.2f} / CA {b:.2f} × 360"

    return [calc("marge d'exploitation", "fraction", marge_exploitation),
            calc("marge nette", "fraction", marge_nette),
            calc("endettement", "fraction", endettement),
            calc("trésorerie nette", "dirhams", tresorerie),
            calc("créances clients en jours de CA", "jours", creances)]


def variation(d: dict, code: str) -> tuple[float, str, str, str, float]:
    """(valeur, unité, calcul, mention, montant en dirhams) de la variation de N-1 à N."""
    (n, f, _), (n1, _, _) = d[(code, "N")], d[(code, "N-1")]
    mention = " ; ".join(f"{code} {ex} cellule vide, compte pour zéro"
                         for ex, v in (("N", n), ("N-1", n1)) if v is None)
    a, b = n or 0.0, n1 or 0.0
    montant = (a - b) * f
    if n is not None and n1 is not None and a > 0 and b > 0:
        return (a - b) / b, "fraction", f"({a:.2f} − {b:.2f}) / {b:.2f}", mention, montant
    return montant, "dirhams", f"({a:.2f} − {b:.2f}) × {f:g}", mention, montant


ECRITURE = {"fraction": "{:.8f}", "jours": "{:.6f}", "dirhams": "{:.2f}"}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv")
    args = ap.parse_args()
    lignes = []
    for (societe, annee), d in sorted(lire().items()):
        for ex in ("N", "N-1"):
            for nom, v, unite, calcul, mention in indicateurs(d, ex):
                lignes.append(dict(societe=societe, annee=annee, type="indicateur", nom=nom, exercice=ex,
                                   valeur="" if v is None else ECRITURE[unite].format(v), unite=unite,
                                   montant_dh="", calcul=calcul, mention=mention, brut=v))
        for code in CHIFFRES:
            v, unite, calcul, mention, montant = variation(d, code)
            lignes.append(dict(societe=societe, annee=annee, type="variation", nom=code, exercice="N-1 → N",
                               valeur=ECRITURE[unite].format(v), unite=unite, montant_dh=f"{montant:.2f}",
                               calcul=calcul, mention=mention, brut=v, brut_dh=montant))
    rendus_i = sum(1 for r in lignes if r["type"] == "indicateur" and r["valeur"])
    rendus_v = sum(1 for r in lignes if r["type"] == "variation" and r["valeur"])
    for r in lignes:
        v = r["valeur"]
        if v and r["unite"] == "fraction":
            aff = f"{float(v) * 100:+.2f} %" if r["type"] == "variation" else f"{float(v) * 100:.2f} %"
        elif v and r["unite"] == "jours":
            aff = f"{float(v):.1f} j"
        elif v:
            aff = f"{float(v):,.2f} DH".replace(",", " ")
        else:
            aff = "—"
        print(f"{r['societe']:20s} {r['annee']} {r['nom']:32s} {r['exercice']:7s} {aff:>24s}  {r['mention']}")
    print(f"\nIndicateurs calculables : {rendus_i}/{sum(1 for r in lignes if r['type'] == 'indicateur')} ; "
          f"variations : {rendus_v}/{sum(1 for r in lignes if r['type'] == 'variation')}")
    # Totaux de contrôle, sur les valeurs non arrondies : sans sens comptable, pour comparer.
    print("\nTotaux de contrôle (8 rapports, valeurs non arrondies) :")
    for nom in INDICATEURS:
        t = {ex: sum(r["brut"] or 0.0 for r in lignes if r["nom"] == nom and r["exercice"] == ex)
             for ex in ("N", "N-1")}
        print(f"  {nom:32s} N {t['N']:.6f}   N-1 {t['N-1']:.6f}")
    var = [r for r in lignes if r["type"] == "variation"]
    rel = [r for r in var if r["unite"] == "fraction"]
    print(f"  variations : {len(var)} en montant, total {sum(r['brut_dh'] for r in var):.2f} DH ; "
          f"{len(rel)} aussi en fraction, total {sum(r['brut'] for r in rel):.6f}")
    if args.csv:
        champs = ["societe", "annee", "type", "nom", "exercice", "valeur", "unite", "montant_dh", "calcul", "mention"]
        with open(args.csv, "w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=champs, extrasaction="ignore", lineterminator="\n")
            w.writeheader()
            w.writerows(lignes)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
