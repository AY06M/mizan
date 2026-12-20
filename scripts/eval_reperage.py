"""Mesure hors pli du repérage par classifieur, comparé au repérage par règles.

Pour chaque rapport du jeu de développement (data/raw/, jeu = dev), le
classifieur est entraîné sans la société du rapport (les deux années de CTM et
de Jet Contractors sortent ensemble), puis le rapport est analysé dans les deux
modes. Aucun fichier de data/test/ n'est lu.

Écrit eval/reperage_hors_pli.csv et affiche la comparaison.

Usage : python scripts/eval_reperage.py
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from mizan.checks import OK  # noqa: E402
from mizan.page_classifier import ETATS, PageClassifier  # noqa: E402
from mizan.pipeline import (ETATS_AMBIGUS, REPERAGE_CLASSIFIEUR, REPERAGE_REGLES,  # noqa: E402
                            analyse_report)
from train_page_model import charger_tout  # noqa: E402

PRINCIPAUX = ("actif = passif", "résultat net bilan = CPC",
              "actif N-1 = passif N-1", "résultat net N-1 : bilan = CPC")


def ligne(r, mode: str) -> dict:
    status = {c.name: c.status for c in r.checks}
    t = r.reperage
    row = {"societe": r.societe, "annee": r.annee, "mode": mode, "statut": r.statut,
           "combinaisons": t.combinaisons if t else 0,
           "combinaisons_securite": t.combinaisons_securite if t else 0,
           "ambiguite": int(r.statut.startswith(ETATS_AMBIGUS)),
           "jeux_coherents": " | ".join(t.coherentes) if t else ""}
    for name in PRINCIPAUX:
        row[name] = status.get(name)
    f = r.figures
    row["total_actif"] = f.total_actif.n if f.total_actif else None
    row["resultat_net"] = f.resultat_net_cpc.n if f.resultat_net_cpc else None
    for e in ETATS:
        kept = t.retenues.get(e) if t else None
        row[f"page_{e}"] = kept.page if kept else None
        row[f"rang_{e}"] = kept.rang if kept else None
        row[f"proba_{e}"] = kept.probabilite if kept else None
        tried = t.essayees.get(e, []) if t else []
        row[f"essayees_{e}"] = " ; ".join(
            f"{x.page} ({x.probabilite:.2f})" if x.probabilite is not None else str(x.page)
            for x in tried)
    return row


def main() -> None:
    with open(ROOT / "data" / "sources.csv", encoding="utf-8-sig") as fh:
        sources = [r for r in csv.DictReader(fh) if r["jeu"] == "dev"]
    texts, labels, societes = charger_tout()
    rows = []
    models: dict[str, PageClassifier] = {}
    for src in sorted(sources, key=lambda r: (r["societe"], r["annee"])):
        societe = src["societe"]
        if societe not in models:
            keep = [i for i, s in enumerate(societes) if s != societe]
            models[societe] = PageClassifier.train(
                [texts[i] for i in keep], {e: [labels[e][i] for i in keep] for e in ETATS})
        pdf = ROOT / "data" / "raw" / src["fichier"]
        print(f"{societe} {src['annee']}…", flush=True)
        rows.append(ligne(analyse_report(pdf, reperage=REPERAGE_REGLES), REPERAGE_REGLES))
        rows.append(ligne(analyse_report(pdf, reperage=REPERAGE_CLASSIFIEUR,
                                         classifier=models[societe]), REPERAGE_CLASSIFIEUR))

    out = ROOT / "eval" / "reperage_hors_pli.csv"
    with open(out, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    n = len(sources)
    print(f"\n{'contrôle':34} règles  classifieur  (sur {n} rapports)")
    for name in PRINCIPAUX:
        a = sum(r[name] == OK for r in rows if r["mode"] == REPERAGE_REGLES)
        b = sum(r[name] == OK for r in rows if r["mode"] == REPERAGE_CLASSIFIEUR)
        print(f"{name:34} {a:>5}  {b:>11}")
    for mode in (REPERAGE_REGLES, REPERAGE_CLASSIFIEUR):
        sel = [r for r in rows if r["mode"] == mode]
        print(f"{mode}: {sum(r['combinaisons'] for r in sel)} combinaisons essayées "
              f"(dont {sum(r['combinaisons_securite'] for r in sel)} pour la sécurité), "
              f"{sum(r['ambiguite'] for r in sel)} ambiguïtés")
    print(f"\nDétail écrit dans {out}")


if __name__ == "__main__":
    main()
