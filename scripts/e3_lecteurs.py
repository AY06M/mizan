"""Étape E3 : deux lecteurs d'images candidats, à côté de docTR (rien n'est branché).

- Granite-Docling 258M via docling, dans l'environnement séparé .venv-docling
  (scripts/e3_docling_worker.py, appelé en sous-processus) ;
- Qwen3-VL 8B instruct via Ollama (API locale), consigne fixe ci-dessous.

Les pages sont rendues comme pour docTR : pypdfium2, double page coupée en
deux ; 300 DPI pour Granite-Docling, 200 DPI pour Qwen (second essai de
réglage, critère E3). Chaque lecteur renvoie des lignes de cellules ; elles sont
converties en « mots » à positions fictives pour passer par le même lecteur de
lignes que docTR (libellés approchés, zone et format des montants, découpe) :
- dans une cellule, les morceaux séparés par une espace sont collés (écart
  inférieur à la largeur d'un chiffre) ;
- d'une cellule à l'autre, l'écart est grand (plus de deux chiffres) ;
- une cellule vide ou null ne produit aucun mot, comme une case vide pour docTR.
Les lecteurs ne donnent pas de confiance : les mots n'en portent pas.

Cache : .cache/e3/<lecteur>/<empreinte>_p<page>_<dpi>dpi.json (sortie brute,
lignes, secondes ; pour Qwen, durées d'Ollama). Une page en cache n'est jamais relue.

Usage (essai sur une page) :
    python scripts/e3_lecteurs.py essai <lecteur> <fichier.pdf> <page>
"""

from __future__ import annotations

import base64
import io
import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from mizan import ocr  # noqa: E402

DPI = {"granite-docling": ocr.DPI_EXTRACTION, "qwen3-vl": 200}
CACHE = ROOT / ".cache" / "e3"
LECTEURS = ("granite-docling", "qwen3-vl")

# --- Consignes de Qwen --------------------------------------------------------------
QWEN_MODELE = "qwen3-vl:8b-instruct"
# Premier essai (Cimar p. 46, 300 DPI, 3 036 s) : abandonnée, gardée pour mémoire.
QWEN_CONSIGNE_ESSAI1 = (
    "Transcris chaque ligne de chaque tableau de cette page, de haut en bas, sans en "
    "omettre aucune. Pour chaque ligne, donne le libellé, puis les cellules dans l'ordre, "
    "de gauche à droite, exactement telles qu'elles sont écrites : chiffres, espaces, "
    "points, virgules, signes moins et parenthèses compris. Ne calcule rien, ne corrige "
    "rien, ne reformate rien. Une cellule vide vaut \"\". Une cellule illisible vaut null. "
    "Réponds uniquement par un objet JSON de la forme "
    "{\"lignes\": [{\"libelle\": \"...\", \"cellules\": [\"...\", \"...\"]}]}."
)
QWEN_OPTIONS_ESSAI1 = {"temperature": 0, "seed": 0, "num_ctx": 32768, "num_predict": 16384}
# Second essai de réglage : lignes utiles seulement, réponse courte, 200 DPI.
QWEN_CONSIGNE = (
    "Sur cette image d'une page de rapport financier, repère seulement les lignes "
    "suivantes, si elles sont présentes : total général (ou total I+II+III), résultat net "
    "de l'exercice, résultat avant impôts, impôts sur les résultats, résultat net. Pour "
    "chacune, renvoie le libellé tel qu'il est écrit, puis toutes les cellules de la ligne "
    "dans l'ordre des colonnes, de gauche à droite, exactement telles qu'elles sont "
    "écrites, signes moins et parenthèses compris. Une cellule vide vaut \"\". Une "
    "cellule illisible vaut null. Ne renvoie pas une ligne absente de l'image. Ne calcule "
    "rien, ne corrige rien. Réponds uniquement par un objet JSON de la forme "
    "{\"lignes\": [{\"libelle\": \"...\", \"cellules\": [\"...\", \"...\"]}]}."
)
QWEN_OPTIONS = {"temperature": 0, "seed": 0, "num_ctx": 16384, "num_predict": 1024}
OLLAMA = os.environ.get("OLLAMA_HOST", "http://localhost:11434")

# --- Positions fictives -----------------------------------------------------------
_CHIFFRE = 5.0       # largeur d'un caractère
_DANS_CELLULE = 2.0  # écart entre deux morceaux d'une cellule (< 1 chiffre)
_ENTRE_CELLULES = 60.0
_HAUTEUR = 10.0


def rendu(pdf: Path, page: int, dpi: int) -> list:
    """Images de la page ; une double page est coupée en deux, comme pour docTR."""
    import pypdfium2 as pdfium

    doc = pdfium.PdfDocument(str(pdf))
    try:
        image = doc[page - 1].render(scale=dpi / 72).to_pil().convert("RGB")
    finally:
        doc.close()
    W, H = image.size
    if W <= ocr._RAPPORT_DOUBLE_PAGE * H:
        return [image]
    return [image.crop((0, 0, W // 2, H)), image.crop((W // 2, 0, W, H))]


def _fichier_cache(lecteur: str, pdf: Path, page: int) -> Path:
    return CACHE / lecteur / f"{ocr._empreinte(str(pdf))}_p{page}_{DPI[lecteur]}dpi.json"


# --- Qwen3-VL ---------------------------------------------------------------------

def _qwen(image) -> dict:
    buf = io.BytesIO()
    image.save(buf, format="PNG")
    corps = {
        "model": QWEN_MODELE, "stream": False, "format": "json",
        "options": QWEN_OPTIONS,
        "messages": [{"role": "user", "content": QWEN_CONSIGNE,
                      "images": [base64.b64encode(buf.getvalue()).decode()]}],
    }
    req = urllib.request.Request(f"{OLLAMA}/api/chat", data=json.dumps(corps).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=7200) as rep:
        r = json.loads(rep.read())
    brut = r["message"]["content"]
    ns = 1e-9
    return {"brut": brut, "lignes": lignes_qwen(brut),
            "ollama": {"lecture_image_s": r.get("prompt_eval_duration", 0) * ns,
                       "jetons_entree": r.get("prompt_eval_count"),
                       "ecriture_s": r.get("eval_duration", 0) * ns,
                       "jetons_sortie": r.get("eval_count"),
                       "chargement_s": r.get("load_duration", 0) * ns,
                       "total_s": r.get("total_duration", 0) * ns,
                       "fin": r.get("done_reason")}}


def lignes_qwen(brut: str) -> list[list[str | None]]:
    """Lignes [libellé, cellule, …] d'une réponse de Qwen ; [] si le JSON est illisible."""
    try:
        data = json.loads(brut)
    except json.JSONDecodeError:
        return []
    out = []
    for ligne in data.get("lignes", []) if isinstance(data, dict) else []:
        if not isinstance(ligne, dict):
            continue
        cellules = ligne.get("cellules") or []
        out.append([ligne.get("libelle")] + [c if c is None else str(c) for c in cellules])
    return out


# --- Granite-Docling (sous-processus dans .venv-docling) -------------------------

def _docling(images: list) -> tuple[float, list[tuple[str, list[list[str | None]], float]]]:
    python = ROOT / ".venv-docling" / "Scripts" / "python.exe"
    with tempfile.TemporaryDirectory() as tmp:
        chemins = []
        for i, im in enumerate(images):
            p = Path(tmp) / f"moitie_{i}.png"
            im.save(p)
            chemins.append(str(p))
        sortie = Path(tmp) / "sortie.json"
        subprocess.run([str(python), str(ROOT / "scripts" / "e3_docling_worker.py"),
                        str(sortie), *chemins], check=True)
        data = json.loads(sortie.read_text(encoding="utf-8"))
    return data["chargement"], [(d["brut"], d["lignes"], d["secondes"]) for d in data["images"]]


# --- Lecture d'une page -------------------------------------------------------------

def _ecrire(lecteur: str, pdf: Path, page: int, moities: list[dict], extra: dict) -> dict:
    data = {"lecteur": lecteur, "fichier": pdf.name, "page": page, "dpi": DPI[lecteur],
            "moities": moities, "secondes": sum(m["secondes"] for m in moities), **extra}
    f = _fichier_cache(lecteur, pdf, page)
    f.parent.mkdir(parents=True, exist_ok=True)
    tmp = f.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(f)
    return data


def lire_lot(lecteur: str, pages: list[tuple[Path, int]]) -> dict[tuple[str, int], dict]:
    """Sorties d'un lecteur pour une liste de pages (cache disque ; une page en cache
    n'est jamais relue). « secondes » est le temps de lecture de la page ; pour
    Granite-Docling, le chargement du modèle est compté à part."""
    out, manquantes = {}, []
    for pdf, page in pages:
        f = _fichier_cache(lecteur, pdf, page)
        if f.is_file():
            out[(pdf.name, page)] = json.loads(f.read_text(encoding="utf-8"))
        else:
            manquantes.append((pdf, page))
    if not manquantes:
        return out
    if lecteur == "qwen3-vl":
        for pdf, page in manquantes:
            moities = []
            for im in rendu(pdf, page, DPI[lecteur]):
                t = time.perf_counter()
                r = _qwen(im)
                r["secondes"] = time.perf_counter() - t
                moities.append(r)
            out[(pdf.name, page)] = _ecrire(lecteur, pdf, page, moities, {})
            print(f"{lecteur} : {pdf.name} p. {page} lue en "
                  f"{out[(pdf.name, page)]['secondes']:.1f} s", flush=True)
    elif lecteur == "granite-docling":
        # Un lancement par page : chaque page est en cache dès qu'elle est lue.
        for pdf, page in manquantes:
            chargement, res = _docling(rendu(pdf, page, DPI[lecteur]))
            moities = [{"brut": b, "lignes": l, "secondes": s} for b, l, s in res]
            out[(pdf.name, page)] = _ecrire(lecteur, pdf, page, moities,
                                            {"chargement_modele_s": chargement})
            print(f"{lecteur} : {pdf.name} p. {page} lue en "
                  f"{out[(pdf.name, page)]['secondes']:.1f} s (modèle chargé en "
                  f"{chargement:.1f} s, compté à part)", flush=True)
    else:
        raise ValueError(lecteur)
    return out


def lire_page(lecteur: str, pdf: Path, page: int) -> dict:
    return lire_lot(lecteur, [(pdf, page)])[(pdf.name, page)]


def sans_veille() -> None:
    """Empêche la mise en veille de Windows tant que le processus tourne."""
    if sys.platform == "win32":
        import ctypes
        ES_CONTINUOUS, ES_SYSTEM_REQUIRED = 0x80000000, 0x00000001
        ctypes.windll.kernel32.SetThreadExecutionState(ES_CONTINUOUS | ES_SYSTEM_REQUIRED)


def mots_ligne(cellules: list[str | None], y: float) -> list[dict]:
    mots, x = [], 0.0
    for c in cellules:
        if c is not None and str(c).strip():
            for morceau in str(c).split():
                w = len(morceau) * _CHIFFRE
                mots.append({"text": morceau, "x0": x, "x1": x + w, "top": y, "bottom": y + _HAUTEUR})
                x += w + _DANS_CELLULE
        x += _ENTRE_CELLULES
    return mots


def rows(data: dict) -> list[list[dict]]:
    """Lignes de mots, au format du lecteur OCR de extract.py."""
    out, y = [], 0.0
    for moitie in data["moities"]:
        for cellules in moitie["lignes"]:
            mots = mots_ligne(cellules, y)
            y += 2 * _HAUTEUR
            if mots:
                out.append(mots)
    return out


def main(argv: list[str]) -> int:
    if len(argv) != 4 or argv[0] != "essai" or argv[1] not in LECTEURS:
        print(__doc__)
        return 2
    lecteur, pdf, page = argv[1], Path(argv[2]), int(argv[3])
    sans_veille()
    data = lire_page(lecteur, pdf, page)
    print(f"{lecteur} : {pdf.name} p. {page}, {data['secondes']:.1f} s, "
          f"{len(data['moities'])} image(s)")
    for i, m in enumerate(data["moities"]):
        print(f"--- moitié {i + 1} : {m['secondes']:.1f} s, {len(m['lignes'])} lignes ---")
        if "ollama" in m:
            print("durées Ollama :", json.dumps(m["ollama"], ensure_ascii=False))
        print(m["brut"])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
