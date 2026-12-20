"""Entraîne le classifieur de pages sur tout le jeu de développement.

Données : eval/pages_dataset.csv (étiquettes) et le texte des pages, relu
dans data/raw/. Écrit models/pages_tfidf.joblib.

Usage : python scripts/build_pages_dataset.py   (si les étiquettes ont changé)
        python scripts/train_page_model.py
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from mizan.page_classifier import ETATS, MODELE_PAR_DEFAUT, PageClassifier  # noqa: E402
from mizan.pdftext import read_pages  # noqa: E402

COLONNES = {"actif": "est_actif", "passif": "est_passif", "cpc": "est_cpc"}


def charger_pages(exclure: str | None = None):
    """Textes et étiquettes du jeu de dev, sans la société « exclure » si elle est donnée."""
    texts, labels, societes = charger_tout()
    keep = [i for i, s in enumerate(societes) if s != exclure]
    return [texts[i] for i in keep], {e: [labels[e][i] for i in keep] for e in ETATS}


def charger_tout():
    """Textes, étiquettes et société de chaque page du jeu de dev."""
    with open(ROOT / "eval" / "pages_dataset.csv", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    with open(ROOT / "data" / "sources.csv", encoding="utf-8-sig") as fh:
        files = {(r["societe"], r["annee"]): r["fichier"] for r in csv.DictReader(fh)}
    cache: dict[str, list[str]] = {}
    texts = []
    for r in rows:
        f = files[(r["societe"], r["annee"])]
        if f not in cache:
            cache[f] = read_pages(ROOT / "data" / "raw" / f)
        texts.append(cache[f][int(r["page"]) - 1])
    labels = {e: [int(r[COLONNES[e]]) for r in rows] for e in ETATS}
    return texts, labels, [r["societe"] for r in rows]


def main() -> None:
    texts, labels = charger_pages()
    model = PageClassifier.train(texts, labels)
    model.save(MODELE_PAR_DEFAUT)
    print(f"{len(texts)} pages ; modèle écrit dans {MODELE_PAR_DEFAUT}")


if __name__ == "__main__":
    main()
