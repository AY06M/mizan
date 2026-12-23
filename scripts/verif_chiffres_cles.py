"""Page HTML locale pour vérifier à l'œil la vérité terrain des chiffres clés (étape F1).

Pour chaque valeur de eval/verite_terrain_chiffres.csv, la page montre l'extrait
de l'image de la page à côté de la valeur transcrite, avec le montant encadré.
La ligne est cherchée dans les mots de pdfplumber : la suite de mots dont les
chiffres sont exactement ceux de la valeur, sur la ligne dont le libellé est le
plus proche du libellé lu. Sur une double page, l'extrait se limite à la moitié
qui porte le montant. Une « cellule vide » est montrée par sa ligne ; une autre valeur
introuvable telle quelle est signalée en rouge.

Usage : python scripts/verif_chiffres_cles.py
Écrit .cache/verif/chiffres_cles.html (ignoré par git). Ne lit que data/raw/.
"""

from __future__ import annotations

import base64
import csv
import html
import io
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import pypdfium2 as pdfium  # noqa: E402
from PIL import ImageDraw  # noqa: E402

from mizan import ocr  # noqa: E402
from mizan.pipeline import identify  # noqa: E402
from mizan.positions import PositionReader  # noqa: E402

VERITE = ROOT / "eval" / "verite_terrain_chiffres.csv"
SORTIE = ROOT / ".cache" / "verif" / "chiffres_cles.html"
DPI = 150
MARGE = 6.0  # points, au-dessus et au-dessous de la ligne


def chiffres(text: str) -> str:
    return re.sub(r"\D", "", text)


def suites(row: list[dict], digits: str) -> list[list[dict]]:
    """Suites de mots consécutifs dont les chiffres font exactement `digits`."""
    out = []
    for i in range(len(row)):
        acc = ""
        for j in range(i, len(row)):
            d = chiffres(row[j]["text"])
            if not d and (j == i or re.search(r"[A-Za-zÀ-ÿ]", row[j]["text"])):
                break
            acc += d
            if acc == digits:
                out.append(row[i:j + 1])
                break
            if not digits.startswith(acc):
                break
    return out


def montants_apres(row: list[dict], fin: dict) -> int:
    """Nombre de montants imprimés à droite d'un mot : groupes de mots à chiffres séparés par un blanc."""
    suite = [w for w in row if w["x0"] > fin["x1"]]
    n, prec = 0, fin
    for w in suite:
        if not chiffres(w["text"]):
            prec = None
            continue
        cw = (w["x1"] - w["x0"]) / max(1, len(w["text"]))
        if prec is None or prec is fin or w["x0"] - prec["x1"] > 1.5 * cw:
            n += 1
        prec = w
    return n


def trouve(rows, valeur: str, libelle: str, entier: bool, apres: int):
    """(ligne, mots du montant) : la ligne au libellé le plus proche parmi celles qui portent le montant.

    Dans la ligne, le montant retenu est celui qui a `apres` montants à sa droite (colonne de
    l'exercice ou de l'exercice précédent), à défaut le plus à droite.
    """
    v = abs(float(valeur))
    formes = [chiffres(f"{v:.2f}")]
    if entier or v == 0:
        formes.append(str(int(v)))
    candidats = []
    for row in rows:
        for f in formes:
            for s in suites(row, f):
                texte = " ".join(w["text"] for w in row if w["x1"] <= s[0]["x0"])
                candidats.append((ocr.score_libelle(texte, libelle) if libelle else 0.0, row, s))
    if not candidats:
        return None, None
    meilleur = max(c[0] for c in candidats)
    dans_ligne = [c for c in candidats if c[0] == meilleur]
    row = dans_ligne[0][1]
    dans_ligne = [c for c in dans_ligne if c[1] is row]
    juste = [c for c in dans_ligne if montants_apres(row, c[2][-1]) == apres]
    _, row, s = max(juste or dans_ligne, key=lambda c: c[2][0]["x0"])
    return row, s


def extrait(doc, page: int, row: list[dict], montant: list[dict] | None) -> str:
    pg = doc[page - 1]
    largeur, hauteur = pg.get_size()
    s = DPI / 72
    image = pg.render(scale=s).to_pil().convert("RGB")
    mots = row
    if largeur > hauteur and montant:  # double page : la moitié du montant
        moitie = montant[0]["x0"] >= largeur / 2
        mots = [w for w in row if (w["x0"] >= largeur / 2) == moitie]
    top = max(0.0, min(w["top"] for w in mots) - MARGE)
    bottom = min(hauteur, max(w["bottom"] for w in mots) + MARGE)
    x0 = max(0.0, min(w["x0"] for w in mots) - 15)
    x1 = min(largeur, max(w["x1"] for w in mots) + 15)
    if montant:
        d = ImageDraw.Draw(image)
        d.rectangle([(min(w["x0"] for w in montant) - 2) * s, (min(w["top"] for w in montant) - 2) * s,
                     (max(w["x1"] for w in montant) + 2) * s, (max(w["bottom"] for w in montant) + 2) * s],
                    outline=(200, 30, 30), width=2)
    crop = image.crop((int(x0 * s), int(top * s), int(x1 * s), int(bottom * s)))
    buf = io.BytesIO()
    crop.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode()


VIDE = "cellule vide"


def montant(valeur: str, unite: str) -> str:
    if valeur == VIDE:
        return VIDE
    v = float(valeur)
    entier, dec = f"{abs(v):,.2f}".split(".")
    texte = ("−" if v < 0 else "") + entier.replace(",", " ") + "," + dec
    return texte + ("" if unite == "dirhams" else f" ({unite})")


def main() -> int:
    pdfs = {identify(p)[:2]: p for p in sorted((ROOT / "data" / "raw").glob("*.pdf"))}
    with open(VERITE, encoding="utf-8") as fh:
        verite = list(csv.DictReader(fh))
    docs, readers, blocs, absents = {}, {}, [], 0
    for r in verite:
        pdf = pdfs[(r["societe"], int(r["annee"]))]
        if pdf not in docs:
            docs[pdf], readers[pdf] = pdfium.PdfDocument(str(pdf)), PositionReader(pdf)
        page = int(r["page"])
        rows = readers[pdf].rows(page)
        # Colonne désignée par son année : le rapport publie trois exercices (N, N-1, N-2).
        apres = (1 if r["exercice"] == "N" else 0) + (1 if re.search(r"\d{4}", r["colonne"]) else 0)
        row, mots = None, None
        if r["valeur"] != VIDE:
            row, mots = trouve(rows, r["valeur"], r["libelle_lu"] or r["libelle_cgnc"], r["unite"] != "dirhams", apres)
        note = ""
        if row is None and r["valeur"] == VIDE:
            row = max(rows, key=lambda x: ocr.score_libelle(" ".join(w["text"] for w in x), r["libelle_cgnc"]))
        elif row is None:
            absents += 1
            row = max(rows, key=lambda x: ocr.score_libelle(" ".join(w["text"] for w in x), r["libelle_cgnc"]))
            note = '<p class="alerte">valeur non trouvée telle quelle dans le texte : extrait choisi par le libellé</p>'
        if r["note"]:
            note += f'<p class="note">{html.escape(r["note"])}</p>'
        blocs.append(f"""
<section>
  <div class="meta"><b>{html.escape(r['societe'])} {r['annee']}</b> · p. {page} · {html.escape(r['etat'])}
  · {html.escape(r['libelle_cgnc'])} · <b>{html.escape(r['colonne'])}</b><br>
  <span class="valeur">{montant(r['valeur'], r['unite'])}</span>
  <span class="verif">{html.escape(r['statut'])} · {html.escape(r['verification'])}</span>{note}</div>
  <img alt="extrait" src="data:image/png;base64,{extrait(docs[pdf], page, row, mots)}">
</section>""")
    for reader in readers.values():
        reader.close()
    SORTIE.parent.mkdir(parents=True, exist_ok=True)
    SORTIE.write_text(f"""<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Vérité terrain des chiffres clés</title>
<style>
:root {{ --fond:#fafaf8; --texte:#1d1d1b; --doux:#6b6b66; --trait:#ddd; --alerte:#b3261e; }}
@media (prefers-color-scheme: dark) {{ :root {{ --fond:#161615; --texte:#ecece8; --doux:#a3a39c; --trait:#333; --alerte:#ff8a80; }} }}
body {{ background:var(--fond); color:var(--texte); font:15px/1.45 system-ui, sans-serif; margin:0 auto; max-width:1200px; padding:16px; }}
section {{ border-top:1px solid var(--trait); padding:14px 0; }}
.meta {{ margin-bottom:8px; }}
.valeur {{ font:600 20px ui-monospace, monospace; }}
.verif {{ color:var(--doux); margin-left:12px; font-size:13px; }}
.alerte {{ color:var(--alerte); margin:4px 0; }}
.note {{ color:var(--doux); margin:4px 0; font-style:italic; }}
img {{ max-width:100%; border:1px solid var(--trait); background:#fff; }}
</style></head><body>
<h1>Vérité terrain des chiffres clés</h1>
<p>{len(verite)} valeurs de {len(docs)} rapports. Pour chacune : la valeur transcrite et la ligne de la page,
le montant encadré en rouge. {absents} extrait(s) choisi(s) par le libellé seulement (signalés en rouge).</p>
{''.join(blocs)}
</body></html>""", encoding="utf-8")
    print(f"{SORTIE} : {len(verite)} valeurs, {absents} extraits choisis par le libellé")
    return 0


if __name__ == "__main__":
    sys.exit(main())
