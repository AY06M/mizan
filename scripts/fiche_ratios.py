"""Fiche de recalcul manuel de l'étape F3 (critère c), dev seulement.

Usage : python scripts/fiche_ratios.py RESULTATS.json

Tire 10 indicateurs rendus par Mizan sur les 8 rapports de la vérité terrain (graine
20261227). Pour chacun : société, année, exercice, formule, et pour chaque composant
sa page et l'extrait d'image de sa ligne. La fiche ne montre ni le résultat de Mizan,
ni celui de la référence, ni les valeurs lues : l'auteur lit les montants sur l'image
et calcule d'abord ; la comparaison vient ensuite.
Écrit eval/f3_fiche.csv (colonne calcul_auteur à remplir) et .cache/verif/f3_fiche.html.
"""

from __future__ import annotations

import base64
import csv
import html
import io
import json
import random
import re
import sys
from dataclasses import asdict
from pathlib import Path

import pypdfium2 as pdfium

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from mizan.chiffres_cles import LIBELLES, extraire_pdf  # noqa: E402
from mizan.pipeline import identify  # noqa: E402
from mizan.ratios import CALCULE, calculer  # noqa: E402

GRAINE, TAILLE, DPI = 20261227, 10, 150
NOM_REFERENCE = {"dettes de financement / capitaux propres": "endettement"}
REFERENCE = ROOT / "eval" / "f3_reference.csv"
SORTIE_CSV = ROOT / "eval" / "f3_fiche.csv"
SORTIE_HTML = ROOT / ".cache" / "verif" / "f3_fiche.html"
COMPOSANTS = {"marge d'exploitation": ["III", "CA"], "marge nette": ["RN", "CA"],
              "dettes de financement / capitaux propres": ["DF", "CP"], "trésorerie nette": ["TRA", "TRP"],
              "créances clients en jours de CA": ["CLI", "CA"]}
FORMULE = {"marge d'exploitation": "III / CA", "marge nette": "résultat net / CA",
           "dettes de financement / capitaux propres": "DF / CP", "trésorerie nette": "TRA − TRP (en dirhams)",
           "créances clients en jours de CA": "CLI / CA × 360"}


def droite(c: dict) -> float:
    """Bord droit de la zone de l'état (« page p, x a–b »), pour montrer toutes les colonnes,
    même quand la ligne n'a pas de montant (cellule vide)."""
    m = re.search(r"x (\d+)–(\d+)", c.get("zone") or "")
    return float(m.group(2)) if m else c["boite"][2]


def extrait(doc, page: int, boite, x_droite: float) -> str:
    image = doc[page - 1].render(scale=DPI / 72).to_pil().convert("RGB")
    s = DPI / 72
    x0, top, x1, bottom = boite or (0, 0, 0, 0)
    largeur, hauteur = doc[page - 1].get_size()
    if boite is None or x0 < 0 or top < 0 or x1 > largeur or bottom > hauteur:
        crop = image  # couche texte décalée : page entière
    else:
        x1 = min(largeur, max(x1, x_droite) + 10)
        crop = image.crop((int((x0 - 15) * s), int((top - 30) * s), int(x1 * s), int((bottom + 30) * s)))
    buf = io.BytesIO()
    crop.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode()


def main() -> int:
    with open(REFERENCE, encoding="utf-8") as fh:
        rapports_ref = {(r["societe"], int(r["annee"])) for r in csv.DictReader(fh)}
    resultats = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    pool, chiffres_de, figures_de = [], {}, {}
    for res in resultats:
        pdf = ROOT / "data" / "raw" / res["file"]
        if not pdf.is_file():
            continue
        societe, annee, _ = identify(pdf)
        if (societe, annee) not in rapports_ref:
            continue
        chiffres = [asdict(c) for c in extraire_pdf(pdf, res["figures"], res["checks"])]
        chiffres_de[res["file"]] = {c["code"]: c for c in chiffres}
        figures_de[res["file"]] = res["figures"]
        for i in calculer(chiffres, res["checks"], res["figures"]):
            if i.type == "indicateur" and i.statut == CALCULE:
                pool.append((res["file"], societe, annee, i.nom, i.exercice))
    # Tri sur le nom de la référence (« endettement » avant son changement de nom), pour que la
    # graine redonne le même tirage qu'à la fiche remplie par l'auteur.
    pool.sort(key=lambda t: (t[0], t[1], t[2], NOM_REFERENCE.get(t[3], t[3]), t[4]))
    choix = random.Random(GRAINE).sample(pool, TAILLE)
    lignes, blocs, docs = [], [], {}
    for k, (fichier, societe, annee, nom, ex) in enumerate(choix, 1):
        doc = docs.setdefault(fichier, pdfium.PdfDocument(str(ROOT / "data" / "raw" / fichier)))
        annee_col = annee if ex == "N" else annee - 1
        comps = []
        for code in COMPOSANTS[nom]:
            if code == "RN":  # résultat net du CPC, chiffre principal : page entière
                f = figures_de[fichier]["resultat_net_cpc"]
                comps.append((code, f["page"], None, 0.0))
                continue
            c = chiffres_de[fichier][code]
            comps.append((code, c["page"], c["boite"], droite(c)))
        lignes.append(dict(numero=k, fichier=fichier, societe=societe, annee=annee, indicateur=nom, exercice=ex,
                           formule=FORMULE[nom],
                           composants_pages=" ; ".join(f"{code} p. {p}" for code, p, _, _ in comps),
                           calcul_auteur=""))
        images = "".join(
            f'<figure><figcaption>{code} : {html.escape(LIBELLES.get(code, "résultat net du CPC"))}, p. {p}</figcaption>'
            f'<img alt="{code} p. {p}" src="data:image/png;base64,{extrait(doc, p, b, xd)}"></figure>'
            for code, p, b, xd in comps)
        blocs.append(f"""
<section>
  <h2>{k}. {html.escape(societe)} {annee} · {html.escape(nom)} · {ex}</h2>
  <p>Formule : <b>{html.escape(FORMULE[nom])}</b>. Colonne à lire : <b>{ex}</b> (exercice {annee_col}).
  Une cellule vide compte pour zéro, sauf au dénominateur. Montants dans l'unité de la page
  (indiquée en tête de l'état).</p>
  {images}
</section>""")
    with open(SORTIE_CSV, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(lignes[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(lignes)
    SORTIE_HTML.parent.mkdir(parents=True, exist_ok=True)
    SORTIE_HTML.write_text(f"""<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Fiche F3</title>
<style>
:root {{ --fond:#fff; --texte:#1a1a1a; --gris:#666; --bord:#ddd; }}
@media (prefers-color-scheme: dark) {{ :root {{ --fond:#161616; --texte:#eee; --gris:#aaa; --bord:#333; }} }}
body {{ background:var(--fond); color:var(--texte); font:15px/1.45 system-ui, sans-serif; margin:0 auto; padding:16px; max-width:1100px; }}
section {{ border-top:1px solid var(--bord); padding:14px 0; }}
h2 {{ font-size:17px; margin:0 0 6px; }}
figure {{ margin:10px 0; }}
figcaption {{ color:var(--gris); font-size:13px; }}
img {{ max-width:100%; height:auto; border:1px solid var(--bord); background:#fff; }}
</style></head><body>
<h1>F3 : 10 indicateurs à recalculer à la main</h1>
<p>Tirés au hasard (graine {GRAINE}) parmi les indicateurs rendus sur les 8 rapports de la vérité terrain.
Ni le résultat de Mizan ni celui de la référence ne sont donnés : lire les montants sur l'extrait (ou dans le PDF,
à la page indiquée), calculer, puis reporter le résultat dans <code>eval/f3_fiche.csv</code>, colonne
<code>calcul_auteur</code>.</p>
{''.join(blocs)}
</body></html>""", encoding="utf-8")
    print(f"{SORTIE_HTML} ; {SORTIE_CSV}")
    for r in lignes:
        print(f"  {r['numero']:2d}. {r['societe']} {r['annee']} · {r['indicateur']} · {r['exercice']} · "
              f"{r['formule']} · {r['composants_pages']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
