"""Construit eval/pages_dataset.csv : une ligne par page des rapports de développement.

Étiquettes tirées de eval/pages_reference.csv. Une page peut porter deux
états (actif et passif sur la même page, ou passif et CPC) : l'étiquette les
joint par « + » et trois colonnes binaires (est_actif, est_passif, est_cpc)
servent à l'apprentissage, un classifieur par état. porte_resultat_net marque
la dernière page de chaque CPC, celle du résultat net.

Les pages scannées (moins de 200 caractères) sont exclues et comptées à part.
Aucune étiquette n'est produite pour data/test/.

Usage : python scripts/build_pages_dataset.py
"""

from __future__ import annotations

import csv
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from mizan.pages_features import document_features, feature_names, is_scanned_page  # noqa: E402
from mizan.pdftext import read_pages  # noqa: E402

ETATS = ("bilan actif", "bilan passif", "CPC")


def load_reference(path: Path) -> dict[tuple[str, int], dict[str, set[int]]]:
    ref: dict[tuple[str, int], dict[str, set[int]]] = defaultdict(lambda: {e: set() for e in ETATS})
    with open(path, encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            ref[(row["societe"], int(row["annee"]))][row["etat"]].add(int(row["page"]))
    return ref


def dev_reports(sources: Path) -> list[dict[str, str]]:
    with open(sources, encoding="utf-8-sig") as fh:
        return [r for r in csv.DictReader(fh) if r["jeu"] == "dev"]


def main() -> None:
    ref = load_reference(ROOT / "eval" / "pages_reference.csv")
    names = feature_names()
    out_rows, scanned = [], defaultdict(int)
    for report in dev_reports(ROOT / "data" / "sources.csv"):
        key = (report["societe"], int(report["annee"]))
        pages = read_pages(ROOT / "data" / "raw" / report["fichier"])
        features = document_features(pages)
        states = ref[key]
        cpc = states["CPC"]
        for number, (text, f) in enumerate(zip(pages, features), start=1):
            if is_scanned_page(text):
                scanned[key] += 1
                continue
            labels = [e for e in ETATS if number in states[e]]
            out_rows.append({
                "societe": key[0], "annee": key[1], "page": number,
                "etiquette": "+".join(labels) or "autre",
                "est_actif": int(number in states["bilan actif"]),
                "est_passif": int(number in states["bilan passif"]),
                "est_cpc": int(number in cpc),
                "porte_resultat_net": int(number in cpc and number + 1 not in cpc),
                **{n: round(f[n], 4) for n in names},
            })
    with open(ROOT / "eval" / "pages_dataset.csv", "w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(out_rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(out_rows)
    counts = defaultdict(int)
    for r in out_rows:
        counts[r["etiquette"]] += 1
    print(f"{len(out_rows)} pages avec texte, {sum(scanned.values())} pages scannées exclues")
    for k, v in sorted(counts.items()):
        print(f"  {k}: {v}")
    print("Pages scannées par rapport :", dict(scanned))


if __name__ == "__main__":
    main()
