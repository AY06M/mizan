"""Second lecteur d'images : Qwen3-VL 8B instruct, via Ollama (étape E4).

Désactivé par défaut (option --second-lecteur qwen). Appelé seulement si un
chiffre principal manque ou n'est pas confirmé après docTR, sur les mêmes pages
(voir pipeline._second_lecteur). Sans Ollama, ou sans le modèle, l'analyse se
fait avec docTR seul et le message le dit.

Consigne, réglages et résolution gelés à l'étape E3 (eval/journal.md, « Réglages
de Qwen3-VL gelés », 2026-12-22) : ce sont ceux de scripts/e3_lecteurs.py, à
l'identique (un test le vérifie).

Cache sur disque : si MIZAN_QWEN_CACHE (ou set_cache_dir) donne un dossier,
chaque page lue y est gardée en JSON, au format et sous le nom de l'étape E3
(empreinte du PDF, page, résolution) : le cache .cache/e3/qwen3-vl/ de E3 sert
tel quel. En mode « cache seul », une page absente du cache n'est pas lue.

Les lignes renvoyées par Qwen (libellé, cellules) deviennent des lignes de mots
au format du lecteur OCR de extract.py : positions fictives, un écart de
_ENTRE_CELLULES entre deux cellules, et sur une double page la moitié de chaque
mot (clé « moitie »).
"""

from __future__ import annotations

import base64
import io
import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path

from . import ocr

MODELE = "qwen3-vl:8b-instruct"
# Consigne gelée (second essai de réglage, E3).
CONSIGNE = (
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
OPTIONS = {"temperature": 0, "seed": 0, "num_ctx": 16384, "num_predict": 1024}
DPI = 200

# Positions fictives (mêmes valeurs qu'à l'étape E3).
_CHIFFRE = 5.0
_DANS_CELLULE = 2.0
_ENTRE_CELLULES = 60.0
_HAUTEUR = 10.0

_CACHE_DIR: Path | None = Path(os.environ["MIZAN_QWEN_CACHE"]) if os.environ.get("MIZAN_QWEN_CACHE") else None
_CACHE_SEUL = False
_DISPONIBLE: dict[str, str | None] = {}


class Indisponible(RuntimeError):
    """Ollama injoignable ou modèle absent : le second lecteur ne lit rien."""


def ollama_url() -> str:
    return os.environ.get("OLLAMA_HOST", "http://localhost:11434").rstrip("/")


def set_cache_dir(path: str | Path | None, cache_seul: bool = False) -> None:
    """Dossier du cache ; cache_seul : ne jamais appeler Ollama (pages absentes non lues)."""
    global _CACHE_DIR, _CACHE_SEUL
    _CACHE_DIR = Path(path) if path else None
    _CACHE_SEUL = cache_seul


def disponible() -> str | None:
    """None si Ollama répond et a le modèle ; sinon le message à afficher."""
    url = ollama_url()
    if url not in _DISPONIBLE:
        try:
            with urllib.request.urlopen(f"{url}/api/tags", timeout=3) as rep:
                noms = {m.get("name") for m in json.loads(rep.read()).get("models", [])}
            _DISPONIBLE[url] = None if MODELE in noms else (
                f"le modèle {MODELE} est absent d'Ollama ({url}) : « ollama pull {MODELE} »")
        except (urllib.error.URLError, OSError, ValueError):
            _DISPONIBLE[url] = f"Ollama ne répond pas à {url}"
    return _DISPONIBLE[url]


def _fichier_cache(pdf: Path, page: int) -> Path | None:
    if _CACHE_DIR is None:
        return None
    return _CACHE_DIR / f"{ocr._empreinte(str(pdf))}_p{page}_{DPI}dpi.json"


def lignes_reponse(brut: str) -> list[list[str | None]]:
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


def sans_libelle_repete(ligne: list[str | None]) -> list[str | None]:
    """Retire une première cellule qui répète le libellé : ce n'est pas un montant, et elle
    ne doit pas décaler les colonnes (vu chez Promopharm et HPS, étape E3)."""
    if len(ligne) < 2 or not ligne[0] or not ligne[1]:
        return ligne
    libelle, premiere = str(ligne[0]), str(ligne[1])
    if not any(c.isalpha() for c in premiere):
        return ligne
    score = max(ocr.score_libelle(premiere, libelle), ocr.score_libelle(libelle, premiere))
    return [ligne[0]] + ligne[2:] if score >= ocr.SEUIL_LIBELLE else ligne


def _mots(cellules: list[str | None], y: float, moitie: int | None) -> list[dict]:
    mots, x = [], 0.0
    for c in cellules:
        if c is not None and str(c).strip():
            for morceau in str(c).split():
                w = len(morceau) * _CHIFFRE
                mot = {"text": morceau, "x0": x, "x1": x + w, "top": y, "bottom": y + _HAUTEUR}
                if moitie is not None:
                    mot["moitie"] = moitie
                mots.append(mot)
                x += w + _DANS_CELLULE
        x += _ENTRE_CELLULES
    return mots


def rows(data: dict) -> list[list[dict]]:
    """Lignes de mots d'une page (format du cache), au format du lecteur OCR."""
    out, y = [], 0.0
    moities = data["moities"]
    for index, moitie in enumerate(moities):
        for ligne in lignes_reponse(moitie.get("brut", "")):
            mots = _mots(sans_libelle_repete(ligne), y, index if len(moities) > 1 else None)
            y += 2 * _HAUTEUR
            if mots:
                out.append(mots)
    return out


def _rendu(pdf: Path, page: int) -> list:
    import pypdfium2 as pdfium

    doc = pdfium.PdfDocument(str(pdf))
    try:
        image = doc[page - 1].render(scale=DPI / 72).to_pil().convert("RGB")
    finally:
        doc.close()
    W, H = image.size
    if W <= ocr._RAPPORT_DOUBLE_PAGE * H:
        return [image]
    return [image.crop((0, 0, W // 2, H)), image.crop((W // 2, 0, W, H))]


def _appel(image) -> dict:
    buf = io.BytesIO()
    image.save(buf, format="PNG")
    corps = {"model": MODELE, "stream": False, "format": "json", "options": OPTIONS,
             "messages": [{"role": "user", "content": CONSIGNE,
                           "images": [base64.b64encode(buf.getvalue()).decode()]}]}
    req = urllib.request.Request(f"{ollama_url()}/api/chat", data=json.dumps(corps).encode(),
                                 headers={"Content-Type": "application/json"})
    t0 = time.perf_counter()
    with urllib.request.urlopen(req, timeout=3600) as rep:
        r = json.loads(rep.read())
    brut = r.get("message", {}).get("content", "")
    return {"brut": brut, "lignes": lignes_reponse(brut),
            "secondes": round(time.perf_counter() - t0, 1),
            "ollama": {"lecture_image_s": r.get("prompt_eval_duration", 0) / 1e9,
                       "ecriture_s": r.get("eval_duration", 0) / 1e9,
                       "jetons_sortie": r.get("eval_count"), "fin": r.get("done_reason")}}


def lire_page(pdf: str | Path, page: int) -> list[list[dict]] | None:
    """Lignes de mots d'une page lue par Qwen (cache d'abord).

    None : page absente du cache en mode « cache seul ». Indisponible : Ollama ne
    répond pas ou n'a pas le modèle.
    """
    pdf = Path(pdf)
    cache = _fichier_cache(pdf, page)
    if cache is not None and cache.is_file():
        return rows(json.loads(cache.read_text(encoding="utf-8")))
    if _CACHE_SEUL:
        return None
    message = disponible()
    if message:
        raise Indisponible(message)
    t0 = time.perf_counter()
    data = {"lecteur": "qwen3-vl", "fichier": pdf.name, "page": page, "dpi": DPI,
            "moities": [_appel(im) for im in _rendu(pdf, page)]}
    data["secondes"] = round(time.perf_counter() - t0, 1)
    if cache is not None:
        cache.parent.mkdir(parents=True, exist_ok=True)
        tmp = cache.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
        tmp.replace(cache)
    return rows(data)
