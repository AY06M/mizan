"""Échantillon de vérification des chiffres clés retenus hors vérité terrain (étape F2).

Usage : python scripts/verif_echantillon_chiffres.py MESURE.csv

MESURE.csv est la sortie --csv de scripts/eval_chiffres_cles.py. Tire 30 valeurs
retenues sur les rapports sans vérité terrain, graine fixe, au moins 8 rapports
(une valeur par rapport d'abord, dans un ordre tiré au hasard, puis le reste au
hasard). Écrit eval/f2_echantillon.csv (colonne verification_humaine à remplir) et
la page locale .cache/verif/chiffres_cles_echantillon.html : pour chaque valeur,
l'extrait de la page avec la ligne et le montant encadré, le libellé lu et la page.
Ne lit que data/raw/.
"""

from __future__ import annotations

import base64
import csv
import html
import io
import random
import sys
from pathlib import Path

import pypdfium2 as pdfium
from PIL import ImageDraw

ROOT = Path(__file__).resolve().parents[1]
GRAINE = 20261224
TAILLE = 30
MIN_RAPPORTS = 8
DPI = 150
SORTIE_CSV = ROOT / "eval" / "f2_echantillon.csv"
SORTIE_HTML = ROOT / ".cache" / "verif" / "chiffres_cles_echantillon.html"


def tirer(lignes: list[dict]) -> list[dict]:
    rng = random.Random(GRAINE)
    pool = sorted(lignes, key=lambda r: (r["fichier"], r["chiffre"], r["exercice"]))
    rng.shuffle(pool)
    rapports = sorted({r["fichier"] for r in pool})
    if len(rapports) < MIN_RAPPORTS:
        raise SystemExit(f"seulement {len(rapports)} rapports avec des valeurs retenues")
    choix = []
    for f in rapports:  # une valeur par rapport
        choix.append(next(r for r in pool if r["fichier"] == f))
    reste = [r for r in pool if r not in choix]
    choix += reste[:max(0, TAILLE - len(choix))]
    return choix[:TAILLE]


HORS_PAGE = ("positions des mots hors de la page (couche texte décalée par rapport à l'image) : "
             "extrait non localisable, page entière affichée")


def hors_page(doc, r: dict) -> bool:
    largeur, hauteur = doc[int(r["page"]) - 1].get_size()
    x0, top, x1, bottom = map(float, r["boite"].split())
    return x0 < 0 or top < 0 or x1 > largeur or bottom > hauteur


def extrait(doc, r: dict) -> str:
    page = doc[int(r["page"]) - 1]
    s = DPI / 72
    image = page.render(scale=s).to_pil().convert("RGB")
    if hors_page(doc, r):
        buf = io.BytesIO()
        image.save(buf, format="PNG")
        return base64.b64encode(buf.getvalue()).decode()
    x0, top, x1, bottom = map(float, r["boite"].split())
    if r["x_montant"]:
        a, b = map(float, r["x_montant"].split())
        ImageDraw.Draw(image).rectangle([(a - 2) * s, (top - 2) * s, (b + 2) * s, (bottom + 2) * s],
                                        outline=(200, 30, 30), width=2)
        x1 = max(x1, b)
    crop = image.crop((int((x0 - 15) * s), int((top - 25) * s), int((x1 + 15) * s), int((bottom + 25) * s)))
    buf = io.BytesIO()
    crop.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode()


def montant(r: dict) -> str:
    if r["vide"]:
        return "cellule vide"
    e, d = f"{abs(float(r['valeur'])):,.2f}".split(".")
    return ("−" if float(r["valeur"]) < 0 else "") + e.replace(",", " ") + "," + d


def main() -> int:
    with open(sys.argv[1], encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    lignes = [r for r in rows if not r["verite"] and r["statut"] == "retenu"]
    choix = tirer(lignes)
    champs = ["fichier", "societe", "annee", "chiffre", "exercice", "page", "valeur", "vide", "force",
              "calcul", "ligne", "verification_humaine"]
    with open(SORTIE_CSV, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=champs, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        for r in choix:
            w.writerow({**r, "verification_humaine": ""})
    docs, blocs = {}, []
    for k, r in enumerate(choix, 1):
        pdf = ROOT / "data" / "raw" / r["fichier"]
        docs.setdefault(pdf, pdfium.PdfDocument(str(pdf)))
        note = f'<p class="alerte">{HORS_PAGE}</p>' if hors_page(docs[pdf], r) else ""
        blocs.append(f"""
<section>
  <div class="meta"><b>{k}. {html.escape(r['societe'])} {r['annee']}</b> · p. {r['page']} ·
  {html.escape(r['chiffre'])} · <b>{r['exercice']}</b><br>
  <span class="valeur">{montant(r)}</span> <span class="force">force {html.escape(r['force'])}</span><br>
  <span class="lib">libellé lu : {html.escape(r['ligne'])}</span><br>
  <span class="calc">{html.escape(r['calcul'])}</span>{note}</div>
  <img alt="extrait de la page {r['page']}" src="data:image/png;base64,{extrait(docs[pdf], r)}">
</section>""")
    SORTIE_HTML.parent.mkdir(parents=True, exist_ok=True)
    nb = len({r["fichier"] for r in choix})
    SORTIE_HTML.write_text(f"""<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Échantillon des chiffres clés</title>
<style>
:root {{ --fond:#fff; --texte:#1a1a1a; --gris:#666; --bord:#ddd; }}
@media (prefers-color-scheme: dark) {{ :root {{ --fond:#161616; --texte:#eee; --gris:#aaa; --bord:#333; }} }}
body {{ background:var(--fond); color:var(--texte); font:15px/1.45 system-ui, sans-serif; margin:0 auto; padding:16px; max-width:1100px; }}
section {{ border-top:1px solid var(--bord); padding:14px 0; }}
.valeur {{ font:600 20px ui-monospace, monospace; }}
.alerte {{ color:#b00; font-weight:600; }}
.lib, .calc, .force {{ color:var(--gris); font-size:13px; }}
img {{ max-width:100%; height:auto; margin-top:8px; border:1px solid var(--bord); background:#fff; }}
</style></head><body>
<h1>Échantillon des chiffres clés retenus</h1>
<p>{len(choix)} valeurs retenues, tirées au hasard (graine {GRAINE}) sur {nb} rapports du dev sans vérité terrain.
Montant encadré en rouge sur l'extrait de la page. Résultat à reporter dans <code>eval/f2_echantillon.csv</code>.</p>
{''.join(blocs)}
</body></html>""", encoding="utf-8")
    print(f"{SORTIE_HTML} : {len(choix)} valeurs, {nb} rapports ; {SORTIE_CSV}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
