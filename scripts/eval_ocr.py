"""Mesure des moteurs de lecture par l'image sur la vérité terrain des scans (dev).

Pour chaque page de eval/verite_terrain_scans.csv : rendu à 300 DPI avec
pypdfium2 (doubles pages de HPS coupées en deux), lecture par le moteur, puis
les mots et leurs positions passent par le lecteur par position existant :
libellés de extract.py, découpe des montants par positions.segment. Aucune
règle de lecture nouvelle. Rien n'est branché dans le pipeline.

Mesures par moteur : chiffres lus exactement, erreurs par type, erreurs
systématiques (une même valeur, présente à deux endroits, mal lue de la même
façon aux deux), temps par page. Mesure complémentaire, indépendante des
libellés : la valeur attendue est-elle écrite telle quelle sur une ligne de la
page lue ?

Usage : python scripts/eval_ocr.py doctr|tesseract [...] [--cache DOSSIER]
Écrit eval/ocr_mesures_<moteur>.csv. Ne lit que data/raw/. Avec --cache, les
mots lus par le moteur (et le temps de lecture) sont gardés dans DOSSIER.
"""

from __future__ import annotations

import csv
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import pypdfium2 as pdfium  # noqa: E402

from mizan.extract import _NET_INCOME_BILAN, _NET_INCOME_CPC, _TOTAL_LABEL, _WORD  # noqa: E402
from mizan.positions import AMBIGU, _rows, segment  # noqa: E402

DPI = 300
PT = DPI / 72  # pixels par point PDF : les mots sont ramenés en points, comme pdfplumber

# Doubles pages (HPS) : moitié de page lue pour chaque état.
DECOUPE = {
    ("HPS", 95, "bilan actif"): (0.0, 0.5),
    ("HPS", 95, "bilan passif"): (0.5, 1.0),
    ("HPS", 96, "CPC"): (0.0, 0.5),
}

LIBELLES = {
    ("bilan actif", "total général"): _TOTAL_LABEL,
    ("bilan passif", "total général"): _TOTAL_LABEL,
    ("bilan passif", "résultat net de l'exercice"): _NET_INCOME_BILAN,
    ("CPC", "résultat net"): _NET_INCOME_CPC,
}


# --- Moteurs : image PIL -> mots {text, x0, x1, top, bottom} en pixels ---------

class Doctr:
    nom = "doctr"

    def __init__(self):
        from doctr.models import ocr_predictor
        self.model = ocr_predictor(pretrained=True)

    def mots(self, image):
        import numpy as np
        page = self.model([np.array(image.convert("RGB"))]).pages[0]
        w, h = image.size
        out = []
        for block in page.blocks:
            for line in block.lines:
                for word in line.words:
                    (x0, y0), (x1, y1) = word.geometry
                    out.append({"text": word.value, "x0": x0 * w, "x1": x1 * w,
                                "top": y0 * h, "bottom": y1 * h})
        return out


class Tesseract:
    nom = "tesseract"

    def __init__(self):
        self.exe = shutil.which("tesseract") or r"C:\Program Files\Tesseract-OCR\tesseract.exe"
        if not Path(self.exe).is_file():
            raise SystemExit("Tesseract introuvable.")

    def mots(self, image):
        with tempfile.TemporaryDirectory() as tmp:
            png = Path(tmp) / "page.png"
            image.save(png)
            tsv = subprocess.run([self.exe, str(png), "stdout", "-l", "fra", "tsv"],
                                 capture_output=True, text=True, encoding="utf-8", check=True).stdout
        out = []
        for r in csv.DictReader(tsv.splitlines(), delimiter="\t", quoting=csv.QUOTE_NONE):
            text = (r.get("text") or "").strip()
            if r.get("level") == "5" and text:
                x, y, w, h = (int(r[k]) for k in ("left", "top", "width", "height"))
                out.append({"text": text, "x0": x, "x1": x + w, "top": y, "bottom": y + h})
        return out


MOTEURS = {"doctr": Doctr, "tesseract": Tesseract}


# --- Lecture d'une ligne par le lecteur existant ----------------------------------

def en_points(mots):
    return [{**m, "x0": m["x0"] / PT, "x1": m["x1"] / PT, "top": m["top"] / PT,
             "bottom": m["bottom"] / PT} for m in mots]


def lire_ligne(rows, libelle) -> tuple[str, list[float] | None, str]:
    """(statut, montants, texte de la ligne) pour la première ligne portant ce libellé."""
    for row in rows:
        text, starts = "", []
        for w in row:
            starts.append(len(text) + (1 if text else 0))
            text = f"{text} {w['text']}" if text else w["text"]
        m = libelle.search(text)
        if not m:
            continue
        zone = []
        for w, start in zip(row, starts):
            if start < m.end():
                continue
            if _WORD.search(w["text"]):
                break
            zone.append(w)
        amounts = segment(zone)
        if amounts == AMBIGU:
            return "séparation ambiguë", None, text
        if not amounts:
            return "aucun montant après le libellé", None, text
        return "lu", [a.value for a in amounts], text
    return "libellé non trouvé", None, ""


def format_fr(v: Decimal) -> str:
    sign = "-" if v < 0 else ""
    q = abs(v)
    ent, _, dec = f"{q:f}".partition(".")
    groups = []
    while ent:
        groups.insert(0, ent[-3:])
        ent = ent[:-3]
    return sign + " ".join(groups) + ("," + dec if dec else "")


def ecrit(rows, cible: str) -> bool:
    """Vrai si une suite de mots contigus d'une ligne, collés, donne exactement cible."""
    for row in rows:
        texts = [w["text"] for w in row]
        for i in range(len(texts)):
            acc = ""
            for t in texts[i:i + 6]:
                acc += t
                if acc == cible:
                    return True
                if len(acc) >= len(cible):
                    break
    return False


def chiffres(x) -> str:
    return re.sub(r"\D", "", f"{abs(Decimal(str(x))):.2f}")


def classer(attendu: Decimal, lus: list[float] | None, idx: int | None) -> str:
    """Type d'erreur pour une valeur attendue, lue (ou non) à la position idx."""
    if not lus:  # ligne non trouvée, ambiguë, ou zone des montants vide
        return "non lu"
    vals = [Decimal(str(round(x, 2))) for x in lus]
    if idx is not None and 0 <= idx < len(vals):
        lu = vals[idx]
        if lu == attendu:
            return "exact"
        if lu == -attendu:
            return "signe"
        a, b = chiffres(attendu), chiffres(lu)
        if len(a) == len(b) and sum(x != y for x, y in zip(a, b)) <= 2:
            return "chiffre substitué"
    if attendu in vals:
        return "colonne"
    a = chiffres(attendu)
    for v in vals:
        b = chiffres(v)
        if (a in b and len(b) > len(a)) or (b in a and len(b) < len(a)):
            return "espace de milliers"
    if any(len(chiffres(v)) == len(a) and sum(x != y for x, y in zip(a, chiffres(v))) <= 2
           for v in vals):
        return "chiffre substitué"
    return "autre"


def main() -> None:
    args = sys.argv[1:]
    cache_dir = None
    if "--cache" in args:
        i = args.index("--cache")
        cache_dir = Path(args[i + 1])
        cache_dir.mkdir(parents=True, exist_ok=True)
        del args[i:i + 2]
    noms = args or ["doctr"]
    with open(ROOT / "eval" / "verite_terrain_scans.csv", encoding="utf-8") as fh:
        verite = list(csv.DictReader(fh))
    with open(ROOT / "data" / "sources.csv", encoding="utf-8-sig") as fh:
        fichiers = {r["societe"]: r["fichier"] for r in csv.DictReader(fh) if r["jeu"] == "dev"}

    # Valeurs attendues par ligne, dans l'ordre des colonnes.
    lignes: dict[tuple, list[dict]] = defaultdict(list)
    for v in verite:
        lignes[(v["societe"], int(v["page"]), v["etat"], v["ligne"])].append(v)

    for nom in noms:
        moteur = None
        cache, temps, sorties = {}, {}, []
        for (societe, page, etat, ligne), attendus in lignes.items():
            cle = (societe, page, etat)
            gauche, droite = DECOUPE.get(cle, (0.0, 1.0))
            img_cle = (societe, page, gauche, droite)
            if img_cle not in cache:
                doc = pdfium.PdfDocument(str(ROOT / "data" / "raw" / fichiers[societe]))
                image = doc[page - 1].render(scale=PT).to_pil()
                doc.close()
                W, H = image.size
                image = image.crop((int(gauche * W), 0, int(droite * W), H))
                fichier = cache_dir / f"{nom}_{societe}_{page}_{gauche}_{droite}.json" if cache_dir else None
                if fichier and fichier.is_file():
                    data = json.loads(fichier.read_text(encoding="utf-8"))
                else:
                    moteur = moteur or MOTEURS[nom]()
                    t = time.perf_counter()
                    data = {"mots": moteur.mots(image), "temps": None}
                    data["temps"] = time.perf_counter() - t
                    if fichier:
                        fichier.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
                temps[img_cle] = data["temps"]
                cache[img_cle] = _rows(en_points(data["mots"]))
            rows = cache[img_cle]
            statut, lus, texte = lire_ligne(rows, LIBELLES[(etat, ligne)])
            # Colonnes : les montants attendus sont les derniers de la ligne
            # (les colonnes (1) et (2) du CPC peuvent être vides).
            n = len(attendus)
            for i, v in enumerate(attendus):
                attendu = Decimal(v["valeur"])
                idx = None if lus is None else len(lus) - n + i
                type_ = classer(attendu, lus, idx)
                present = ecrit(rows, format_fr(attendu).replace(" ", ""))
                sorties.append({
                    "moteur": nom, "societe": societe, "page": page, "etat": etat, "ligne": ligne,
                    "colonne": v["colonne"], "attendu": v["valeur"],
                    "lu": "" if lus is None or idx is None or not (0 <= idx < len(lus)) else lus[idx],
                    "resultat": type_, "lecture_ligne": statut,
                    "ecrit_sur_la_page": int(present), "texte_ligne": texte[:160],
                })

        # Erreurs systématiques : une même valeur attendue à deux endroits, lue
        # fausse et identique aux deux.
        par_valeur = defaultdict(list)
        for s in sorties:
            par_valeur[(s["societe"], s["attendu"])].append(s)
        systematiques = [
            k for k, ss in par_valeur.items()
            if len(ss) >= 2 and all(s["resultat"] != "exact" and s["lu"] != "" for s in ss)
            and len({s["lu"] for s in ss}) == 1
        ]

        out = ROOT / "eval" / f"ocr_mesures_{nom}.csv"
        with open(out, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(sorties[0]))
            w.writeheader()
            w.writerows(sorties)

        total = len(sorties)
        exacts = sum(s["resultat"] == "exact" for s in sorties)
        ecrits = sum(s["ecrit_sur_la_page"] for s in sorties)
        print(f"\n=== {nom} ===")
        print(f"chiffres exacts (lecteur par position) : {exacts}/{total}")
        print(f"valeur écrite sur une ligne de la page (espaces ignorés) : {ecrits}/{total}")
        print("résultats :", dict(Counter(s["resultat"] for s in sorties)))
        print("lecture des lignes :", dict(Counter(s["lecture_ligne"] for s in sorties)))
        print("erreurs systématiques :", systematiques or "aucune")
        par_page = sorted(temps.items(), key=lambda kv: kv[0])
        print(f"temps par page : moyenne {sum(temps.values()) / len(temps):.1f} s, "
              f"max {max(temps.values()):.1f} s ({len(temps)} images)")
        for k, t in par_page:
            print(f"   {k[0]} p. {k[1]} [{k[2]:.1f}-{k[3]:.1f}] : {t:.1f} s")
        print(f"détail : {out}")


if __name__ == "__main__":
    main()
