"""Mesure de la lecture OCR branchée dans le pipeline (étape E2), sur les 5 scans du dev.

Pour chaque rapport scanné de eval/verite_terrain_scans.csv :
- repérage sur le texte OCR à 150 DPI : rang, parmi les pages candidates, des
  pages de référence (actif, passif, CPC) pour le classifieur ;
- analyse complète dans les deux modes de repérage ; chiffres lus par OCR
  comparés à la vérité terrain ; résultat des contrôles ; temps par rapport ;
- alerte en premier : tout contrôle « OK » qui porte sur un chiffre faux.

Usage : python scripts/eval_ocr_pipeline.py [rapport ...]
Les pages lues sont gardées dans .cache/ocr/ (ignoré par git) : une page n'est
jamais relue. Temps par rapport = temps de lecture OCR des pages lues (noté dans
le cache, même pour une page lue lors d'un lancement précédent) + temps du
pipeline hors OCR. Le tableau est réécrit après chaque rapport. Ne lit que data/raw/.
"""

from __future__ import annotations

import csv
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from mizan import ocr  # noqa: E402
from mizan.checks import OK  # noqa: E402
from mizan.extract import LECTURE_OCR  # noqa: E402
from mizan.page_classifier import ETATS, PageClassifier  # noqa: E402
from mizan.pipeline import (REPERAGE_CLASSIFIEUR, REPERAGE_REGLES, SEUIL_SCAN,  # noqa: E402
                            _eligible, analyse_report, identify)
from mizan.pdftext import read_pages  # noqa: E402

RAW = ROOT / "data" / "raw"
VERITE = ROOT / "eval" / "verite_terrain_scans.csv"
SORTIE = ROOT / "eval" / "ocr_pipeline_mesures.csv"

# (état, ligne, colonne) de la vérité terrain -> (chiffre du pipeline, colonne)
_CHAMPS = {
    ("bilan actif", "total général", "net N"): ("total_actif", "n"),
    ("bilan actif", "total général", "net N-1"): ("total_actif", "n1"),
    ("bilan passif", "total général", "N"): ("total_passif", "n"),
    ("bilan passif", "total général", "N-1"): ("total_passif", "n1"),
    ("bilan passif", "résultat net de l'exercice", "N"): ("resultat_net_bilan", "n"),
    ("bilan passif", "résultat net de l'exercice", "N-1"): ("resultat_net_bilan", "n1"),
    ("CPC", "résultat net", "N (3)"): ("resultat_net_cpc", "n"),
    ("CPC", "résultat net", "N-1 (4)"): ("resultat_net_cpc", "n1"),
}
# Chiffres sur lesquels porte chaque contrôle principal.
_PORTEE = {
    "actif = passif": [("total_actif", "n"), ("total_passif", "n")],
    "actif N-1 = passif N-1": [("total_actif", "n1"), ("total_passif", "n1")],
    "résultat net bilan = CPC": [("resultat_net_bilan", "n"), ("resultat_net_cpc", "n")],
    "résultat net N-1 : bilan = CPC": [("resultat_net_bilan", "n1"), ("resultat_net_cpc", "n1")],
}
_REF_ETAT = {"bilan actif": "actif", "bilan passif": "passif", "CPC": "cpc"}


def verite() -> dict[tuple[str, int], dict]:
    out: dict[tuple[str, int], dict] = defaultdict(lambda: {"valeurs": {}, "pages": {}})
    with open(VERITE, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            key = (r["societe"], int(r["annee"]))
            out[key]["pages"].setdefault(_REF_ETAT[r["etat"]], int(r["page"]))
            champ = _CHAMPS.get((r["etat"], r["ligne"], r["colonne"]))
            if champ:
                out[key]["valeurs"][champ] = float(r["valeur"])
    return out


def fichier(societe: str, annee: int) -> Path:
    for pdf in sorted(RAW.glob("*.pdf")):
        if identify(pdf)[:2] == (societe, annee):
            return pdf
    raise FileNotFoundError(f"{societe} {annee}")


def rangs_reperage(pdf: Path, refs: dict[str, int], model) -> dict[str, tuple[int | None, float | None]]:
    """Rang et probabilité de la page de référence de chaque état, sur le texte OCR à 150 DPI."""
    pages = read_pages(pdf)
    texts = [ocr.page_text(ocr.read_page(pdf, i + 1, ocr.DPI_REPERAGE))
             if len(t.strip()) < SEUIL_SCAN else t for i, t in enumerate(pages)]
    eligible = [i + 1 for i, t in enumerate(texts) if _eligible(t)]
    proba = model.scores([texts[p - 1] for p in eligible])
    out = {}
    for etat, page in refs.items():
        ordre = sorted(zip(eligible, proba[etat]), key=lambda t: -t[1])
        rang = next(((i + 1, x) for i, (p, x) in enumerate(ordre) if p == page), (None, None))
        out[etat] = rang
    return out


def ecrire(rows: list[dict]) -> None:
    champs = list(dict.fromkeys(k for r in rows for k in r))
    with open(SORTIE, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=champs)
        w.writeheader()
        w.writerows(rows)


def temps_ocr(pdf: Path) -> tuple[float | None, int, int]:
    """(secondes de lecture OCR des pages lues de ce PDF, pages lues, pages sans temps noté)."""
    t = [v for (f, _, _), v in ocr.TEMPS.items() if f == str(pdf)]
    inconnus = sum(v is None for v in t)
    return round(sum(v for v in t if v is not None), 1), len(t), inconnus


def main(argv: list[str]) -> int:
    ocr.set_cache_dir(ROOT / ".cache" / "ocr")
    lire = ocr.read_page

    def read_page_suivi(pdf_path, page, dpi):  # avancement page par page, dans le log
        neuf = (str(pdf_path), page, dpi) not in ocr.TEMPS
        rows = lire(pdf_path, page, dpi)
        if neuf and ocr.TEMPS.get((str(pdf_path), page, dpi)) is not None:
            print(f"  OCR {Path(pdf_path).name} p. {page} à {dpi} DPI : "
                  f"{ocr.TEMPS[(str(pdf_path), page, dpi)]} s", flush=True)
        return rows

    ocr.read_page = read_page_suivi
    assert ocr.ocr_available(), "docTR absent : installer l'extra [ocr]"
    model = PageClassifier.load()
    rows, alertes = [], []
    for (societe, annee), vt in verite().items():
        if argv and societe not in argv:
            continue
        pdf = fichier(societe, annee)
        for mode in (REPERAGE_CLASSIFIEUR, REPERAGE_REGLES):
            t0 = time.perf_counter()
            r = analyse_report(pdf, reperage=mode, classifier=model)
            duree = time.perf_counter() - t0
            t_ocr, n_pages, sans_temps = temps_ocr(pdf)
            f = r.figures
            exacts = lus_ocr = 0
            faux: set[tuple[str, str]] = set()
            detail = []
            for (champ, col), attendu in vt["valeurs"].items():
                v = getattr(f, champ)
                lu = getattr(v, col) if v is not None else None
                ok = lu is not None and abs(lu - attendu) < 0.005
                if v is not None and v.lecture == LECTURE_OCR:
                    lus_ocr += 1
                exacts += ok
                if lu is not None and not ok:
                    faux.add((champ, col))
                detail.append(f"{champ}.{col}={'exact' if ok else ('absent' if lu is None else f'faux ({lu:.2f})')}"
                              + (f" [conf {v.confiance}]" if v is not None and v.confiance is not None else ""))
            controles = {c.name: c for c in r.checks}
            for nom, portee in _PORTEE.items():
                c = controles.get(nom)
                if c is not None and c.status == OK and any(p in faux for p in portee):
                    alertes.append(f"{societe} {annee} [{mode}] : « {nom} » OK sur un chiffre faux "
                                   f"({c.detail})")
            row = {
                "societe": societe, "annee": annee, "mode": mode,
                "temps_pipeline_s": round(duree, 1),
                "temps_ocr_pages_s": t_ocr, "pages_ocr_lues": n_pages,
                "pages_sans_temps_note": sans_temps,
                "statut": r.statut, "methode": r.methode,
                "pages_ocr": " ; ".join(map(str, r.reperage.ocr_pages)) if r.reperage else "",
                "attendus": len(vt["valeurs"]), "exacts": exacts, "lus_par_ocr": lus_ocr,
                "faux": len(faux),
                "confirmation": " ; ".join(f"{k}={'oui' if v else 'non'}"
                                           for k, v in f.ocr_confirmation.items()),
                "detail": " | ".join(detail),
            }
            for c in r.checks:
                row[f"controle: {c.name}"] = c.status
                row[f"detail: {c.name}"] = c.detail
            if mode == REPERAGE_CLASSIFIEUR:
                rangs = rangs_reperage(pdf, vt["pages"], model)
                for etat in ETATS:
                    rang, p = rangs.get(etat, (None, None))
                    row[f"rang_{etat}"] = rang
                    row[f"proba_{etat}"] = None if p is None else round(p, 4)
            rows.append(row)
            ecrire(rows)
            print(f"{societe} {annee} [{mode}] pipeline {duree:.0f} s, OCR des pages {t_ocr} s "
                  f"({n_pages} pages, {sans_temps} sans temps noté) : {exacts}/{len(vt['valeurs'])} exacts, "
                  f"{len(faux)} faux ; " + " ; ".join(f"{c.name}={c.status}" for c in r.checks),
                  flush=True)
    print("\nALERTES (OK sur un chiffre faux) :", *(alertes or ["aucune"]), sep="\n- ")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
