"""Lecture d'images par Granite-Docling 258M (docling, pipeline VLM, CPU).

À lancer avec .venv-docling (environnement séparé), par scripts/e3_lecteurs.py :
    python scripts/e3_docling_worker.py SORTIE.json IMAGE.png [IMAGE.png …]

Pour chaque image : la sortie brute du modèle (DocTags), puis les lignes dans
l'ordre de lecture : une ligne par rangée de tableau (cellules de la grille),
et une ligne d'une seule cellule par texte hors tableau.
"""

from __future__ import annotations

import json
import sys
import time

from docling.datamodel import vlm_model_specs
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import VlmPipelineOptions
from docling.document_converter import DocumentConverter, ImageFormatOption
from docling.pipeline.vlm_pipeline import VlmPipeline
from docling_core.types.doc import TableItem, TextItem


def convertisseur() -> DocumentConverter:
    options = VlmPipelineOptions(vlm_options=vlm_model_specs.GRANITEDOCLING_TRANSFORMERS)
    return DocumentConverter(format_options={
        InputFormat.IMAGE: ImageFormatOption(pipeline_cls=VlmPipeline, pipeline_options=options)})


def lignes(doc) -> list[list[str | None]]:
    out = []
    for item, _ in doc.iterate_items():
        if isinstance(item, TableItem):
            for rangee in item.data.grid:
                vues, cellules = set(), []
                for c in rangee:
                    # Une cellule fusionnée apparaît dans chaque case qu'elle couvre : une fois.
                    cle = (c.start_row_offset_idx, c.start_col_offset_idx)
                    if cle in vues:
                        continue
                    vues.add(cle)
                    cellules.append(c.text)
                out.append(cellules)
        elif isinstance(item, TextItem) and item.text.strip():
            out.append([item.text])
    return out


def main(argv: list[str]) -> int:
    sortie, images = argv[0], argv[1:]
    t0 = time.perf_counter()
    conv = convertisseur()
    conv.initialize_pipeline(InputFormat.IMAGE)
    # Chargement du modèle, compté à part (une fois par lancement).
    chargement = time.perf_counter() - t0
    res = []
    for chemin in images:
        t0 = time.perf_counter()
        r = conv.convert(chemin)
        print(f"granite-docling : {chemin} lue", file=sys.stderr, flush=True)
        secondes = time.perf_counter() - t0
        brut = ""
        for p in r.pages:
            pred = getattr(getattr(p, "predictions", None), "vlm_response", None)
            if pred is not None:
                brut += pred.text
        res.append({"brut": brut or r.document.export_to_doctags(),
                    "lignes": lignes(r.document), "secondes": secondes})
    with open(sortie, "w", encoding="utf-8") as fh:
        json.dump({"chargement": chargement, "images": res}, fh, ensure_ascii=False)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
