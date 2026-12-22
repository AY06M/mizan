"""Page HTML locale pour vérifier à l'œil la vérité terrain des scans.

Pour chaque valeur de eval/verite_terrain_scans.csv, la page montre l'extrait
de l'image de la page (la ligne qui porte la valeur) à côté de la valeur
transcrite. La ligne est cherchée dans la lecture OCR à 300 DPI du cache
(.cache/ocr/) pour une page scannée, sinon dans les mots de pdfplumber : la
ligne dont les chiffres contiennent ceux de la valeur, à défaut la ligne au
libellé le plus proche (signalé « valeur non trouvée telle quelle »).

Usage : python scripts/verif_verite_terrain.py
Écrit .cache/verif/index.html (ignoré par git). Ne lit que data/raw/.
"""

from __future__ import annotations

import base64
import csv
import html
import io
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import pypdfium2 as pdfium  # noqa: E402

from mizan import ocr  # noqa: E402
from mizan.pipeline import identify  # noqa: E402
from mizan.positions import PositionReader  # noqa: E402

VERITE = ROOT / "eval" / "verite_terrain_scans.csv"
SORTIE = ROOT / ".cache" / "verif" / "index.html"
DPI = 150
MARGE = 8.0  # points, au-dessus et au-dessous de la ligne


def chiffres(text: str) -> str:
    return re.sub(r"\D", "", text)


def formes(valeur: str) -> list[str]:
    """Chiffres de la valeur, avec et sans décimales nulles."""
    v = abs(float(valeur))
    out = [chiffres(f"{v:.2f}")]
    if v == int(v):
        out.append(str(int(v)))
    return out


def lignes(pdf: Path, page: int, reader: PositionReader) -> tuple[list[list[dict]], str]:
    cached = ocr._cache_file(str(pdf), page, ocr.DPI_EXTRACTION)  # jamais d'OCR ici
    if cached is not None and cached.is_file():
        return json.loads(cached.read_text(encoding="utf-8"))["rows"], "OCR docTR 300 DPI (cache)"
    return reader.rows(page), "texte (pdfplumber)"


def trouve(rows: list[list[dict]], valeur: str, libelle: str) -> tuple[list[dict], bool]:
    cibles = formes(valeur)
    for row in rows:
        if any(c in chiffres(" ".join(w["text"] for w in row)) for c in cibles):
            return row, True
    best = max(rows, key=lambda r: ocr.score_libelle(" ".join(w["text"] for w in r), libelle))
    return best, False


def extrait(doc: pdfium.PdfDocument, page: int, row: list[dict]) -> str:
    pg = doc[page - 1]
    largeur, hauteur = pg.get_size()
    image = pg.render(scale=DPI / 72).to_pil()
    s = DPI / 72
    top = max(0.0, min(w["top"] for w in row) - MARGE)
    bottom = min(hauteur, max(w["bottom"] for w in row) + MARGE)
    x0 = max(0.0, min(w["x0"] for w in row) - 20)
    crop = image.crop((int(x0 * s), int(top * s), int(largeur * s), int(bottom * s)))
    buf = io.BytesIO()
    crop.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode()


def montant(valeur: str) -> str:
    v = float(valeur)
    entier, dec = f"{abs(v):,.2f}".split(".")
    return ("−" if v < 0 else "") + entier.replace(",", " ") + "," + dec


def main() -> int:
    ocr.set_cache_dir(ROOT / ".cache" / "ocr")
    pdfs = {identify(p)[:2]: p for p in sorted((ROOT / "data" / "raw").glob("*.pdf"))}
    with open(VERITE, encoding="utf-8") as fh:
        verite = list(csv.DictReader(fh))
    blocs, docs, readers, n_absents = [], {}, {}, 0
    trouves, meme_ligne = [], {}
    for r in verite:
        pdf = pdfs[(r["societe"], int(r["annee"]))]
        if pdf not in docs:
            docs[pdf], readers[pdf] = pdfium.PdfDocument(str(pdf)), PositionReader(pdf)
        page = int(r["page"])
        rows, source = lignes(pdf, page, readers[pdf])
        row, exact = trouve(rows, r["valeur"], r["ligne"])
        cle = (r["societe"], r["annee"], page, r["ligne"])
        if exact:
            meme_ligne.setdefault(cle, row)
        trouves.append((r, pdf, page, source, row, exact, cle))
    for r, pdf, page, source, row, exact, cle in trouves:
        note = ""
        if not exact:
            n_absents += 1
            if cle in meme_ligne:
                row = meme_ligne[cle]
                note = ('<p class="alerte">valeur non trouvée telle quelle dans la lecture : extrait de la '
                        'ligne où une autre valeur de la même rubrique a été trouvée</p>')
            else:
                note = ('<p class="alerte">valeur non trouvée telle quelle dans la lecture : extrait choisi '
                        'par le libellé</p>')
        blocs.append(f"""
<section>
  <div class="meta"><b>{html.escape(r['societe'])} {r['annee']}</b> · p. {page} · {html.escape(r['etat'])}
  · {html.escape(r['ligne'])} · <b>{html.escape(r['colonne'])}</b><br>
  <span class="valeur">{montant(r['valeur'])}</span>
  <span class="verif">{html.escape(r['statut'])} · {html.escape(r['verification'])} · lecture : {source}</span>{note}</div>
  <img alt="extrait" src="data:image/png;base64,{extrait(docs[pdf], page, row)}">
</section>""")
    for reader in readers.values():
        reader.close()
    SORTIE.parent.mkdir(parents=True, exist_ok=True)
    SORTIE.write_text(f"""<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Vérité terrain des scans</title>
<style>
:root {{ --fond:#fafaf8; --texte:#1d1d1b; --doux:#6b6b66; --trait:#ddd; --alerte:#b3261e; }}
@media (prefers-color-scheme: dark) {{ :root {{ --fond:#161615; --texte:#ecece8; --doux:#a3a39c; --trait:#333; --alerte:#ff8a80; }} }}
body {{ background:var(--fond); color:var(--texte); font:15px/1.45 system-ui, sans-serif; margin:0 auto; max-width:1200px; padding:16px; }}
section {{ border-top:1px solid var(--trait); padding:14px 0; }}
.meta {{ margin-bottom:8px; }}
.valeur {{ font:600 20px ui-monospace, monospace; }}
.verif {{ color:var(--doux); margin-left:12px; font-size:13px; }}
.alerte {{ color:var(--alerte); margin:4px 0; }}
img {{ max-width:100%; border:1px solid var(--trait); background:#fff; }}
</style></head><body>
<h1>Vérité terrain des scans</h1>
<p>{len(verite)} valeurs. Pour chacune : la valeur transcrite et la ligne de l'image où elle se lit.
{n_absents} extrait(s) choisi(s) par le libellé seulement (signalés en rouge).</p>
{''.join(blocs)}
</body></html>""", encoding="utf-8")
    print(f"{SORTIE} : {len(verite)} valeurs, {n_absents} extraits choisis par le libellé")
    return 0


if __name__ == "__main__":
    sys.exit(main())
