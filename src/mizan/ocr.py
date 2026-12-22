"""Lecture par l'image des pages scannées, avec docTR (extra optionnel [ocr]).

Choix du moteur : étape E1 (eval/journal.md). docTR n'est importé qu'à l'usage ;
sans l'extra, ocr_available() est faux et les pages scannées restent signalées
« états scannés : lecture par l'image nécessaire ».

Chaque mot lu garde sa position, ramenée en points PDF comme pour pdfplumber,
et la confiance donnée par docTR. Les lignes sont formées par recouvrement
vertical des mots. Une page plus large que haute (double page) est coupée en
deux moitiés, lues séparément : les lignes de la moitié gauche précèdent
celles de la moitié droite, et chaque mot garde sa moitié (clé « moitie », 0 à
gauche, 1 à droite).

Libellés (texte OCR seulement) : comparaison approximative, après la table des
confusions classiques de l'OCR, avec un seuil fixé avant la mesure (journal,
étape E2).

Cache sur disque : si la variable d'environnement MIZAN_OCR_CACHE (ou
set_cache_dir) donne un dossier, chaque page lue y est gardée en JSON, sous
l'empreinte SHA-256 du PDF, le numéro de page et la résolution, avec le temps
de lecture. Une page déjà lue n'est jamais relue.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import time
import unicodedata
from difflib import SequenceMatcher
from pathlib import Path

LECTURE_OCR = "ocr-doctr"

DPI_REPERAGE = 150
DPI_EXTRACTION = 300

# Seuil de la comparaison approximative des libellés (fixé avant la mesure).
SEUIL_LIBELLE = 0.85

# Confusions classiques de l'OCR, appliquées des deux côtés de la comparaison.
_CONFUSIONS = str.maketrans({"1": "I", "L": "I", "|": "I", "0": "O", "5": "S", "8": "B"})

# Une double page est plus large que haute.
_RAPPORT_DOUBLE_PAGE = 1.2

_MODELE = None
_CACHE: dict[tuple[str, int, int], list[list[dict]]] = {}
_CACHE_DIR: Path | None = Path(os.environ["MIZAN_OCR_CACHE"]) if os.environ.get("MIZAN_OCR_CACHE") else None
_EMPREINTES: dict[str, str] = {}
TEMPS: dict[tuple[str, int, int], float] = {}  # secondes de lecture par page (cache disque compris)


def set_cache_dir(path: str | Path | None) -> None:
    global _CACHE_DIR
    _CACHE_DIR = Path(path) if path else None


def _empreinte(pdf_path: str) -> str:
    if pdf_path not in _EMPREINTES:
        _EMPREINTES[pdf_path] = hashlib.sha256(Path(pdf_path).read_bytes()).hexdigest()[:16]
    return _EMPREINTES[pdf_path]


def _cache_file(pdf_path: str, page: int, dpi: int) -> Path | None:
    if _CACHE_DIR is None:
        return None
    return _CACHE_DIR / f"{_empreinte(pdf_path)}_p{page}_{dpi}dpi.json"


def ocr_available() -> bool:
    try:
        import doctr  # noqa: F401
        import torch  # noqa: F401
    except ImportError:
        return False
    return True


def _modele():
    global _MODELE
    if _MODELE is None:
        from doctr.models import ocr_predictor
        _MODELE = ocr_predictor(pretrained=True)
    return _MODELE


def _centre(w: dict) -> float:
    return (w["top"] + w["bottom"]) / 2


def rows_from_words(words: list[dict]) -> list[list[dict]]:
    """Regroupe les mots en lignes, d'après la distance de leur centre au centre de la ligne.

    Un mot rejoint la ligne dont le centre est le plus proche du sien, si l'écart
    ne dépasse pas la moitié de la hauteur médiane des mots de la page ; sinon il
    ouvre une ligne. Le centre d'une ligne est celui de son premier mot et ne
    bouge pas : un mot haut (lettre d'un intitulé vertical de marge, Stroc,
    Dari Couspate) ne fait plus grandir la ligne jusqu'à absorber la suivante.
    """
    if not words:
        return []
    heights = sorted(w["bottom"] - w["top"] for w in words)
    tolerance = heights[len(heights) // 2] / 2
    rows: list[tuple[float, list[dict]]] = []
    for w in sorted(words, key=_centre):
        c = _centre(w)
        best = min(rows, key=lambda r: abs(r[0] - c), default=None)
        if best is not None and abs(best[0] - c) <= tolerance:
            best[1].append(w)
        else:
            rows.append((c, [w]))
    rows.sort(key=lambda r: r[0])
    return [sorted(r, key=lambda w: w["x0"]) for _, r in rows]


def _regroupe(rows: list[list[dict]], milieu: float | None) -> list[list[dict]]:
    """Refait les lignes à partir des mots ; une double page garde ses deux moitiés à part."""
    words = [w for row in rows for w in row]
    if milieu is None:
        return rows_from_words(words)
    gauche = [{**w, "moitie": 0} for w in words if (w["x0"] + w["x1"]) / 2 < milieu]
    droite = [{**w, "moitie": 1} for w in words if (w["x0"] + w["x1"]) / 2 >= milieu]
    return rows_from_words(gauche) + rows_from_words(droite)


def _milieu(pdf_path: str | Path, page: int) -> float | None:
    """Abscisse du milieu d'une double page (plus large que haute), en points ; sinon None."""
    import pypdfium2 as pdfium

    doc = pdfium.PdfDocument(str(pdf_path))
    try:
        largeur, hauteur = doc[page - 1].get_size()
    finally:
        doc.close()
    return largeur / 2 if largeur > _RAPPORT_DOUBLE_PAGE * hauteur else None


def row_text(row: list[dict]) -> str:
    return " ".join(w["text"] for w in row)


def read_page(pdf_path: str | Path, page: int, dpi: int) -> list[list[dict]]:
    """Lignes de mots d'une page lue par docTR (mémorisé par fichier, page et résolution)."""
    key = (str(pdf_path), page, dpi)
    if key in _CACHE:
        return _CACHE[key]
    cached = _cache_file(str(pdf_path), page, dpi)
    if cached is not None and cached.is_file():
        # Le cache garde les mots lus ; les lignes sont refaites au chargement.
        data = json.loads(cached.read_text(encoding="utf-8"))
        _CACHE[key] = _regroupe(data["rows"], _milieu(pdf_path, page))
        TEMPS[key] = data.get("secondes")
        return _CACHE[key]
    t0 = time.perf_counter()
    import numpy as np
    import pypdfium2 as pdfium

    doc = pdfium.PdfDocument(str(pdf_path))
    try:
        image = doc[page - 1].render(scale=dpi / 72).to_pil().convert("RGB")
    finally:
        doc.close()
    W, H = image.size
    halves = [(0, W)] if W <= _RAPPORT_DOUBLE_PAGE * H else [(0, W // 2), (W // 2, W)]
    scale = dpi / 72
    rows: list[list[dict]] = []
    for index, (x_start, x_end) in enumerate(halves):
        part = image.crop((x_start, 0, x_end, H))
        result = _modele()([np.array(part)]).pages[0]
        w, h = part.size
        words = []
        for block in result.blocks:
            for line in block.lines:
                for word in line.words:
                    (x0, y0), (x1, y1) = word.geometry
                    words.append({
                        "text": word.value,
                        "x0": (x_start + x0 * w) / scale, "x1": (x_start + x1 * w) / scale,
                        "top": y0 * h / scale, "bottom": y1 * h / scale,
                        "confiance": float(word.confidence),
                    })
                    if len(halves) > 1:
                        words[-1]["moitie"] = index
        rows.extend(rows_from_words(words))
    _CACHE[key] = rows
    TEMPS[key] = round(time.perf_counter() - t0, 2)
    if cached is not None:
        store(pdf_path, page, dpi, rows, TEMPS[key])
    return rows


def store(pdf_path: str | Path, page: int, dpi: int, rows: list[list[dict]],
          secondes: float | None) -> None:
    """Écrit une page lue dans le cache disque (écriture atomique)."""
    target = _cache_file(str(pdf_path), page, dpi)
    if target is None:
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_suffix(".tmp")
    tmp.write_text(json.dumps({"fichier": Path(pdf_path).name, "page": page, "dpi": dpi,
                               "secondes": secondes, "rows": rows}, ensure_ascii=False),
                   encoding="utf-8")
    tmp.replace(target)


def page_text(rows: list[list[dict]]) -> str:
    return "\n".join(row_text(r) for r in rows)


# --- Libellés -------------------------------------------------------------------

def normalise_libelle(text: str) -> str:
    """Majuscules, sans accents, ponctuation en espaces, table des confusions de l'OCR."""
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().upper()
    text = text.translate(_CONFUSIONS)
    return " ".join(re.sub(r"[^A-Z0-9]+", " ", text).split())


def score_libelle(lu: str, reference: str) -> float:
    """Meilleure similarité entre la référence et une fenêtre de mots contigus du libellé lu."""
    mots = normalise_libelle(lu).split()
    ref = normalise_libelle(reference)
    n = len(ref.split())
    best = 0.0
    for size in (n - 1, n, n + 1):
        if size < 1:
            continue
        for i in range(max(1, len(mots) - size + 1)):
            window = " ".join(mots[i:i + size])
            if window:
                best = max(best, SequenceMatcher(None, window, ref).ratio())
    return best


def classe_libelle(lu: str, references: dict[str, str]) -> str | None:
    """Clé du libellé de référence de meilleur score, s'il atteint SEUIL_LIBELLE."""
    if not lu.strip():
        return None
    scores = {k: score_libelle(lu, ref) for k, ref in references.items()}
    key = max(scores, key=scores.get)
    return key if scores[key] >= SEUIL_LIBELLE else None
