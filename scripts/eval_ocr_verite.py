"""Chiffres exacts de docTR sur la vérité terrain, avec le lecteur OCR du pipeline.

Pour chaque ligne de eval/verite_terrain_scans.csv : la page est lue par docTR à
300 DPI (cache .cache/ocr/, une page n'est jamais relue), puis par le lecteur
OCR de extract.py (lignes de ocr.rows_from_words, libellés approchés, zone et
format des montants). Les valeurs attendues sont les derniers montants de la
première ligne qui reçoit le bon libellé (les colonnes (1) et (2) du CPC
peuvent être vides), sauf au passif où, comme dans le pipeline, N et N-1 sont
les deux premiers montants de la ligne. Toutes les pages sont lues par l'image, même celles qui
ont du texte (Addoha), pour mesurer docTR seul.

Deux mesures :
- « lus » : ce que le lecteur OCR lit sur la ligne (exacts, faux) ;
- « retenus » : ce que le pipeline garde (mode par défaut, après la mise à part
  des chiffres non confirmés), pour les valeurs qui sont des chiffres de sortie
  (totaux, résultats nets N et N-1) : exacts, faux. Attendu : 0 retenu faux.

Usage : python scripts/eval_ocr_verite.py [SORTIE.csv]
"""

from __future__ import annotations

import csv
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from mizan import ocr  # noqa: E402
from mizan.extract import _OCR_BILAN, _OCR_CPC, _ocr_line  # noqa: E402
from mizan.pipeline import analyse_report, identify  # noqa: E402

# (état, ligne, colonne) -> (chiffre retenu, attribut)
_RETENUS = {
    ("bilan actif", "total général", "net N"): ("total_actif", "n"),
    ("bilan actif", "total général", "net N-1"): ("total_actif", "n1"),
    ("bilan passif", "total général", "N"): ("total_passif", "n"),
    ("bilan passif", "total général", "N-1"): ("total_passif", "n1"),
    ("bilan passif", "résultat net de l'exercice", "N"): ("resultat_net_bilan", "n"),
    ("bilan passif", "résultat net de l'exercice", "N-1"): ("resultat_net_bilan", "n1"),
    ("CPC", "résultat net", "N (3)"): ("resultat_net_cpc", "n"),
    ("CPC", "résultat net", "N-1 (4)"): ("resultat_net_cpc", "n1"),
}

# (état, ligne) -> (références, clés acceptées)
_CLES = {
    ("bilan actif", "total général"): (_OCR_BILAN, {"total", "total_actif"}),
    ("bilan passif", "total général"): (_OCR_BILAN, {"total", "total_passif"}),
    ("bilan passif", "résultat net de l'exercice"): (_OCR_BILAN, {"rn"}),
    ("CPC", "résultat net"): (_OCR_CPC, {"rn"}),
}


def lire(rows, refs, cles):
    """(statut, montants) de la première ligne qui reçoit l'une des clés."""
    for row in rows:
        found = _ocr_line(row, refs)
        if found is None or found[0] not in cles:
            continue
        amounts = found[1]
        if amounts is None:
            return "format invalide ou séparation ambiguë", None
        return "lu", [a.value for a in amounts]
    return "libellé non reconnu", None


def main(argv: list[str]) -> int:
    sortie = Path(argv[0]) if argv else None
    ocr.set_cache_dir(ROOT / ".cache" / "ocr")
    pdfs = {identify(p)[:2]: p for p in sorted((ROOT / "data" / "raw").glob("*.pdf"))}
    with open(ROOT / "eval" / "verite_terrain_scans.csv", encoding="utf-8") as fh:
        verite = list(csv.DictReader(fh))
    lignes = defaultdict(list)
    for v in verite:
        lignes[(v["societe"], int(v["annee"]), int(v["page"]), v["etat"], v["ligne"])].append(v)
    out, analyses = [], {}
    for (societe, annee, page, etat, ligne), attendus in lignes.items():
        if (societe, annee) not in analyses:
            analyses[(societe, annee)] = analyse_report(pdfs[(societe, annee)]).figures
        fig = analyses[(societe, annee)]
        rows = ocr.read_page(pdfs[(societe, annee)], page, ocr.DPI_EXTRACTION)
        refs, cles = _CLES[(etat, ligne)]
        statut, lus = lire(rows, refs, cles)
        n = len(attendus)
        # Même convention que le pipeline : au passif (total, résultat net), N et N-1
        # sont les deux premiers montants ; ailleurs (actif, CPC), les derniers.
        premiers = etat == "bilan passif"
        for i, v in enumerate(attendus):
            idx = None if lus is None else (i if premiers else len(lus) - n + i)
            lu = None if lus is None or idx is None or not 0 <= idx < len(lus) else lus[idx]
            exact = lu is not None and Decimal(str(round(lu, 2))) == Decimal(v["valeur"])
            cible = _RETENUS.get((etat, ligne, v["colonne"]))
            val = getattr(fig, cible[0]) if cible else None
            retenu = getattr(val, cible[1]) if val is not None else None
            r_exact = retenu is not None and Decimal(str(round(retenu, 2))) == Decimal(v["valeur"])
            out.append({"societe": societe, "page": page, "etat": etat, "ligne": ligne,
                        "colonne": v["colonne"], "attendu": v["valeur"],
                        "lu": "" if lu is None else lu, "exact": int(exact),
                        "faux": int(lu is not None and not exact), "lecture_ligne": statut,
                        "chiffre_de_sortie": int(cible is not None),
                        "retenu": "" if retenu is None else retenu,
                        "lecture_retenue": val.lecture if val is not None and retenu is not None else "",
                        "retenu_exact": int(r_exact),
                        "retenu_faux": int(retenu is not None and not r_exact)})
    total = len(out)
    sortie_n = sum(o["chiffre_de_sortie"] for o in out)
    print(f"lus exacts : {sum(o['exact'] for o in out)}/{total} ; lus faux : {sum(o['faux'] for o in out)}")
    print(f"retenus exacts : {sum(o['retenu_exact'] for o in out)}/{sortie_n} ; "
          f"retenus faux : {sum(o['retenu_faux'] for o in out)} "
          f"(chiffres de sortie ; dont lus par OCR : "
          f"{sum(o['retenu_exact'] for o in out if o['lecture_retenue'] == 'ocr-doctr')} exacts)")
    par = defaultdict(lambda: [0, 0])
    for o in out:
        par[o["societe"]][0] += o["exact"]
        par[o["societe"]][1] += 1
    print(" ; ".join(f"{s} {e}/{t}" for s, (e, t) in par.items()))
    print("lecture des lignes :", dict(Counter(o["lecture_ligne"] for o in out)))
    if sortie:
        with open(sortie, "w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(out[0]))
            w.writeheader()
            w.writerows(out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
