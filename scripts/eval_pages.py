"""Évaluation croisée par société du classifieur de pages (jeu de développement).

À chaque tour, une société est laissée de côté (les deux années de CTM et de
Jet Contractors restent ensemble) ; les modèles sont entraînés sur les autres
et notent chaque page de la société laissée de côté.

Modèles comparés (un classifieur binaire par état : actif, passif, CPC) :
  a) règles actuelles de locate.py (précision et rappel seulement) ;
  b) régression logistique sur les variables de pages_features.py ;
  c) régression logistique sur le texte (TF-IDF, chiffres ignorés) ;
  d) gradient boosting sur les variables (HistGradientBoostingClassifier).
Hyperparamètres fixés avant le premier lancement, sans réglage sur les plis.

Mesures : précision et rappel par état (seuil 0,5) ; rang de la vraie page
par rapport (pour le CPC, la page du résultat net) ; part des rapports dont
toutes les pages d'états sont classées 1res.

Usage : python scripts/eval_pages.py   (après scripts/build_pages_dataset.py)
Écrit eval/classifieur_pages.md.
"""

from __future__ import annotations

import csv
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from mizan.locate import classify_page  # noqa: E402
from mizan.pages_features import feature_names  # noqa: E402
from mizan.pdftext import read_pages  # noqa: E402

ETATS = {"actif": "est_actif", "passif": "est_passif", "cpc": "est_cpc"}
NOMS_ETATS = {"actif": "bilan actif", "passif": "bilan passif", "cpc": "CPC"}
SEUIL = 0.5


# --- Modèles (hyperparamètres fixés à l'avance) ---------------------------------

def logistique_variables():
    return make_pipeline(
        FunctionTransformer(np.log1p),
        StandardScaler(),
        LogisticRegression(C=1.0, class_weight="balanced", max_iter=5000),
    )


def _sans_chiffres(text: str) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()
    return re.sub(r"\d", " ", text)


def logistique_texte():
    return make_pipeline(
        TfidfVectorizer(preprocessor=_sans_chiffres, token_pattern=r"(?u)\b[a-z]{2,}\b",
                        ngram_range=(1, 2), min_df=2, sublinear_tf=True),
        LogisticRegression(C=1.0, class_weight="balanced", max_iter=5000),
    )


def boosting_variables():
    return HistGradientBoostingClassifier(class_weight="balanced", random_state=0)


MODELES = {
    "b) logistique, variables": ("variables", logistique_variables),
    "c) logistique, texte (TF-IDF)": ("texte", logistique_texte),
    "d) gradient boosting, variables": ("variables", boosting_variables),
}


# --- Données --------------------------------------------------------------------

def charger():
    with open(ROOT / "eval" / "pages_dataset.csv", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    names = feature_names()
    X = np.array([[float(r[n]) for n in names] for r in rows])
    with open(ROOT / "data" / "sources.csv", encoding="utf-8-sig") as fh:
        files = {(r["societe"], r["annee"]): r["fichier"] for r in csv.DictReader(fh)}
    pages_cache: dict[str, list[str]] = {}
    texts = []
    for r in rows:
        f = files[(r["societe"], r["annee"])]
        if f not in pages_cache:
            pages_cache[f] = read_pages(ROOT / "data" / "raw" / f)
        texts.append(pages_cache[f][int(r["page"]) - 1])
    return rows, X, texts, names


def natures():
    """Nature des pages « autre » : repérages à tort des règles, puis pages vues dans les erreurs des modèles."""
    out = {}
    for name in ("pages_faux_reperages.csv", "pages_natures_complementaires.csv"):
        with open(ROOT / "eval" / name, encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                out.setdefault((r["societe"], r["annee"], r["page"]), f'{r["nature"]} ({r["precision"]})')
    return out


# --- Évaluation -------------------------------------------------------------------

def scores_croises(rows, X, texts, groups, factory, kind, y):
    scores = np.zeros(len(rows))
    for g in sorted(set(groups)):
        test = np.array([gr == g for gr in groups])
        model = factory()
        data = np.array(texts, dtype=object) if kind == "texte" else X
        model.fit(data[~test], y[~test])
        scores[test] = model.predict_proba(data[test])[:, 1]
    return scores


def precision_rappel(pred, y):
    tp = int(np.sum(pred & (y == 1)))
    fp = int(np.sum(pred & (y == 0)))
    fn = int(np.sum(~pred & (y == 1)))
    p = tp / (tp + fp) if tp + fp else float("nan")
    r = tp / (tp + fn) if tp + fn else float("nan")
    return p, r, tp, fp, fn


def rangs(rows, scores, truth):
    """Rang (1 = meilleur score) de la vraie page la mieux classée, par rapport."""
    by_report = defaultdict(list)
    for i, r in enumerate(rows):
        by_report[(r["societe"], r["annee"])].append(i)
    out = {}
    for key, idx in by_report.items():
        true = [i for i in idx if truth[i]]
        if not true:
            continue  # vraie page scannée : rang non mesurable
        order = sorted(idx, key=lambda i: -scores[i])
        out[key] = (min(order.index(i) for i in true) + 1, order[0])
    return out


def fmt(x):
    return "—" if x != x else f"{x:.2f}"


def main() -> None:
    rows, X, texts, names = charger()
    groups = [r["societe"] for r in rows]
    nat = natures()
    ys = {e: np.array([int(r[c]) for r in rows]) for e, c in ETATS.items()}
    y_bilan = ys["actif"] | ys["passif"]
    y_net = np.array([int(r["porte_resultat_net"]) for r in rows])
    md = ["# Classifieur de pages : évaluation croisée par société", "",
          f"Jeu de développement : {len(rows)} pages avec texte, {len(set(groups))} sociétés "
          "(une société laissée de côté par tour ; CTM et Jet Contractors, deux années chacune, "
          "restent ensemble). Pages scannées exclues. Seuil de décision : 0,5.", ""]

    # a) règles actuelles
    rules = [classify_page(t) for t in texts]
    r_bilan = np.array([k == "sociaux" and b for k, b, _ in rules])
    r_cpc = np.array([k == "sociaux" and c for k, _, c in rules])
    md += ["## Précision et rappel par état", "",
           "Les règles ne distinguent pas l'actif du passif : elles sont mesurées sur « bilan » "
           "(actif ou passif). Les modèles le sont aussi, une page étant « bilan » si elle est "
           "prédite actif ou passif.", "",
           "| Modèle | Actif P | Actif R | Passif P | Passif R | Bilan P | Bilan R | CPC P | CPC R |",
           "|---|---|---|---|---|---|---|---|---|"]
    pb = precision_rappel(r_bilan, y_bilan)
    pc = precision_rappel(r_cpc, ys["cpc"])
    md.append(f"| a) règles actuelles | — | — | — | — | {fmt(pb[0])} | {fmt(pb[1])} | {fmt(pc[0])} | {fmt(pc[1])} |")
    counts = {"a) règles actuelles": {"bilan": pb[2:], "cpc": pc[2:]}}

    results = {}
    for name, (kind, factory) in MODELES.items():
        sc = {e: scores_croises(rows, X, texts, groups, factory, kind, ys[e]) for e in ETATS}
        results[name] = sc
        pr = {e: precision_rappel(sc[e] >= SEUIL, ys[e]) for e in ETATS}
        bil = precision_rappel((sc["actif"] >= SEUIL) | (sc["passif"] >= SEUIL), y_bilan)
        counts[name] = {e: pr[e][2:] for e in ETATS} | {"bilan": bil[2:]}
        md.append(f"| {name} | {fmt(pr['actif'][0])} | {fmt(pr['actif'][1])} | {fmt(pr['passif'][0])} | "
                  f"{fmt(pr['passif'][1])} | {fmt(bil[0])} | {fmt(bil[1])} | {fmt(pr['cpc'][0])} | {fmt(pr['cpc'][1])} |")
        print(name, "fait")
    md += ["", "Effectifs (vrais positifs, faux positifs, faux négatifs) :", ""]
    for name, c in counts.items():
        md.append(f"- {name} : " + " ; ".join(f"{k} {v[0]}/{v[1]}/{v[2]}" for k, v in c.items()))

    # Rangs
    md += ["", "## Rang de la vraie page", "",
           "Pour chaque rapport, les pages sont triées par score. Rang de la vraie page la mieux "
           "classée ; pour le CPC, la page qui porte le résultat net. Rapports dont la vraie page "
           "est scannée exclus du calcul pour cet état.", "",
           "| Modèle | Actif 1re | Actif top 3 | Passif 1re | Passif top 3 | CPC 1re | CPC top 3 | Tous les états 1ers |",
           "|---|---|---|---|---|---|---|---|"]
    truths = {"actif": ys["actif"], "passif": ys["passif"], "cpc": y_net}
    all_ranks = {}
    for name, sc in results.items():
        rk = {e: rangs(rows, sc[e], truths[e]) for e in ETATS}
        all_ranks[name] = rk
        cells = []
        for e in ETATS:
            vals = [v[0] for v in rk[e].values()]
            cells += [f"{sum(v == 1 for v in vals)}/{len(vals)}", f"{sum(v <= 3 for v in vals)}/{len(vals)}"]
        common = set(rk["actif"]) & set(rk["passif"]) & set(rk["cpc"])
        allfirst = sum(all(rk[e][k][0] == 1 for e in ETATS) for k in common)
        md.append(f"| {name} | " + " | ".join(cells) + f" | {allfirst}/{len(common)} |")

    # Variables les plus influentes (logistique entraînée sur tout le jeu)
    md += ["", "## Variables les plus influentes (régression logistique, variables)", "",
           "Coefficients sur les variables transformées (log(1 + x), puis centrées réduites), "
           "modèle entraîné sur tout le jeu de développement.", ""]
    for e in ETATS:
        model = logistique_variables().fit(X, ys[e])
        coef = model[-1].coef_[0]
        order = np.argsort(coef)
        top = ", ".join(f"{names[i]} ({coef[i]:+.2f})" for i in order[::-1][:8])
        bottom = ", ".join(f"{names[i]} ({coef[i]:+.2f})" for i in order[:5])
        md += [f"- **{NOMS_ETATS[e]}** : pour {top}", f"  ; contre {bottom}"]

    # Erreurs restantes : page classée 1re à tort
    md += ["", "## Erreurs restantes (page classée 1re à tort)", "",
           "Nature d'après eval/pages_faux_reperages.csv et eval/pages_natures_complementaires.csv. "
           "Pour le CPC, la cible est la page du résultat net : une première page de CPC classée 1re "
           "compte comme erreur.", ""]
    for name, rk in all_ranks.items():
        errors = []
        for e in ETATS:
            for key, (rank, top) in sorted(rk[e].items()):
                if rank == 1:
                    continue
                r = rows[top]
                kind = r["etiquette"] if r["etiquette"] != "autre" else nat.get(
                    (r["societe"], r["annee"], r["page"]), "non étiquetée")
                errors.append(f"  - {key[0]} {key[1]}, {NOMS_ETATS[e]} : vraie page au rang {rank} ; "
                              f"1re = p. {r['page']} ({kind})")
        md.append(f"- **{name}** : {len(errors)} erreur(s)")
        md += errors
        cnt = Counter()
        sc = results[name]
        for e in ETATS:
            for i in np.where((sc[e] >= SEUIL) & (ys[e] == 0))[0]:
                r = rows[i]
                n = r["etiquette"] if r["etiquette"] != "autre" else nat.get(
                    (r["societe"], r["annee"], r["page"]), "non étiquetée")
                cnt[n.split(" (")[0]] += 1
        md.append("  - faux positifs au seuil 0,5, par nature : "
                  + (", ".join(f"{k} {v}" for k, v in cnt.most_common()) or "aucun"))
        for e in ETATS:
            for i in np.where((sc[e] >= SEUIL) & (ys[e] == 0))[0]:
                r = rows[i]
                n = r["etiquette"] if r["etiquette"] != "autre" else nat.get(
                    (r["societe"], r["annee"], r["page"]), "non étiquetée")
                md.append(f"    - {NOMS_ETATS[e]} : {r['societe']} {r['annee']} p. {r['page']}, "
                          f"score {sc[e][i]:.2f}, {n}")

    out = ROOT / "eval" / "classifieur_pages.md"
    out.write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
