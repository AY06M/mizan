"""Mesure de l'étape F2 : les 14 chiffres clés face à la vérité terrain (dev seulement).

Usage : python scripts/eval_chiffres_cles.py RESULTATS.json [--csv SORTIE.csv]

RESULTATS.json est la sortie de `mizan analyse data/raw --json …` : il donne, pour
chaque rapport, les chiffres principaux et leurs contrôles, qui ancrent les colonnes.
Les chiffres clés sont recalculés ici depuis data/raw (jamais data/test).

Comptes, sur les 224 valeurs de eval/verite_terrain_chiffres.csv :
- retenue exacte, retenue fausse ;
- lue, non confirmée : juste ou fausse ;
- absente.
Une cellule vide est juste si elle est rendue vide. Comparaison dans l'unité de la page,
au centime.
Sur les autres rapports avec texte du dev : part des chiffres confirmés, par chiffre, et
ordres de grandeur douteux.
Continuité : quand deux rapports consécutifs d'une société sont présents, N-1 du plus
récent face à N du précédent, en dirhams. Affichage seulement : l'écart ne sert jamais à
retenir une valeur (une société peut reclasser ses comptes).
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from mizan.chiffres_cles import CIBLES, DECALEES, NON_CONFIRME, RETENU, extraire_pdf  # noqa: E402
from mizan.pipeline import identify  # noqa: E402

VERITE = ROOT / "eval" / "verite_terrain_chiffres.csv"
VIDE = "cellule vide"
CPC = ("CA", "III", "VI", "VII", "X", "XI", "XII")


def classe(c, verite: str) -> str:
    """Classe d'une colonne extraite face à la vérité terrain."""
    if c.statut not in (RETENU, NON_CONFIRME):
        return "absente"
    if verite == VIDE:
        juste = c.vide
    else:
        juste = not c.vide and c.valeur is not None and abs(c.valeur - float(verite)) < 0.005
    if c.statut == RETENU:
        return "retenue exacte" if juste else "retenue fausse"
    return "non confirmée juste" if juste else "non confirmée fausse"


def douteux(code: str, v: float | None, total: float | None) -> str:
    """Ordre de grandeur douteux, en dirhams, face au total du bilan."""
    if v is None:
        return ""
    if total and abs(v) > 1.0 * abs(total) and code not in ("CA",):
        return "supérieur au total du bilan"
    if total and code == "CA" and abs(v) > 20 * abs(total):
        return "plus de 20 fois le total du bilan"
    if code in ("CA", "STK", "CLI", "FRN", "TRA", "TRP", "DF") and v < 0:
        return "négatif"
    return ""


def _montre(statut: str, v: float | None, vide: bool) -> str:
    if statut not in (RETENU, NON_CONFIRME):
        return statut
    lu = "vide" if vide else f"{v:,.2f}".replace(",", " ").replace(".", ",")
    return f"{lu} ({'retenu' if statut == RETENU else 'non confirmé'})"


def continuite(lus: dict) -> list[tuple]:
    """(société, année, chiffre, N-1 du rapport de l'année, N du rapport précédent, écart, verdict).

    lus[(société, année, chiffre, exercice)] = (statut, valeur en dirhams, vide).
    """
    out = []
    rapports = {(s, a) for s, a, _, _ in lus}
    for s, a in sorted(rapports):
        if (s, a - 1) not in rapports:
            continue
        for code in CIBLES:
            st1, v1, vide1 = lus.get((s, a, code, "N-1"), ("absent", None, False))
            st0, v0, vide0 = lus.get((s, a - 1, code, "N"), ("absent", None, False))
            lu1, lu0 = st1 in (RETENU, NON_CONFIRME), st0 in (RETENU, NON_CONFIRME)
            if not (lu1 and lu0):
                verdict, ecart = "non comparable", None
            else:
                x1 = 0.0 if vide1 else v1
                x0 = 0.0 if vide0 else v0
                ecart = round(x1 - x0, 2)
                verdict = "égal" if abs(ecart) < 0.005 and vide1 == vide0 else "écart"
            out.append((s, a, code, _montre(st1, v1, vide1), _montre(st0, v0, vide0), ecart, verdict))
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("resultats")
    ap.add_argument("--csv")
    args = ap.parse_args()
    resultats = json.loads(Path(args.resultats).read_text(encoding="utf-8"))
    with open(VERITE, encoding="utf-8") as fh:
        verite = list(csv.DictReader(fh))
    gt = {(r["societe"], int(r["annee"]), r["chiffre"], r["exercice"]): r for r in verite}
    rapports_gt = {(r["societe"], int(r["annee"])) for r in verite}

    lignes_csv = []
    par_chiffre, par_rapport = defaultdict(Counter), defaultdict(Counter)
    echecs = []
    autres = defaultdict(Counter)
    douteuses = []
    lus = {}
    for res in resultats:
        pdf = ROOT / "data" / "raw" / res["file"]
        if not pdf.is_file():
            continue
        societe, annee, _ = identify(pdf)
        chiffres = extraire_pdf(pdf, res["figures"], res["checks"])
        ta = (res["figures"].get("total_actif") or {}).get("n")
        cle = (societe, annee)
        for c in chiffres:
            for col, cc in (("N", c.n), ("N-1", c.n1)):
                g = gt.get((societe, annee, c.code, col))
                k = classe(cc, g["valeur"]) if g else ""
                v_dh = None if cc.valeur is None else cc.valeur * c.facteur
                lus[(societe, annee, c.code, col)] = (cc.statut, v_dh, cc.vide)
                lignes_csv.append(dict(
                    societe=societe, annee=annee, chiffre=c.code, exercice=col, page=c.page or "",
                    valeur="" if cc.valeur is None else f"{cc.valeur:.2f}",
                    vide="oui" if cc.vide and cc.statut != "absent" else "",
                    statut=cc.statut, force=cc.force, calcul=cc.calcul, raison=cc.raison,
                    echecs=cc.echecs, regles=c.regles, ligne=c.ligne, zone=c.zone, fichier=res["file"],
                    boite="" if c.boite is None else " ".join(f"{v:.1f}" for v in c.boite),
                    x_montant="" if cc.x is None else " ".join(f"{v:.1f}" for v in cc.x),
                    verite="" if not g else g["valeur"], classe=k))
                if cle in rapports_gt:
                    par_chiffre[c.code][k] += 1
                    par_rapport[f"{societe} {annee}"][k] += 1
                    if k != "retenue exacte":
                        echecs.append((societe, annee, c.code, col, k, cc, g["valeur"] if g else "", c))
                else:
                    autres[c.code][cc.statut] += 1
                    d = douteux(c.code, v_dh, ta) if cc.statut in (RETENU, NON_CONFIRME) else ""
                    if d:
                        douteuses.append((societe, annee, c.code, col, cc.statut, v_dh, d))

    classes = ["retenue exacte", "retenue fausse", "non confirmée juste", "non confirmée fausse", "absente"]
    tot = sum((par_chiffre[c] for c in CIBLES), Counter())
    print("== Vérité terrain : 224 valeurs ==")
    print("   " + " | ".join(f"{k} {tot[k]}" for k in classes))
    print("\nPar chiffre :")
    for c in CIBLES:
        print(f"  {c:4s} " + "  ".join(f"{par_chiffre[c][k]:2d}" for k in classes))
    print("\nPar rapport :")
    for r, cnt in sorted(par_rapport.items()):
        print(f"  {r:28s} " + "  ".join(f"{cnt[k]:2d}" for k in classes))
    print("\nÉchecs :")
    for societe, annee, code, col, k, cc, v, c in echecs:
        val = "vide" if cc.vide and cc.statut != "absent" else ("" if cc.valeur is None else f"{cc.valeur:.2f}")
        print(f"  {societe} {annee} {code} {col} : {k} ; lu {val} ; vérité {v} ; "
              f"{cc.raison or cc.calcul} ; règles {c.regles}")
    print("\n== Autres rapports avec texte du dev : part confirmée par chiffre ==")
    for c in CIBLES:
        cnt = autres[c]
        n = sum(cnt.values())
        print(f"  {c:4s} retenus {cnt[RETENU]:2d}/{n}  lus non confirmés {cnt[NON_CONFIRME]:2d}  "
              f"absents {cnt['absent']:2d}")
    hors = [r for r in lignes_csv if r["statut"] == RETENU and r["chiffre"] in CPC and not r["zone"]]
    print(f"\nContrôle : valeurs du CPC retenues hors de la zone du résultat net : {len(hors)}")
    dec = [r for r in lignes_csv if r["raison"].startswith(DECALEES)]
    print(f"Sécurité : valeurs devenues « lu, non confirmé : {DECALEES} » : {len(dec)}, "
          f"dans {len({r['fichier'] for r in dec})} rapports")
    for r in dec:
        print(f"  {r['societe']} {r['annee']} {r['chiffre']} {r['exercice']} : {r['valeur']}")
    print("\nContinuité (N-1 du rapport de l'année = N du rapport précédent ; affichage seulement) :")
    for s_, a, code, lu1, lu0, ecart, verdict in continuite(lus):
        e = "" if ecart is None else f" ; écart {ecart:,.2f}".replace(",", " ").replace(".", ",")
        print(f"  {s_} {a} {code:4s} {verdict:14s} N-1 {lu1} ; N {a - 1} {lu0}{e}")
    print("\nOrdres de grandeur douteux :")
    for d in douteuses:
        print("  " + " ; ".join(map(str, d)))
    if args.csv:
        with open(args.csv, "w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(lignes_csv[0]))
            w.writeheader()
            w.writerows(lignes_csv)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
