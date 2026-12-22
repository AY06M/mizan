"""Étape E3 : mesure d'un lecteur d'images sur la vérité terrain (dev seulement).

    python scripts/eval_e3.py <doctr|granite-docling|qwen3-vl> SORTIE.csv

Pages : les 21 pages que le pipeline lit à 300 DPI pour les 7 rapports scannés,
plus Addoha p. 25-27 (hors décision), les mêmes pour tous les lecteurs. Le
repérage reste celui de docTR à 150 DPI (cache .cache/ocr/), commun aux trois
lecteurs : seule la lecture d'extraction (300 DPI dans le pipeline) change de
lecteur. Rien n'est branché dans le pipeline : la lecture est remplacée le temps
du script.

Pour chaque valeur de eval/verite_terrain_scans.csv :
- « avant format » : ligne au bon libellé, montants découpés sans le contrôle de
  format (juste, faux ou absent) ;
- « lu » : même ligne avec le contrôle de format, comme pour docTR (exact, faux,
  absent) ; « faux » est alors une valeur fausse qui passe le format ;
- « présente sur la page » (diagnostic) : les chiffres et le signe de la valeur se
  trouvent sur une ligne de la page, quels que soient le libellé, la découpe et
  le format (une suite de mots voisins) ;
- « retenu » : ce que le pipeline garde après les sécurités, pour les chiffres de
  sortie (exact, faux).
Par rapport : statut des contrôles (OK, et faux "OK" si un chiffre d'un contrôle
OK diffère de la vérité terrain). Temps de lecture par page.
"""

from __future__ import annotations

import csv
import re
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

import e3_lecteurs  # noqa: E402
from mizan import ocr  # noqa: E402
from mizan.checks import OK  # noqa: E402
from mizan.extract import _DASHES, _WORD, _is_amount_word, _OCR_BILAN, _OCR_CPC  # noqa: E402
from mizan.extract import _ocr_line  # noqa: E402
from mizan.pipeline import analyse_report, identify  # noqa: E402
from mizan.positions import AMBIGU, segment  # noqa: E402

from eval_ocr_verite import _CLES, _RETENUS  # noqa: E402

# Pages lues à 300 DPI par le pipeline (v0.6-C, mode par défaut), et Addoha.
PAGES = {
    ("Dari Couspate", 2025): [12, 13, 14, 15],
    ("HPS", 2024): [95, 96],
    ("Maghreb Steel", 2025): [58, 59, 60],
    ("Colorado", 2024): [24, 25, 26, 27],
    ("ALM", 2025): [28],
    ("Stroc", 2025): [14, 15, 16, 17],
    ("Promopharm", 2025): [9, 10, 11],
    ("Addoha", 2025): [25, 26, 27],
}
HORS_DECISION = {"Addoha"}

# Chiffres utilisés par chaque contrôle principal (pour repérer un faux "OK").
_CONTROLES = {
    "actif = passif": [("total_actif", "n"), ("total_passif", "n")],
    "résultat net bilan = CPC": [("resultat_net_bilan", "n"), ("resultat_net_cpc", "n")],
    "actif N-1 = passif N-1": [("total_actif", "n1"), ("total_passif", "n1")],
    "résultat net N-1 : bilan = CPC": [("resultat_net_bilan", "n1"), ("resultat_net_cpc", "n1")],
}


def _egal(x: float | None, attendu: str) -> bool:
    return x is not None and Decimal(str(round(x, 2))) == Decimal(attendu)


def lire_brut(rows, refs, cles):
    """Comme le lecteur OCR de extract.py, sans le contrôle de format."""
    from mizan.ocr import classe_libelle

    for row in rows:
        start = next((i for i, w in enumerate(row) if _is_amount_word(w["text"])), None)
        if start is None:
            continue
        if start > 0 and row[start - 1]["text"] in _DASHES:
            start -= 1
        key = classe_libelle(" ".join(w["text"] for w in row[:start]), refs)
        if key is None or key.startswith("_") or key not in cles:
            continue
        zone = []
        for w in row[start:]:
            if _WORD.search(w["text"]):
                break
            zone.append(w)
        amounts = segment(zone)
        if amounts == AMBIGU:
            return "séparation ambiguë", None
        return "lu", [a.value for a in amounts]
    return "libellé non reconnu", None


def lire(rows, refs, cles):
    for row in rows:
        found = _ocr_line(row, refs)
        if found is None or found[0] not in cles:
            continue
        if found[1] is None:
            return "format invalide ou séparation ambiguë", None
        return "lu", [a.value for a in found[1]]
    return "libellé non reconnu", None


def _chiffres(attendu: str) -> tuple[bool, str]:
    d = Decimal(attendu)
    return d < 0, f"{abs(d):.2f}".replace(".", "")


def presente(rows, attendu: str) -> bool:
    """Les chiffres et le signe de la valeur forment une suite de mots voisins d'une ligne."""
    negatif, cible = _chiffres(attendu)
    for row in rows:
        textes = [w["text"] for w in row]
        for i in range(len(textes)):
            acc = ""
            for j in range(i, min(i + 8, len(textes))):
                acc += textes[j]
                digits = re.sub(r"\D", "", acc)
                if digits == cible:
                    avant = textes[i - 1] if i > 0 else ""
                    signe = acc.lstrip()[:1] in "-−(" or avant in _DASHES
                    if signe == negatif:
                        return True
                if len(digits) >= len(cible):
                    break
    return False


def _valeur(lus, i, n, premiers):
    if lus is None:
        return None
    idx = i if premiers else len(lus) - n + i
    return lus[idx] if 0 <= idx < len(lus) else None


def main(argv: list[str]) -> int:
    lecteur, sortie = argv[0], Path(argv[1])
    e3_lecteurs.sans_veille()
    ocr.set_cache_dir(ROOT / ".cache" / "ocr")
    pdfs = {identify(p)[:2]: p for p in sorted((ROOT / "data" / "raw").glob("*.pdf"))}

    # Lecture des pages (cache), puis lignes de mots au format du lecteur OCR.
    lignes_page, temps = {}, {}
    if lecteur == "doctr":
        for k, pages in PAGES.items():
            for page in pages:
                lignes_page[(pdfs[k].name, page)] = ocr.read_page(pdfs[k], page, ocr.DPI_EXTRACTION)
                temps[(pdfs[k].name, page)] = ocr.TEMPS.get((str(pdfs[k]), page, ocr.DPI_EXTRACTION))
    else:
        lot = [(pdfs[k], page) for k, pages in PAGES.items() for page in pages]
        lus = e3_lecteurs.lire_lot(lecteur, lot)
        for cle, data in lus.items():
            lignes_page[cle] = e3_lecteurs.rows(data)
            temps[cle] = data["secondes"]
        # Le pipeline lit les pages d'extraction (300 DPI) avec ce lecteur ; le
        # repérage (150 DPI) reste celui de docTR, en cache.
        origine = ocr.read_page

        def read_page(pdf_path, page, dpi):
            if dpi == ocr.DPI_EXTRACTION:
                cle = (Path(pdf_path).name, page)
                if cle not in lignes_page:
                    data = e3_lecteurs.lire_page(lecteur, Path(pdf_path), page)
                    lignes_page[cle] = e3_lecteurs.rows(data)
                    temps[cle] = data["secondes"]
                    print(f"page hors liste lue par le pipeline : {cle}", flush=True)
                return lignes_page[cle]
            return origine(pdf_path, page, dpi)

        ocr.read_page = read_page

    with open(ROOT / "eval" / "verite_terrain_scans.csv", encoding="utf-8") as fh:
        verite = list(csv.DictReader(fh))
    groupes = defaultdict(list)
    for v in verite:
        groupes[(v["societe"], int(v["annee"]), int(v["page"]), v["etat"], v["ligne"])].append(v)

    analyses, out = {}, []
    for (societe, annee, page, etat, ligne), attendus in groupes.items():
        k = (societe, annee)
        if k not in analyses:
            analyses[k] = analyse_report(pdfs[k])
        fig = analyses[k].figures
        rows = lignes_page[(pdfs[k].name, page)]
        refs, cles = _CLES[(etat, ligne)]
        statut_brut, bruts = lire_brut(rows, refs, cles)
        statut, lus = lire(rows, refs, cles)
        n, premiers = len(attendus), etat == "bilan passif"
        for i, v in enumerate(attendus):
            b = _valeur(bruts, i, n, premiers)
            lu = _valeur(lus, i, n, premiers)
            cible = _RETENUS.get((etat, ligne, v["colonne"]))
            val = getattr(fig, cible[0]) if cible else None
            retenu = getattr(val, cible[1]) if val is not None else None
            out.append({
                "lecteur": lecteur, "societe": societe, "decision": int(societe not in HORS_DECISION),
                "page": page, "etat": etat, "ligne": ligne, "colonne": v["colonne"],
                "attendu": v["valeur"],
                "presente_page": int(presente(rows, v["valeur"])),
                "avant_format": "" if b is None else b, "lecture_avant_format": statut_brut,
                "avant_format_juste": int(_egal(b, v["valeur"])),
                "avant_format_faux": int(b is not None and not _egal(b, v["valeur"])),
                "lu": "" if lu is None else lu, "lecture_ligne": statut,
                "exact": int(_egal(lu, v["valeur"])),
                "faux_passe_format": int(lu is not None and not _egal(lu, v["valeur"])),
                "absent": int(lu is None),
                "chiffre_de_sortie": int(cible is not None),
                "retenu": "" if retenu is None else retenu,
                "lecture_retenue": val.lecture if val is not None and retenu is not None else "",
                "retenu_exact": int(_egal(retenu, v["valeur"])),
                "retenu_faux": int(retenu is not None and not _egal(retenu, v["valeur"])),
            })

    # Faux "OK" : un contrôle OK dont un chiffre diffère de la vérité terrain.
    vrai = {}
    for o in out:
        cible = _RETENUS.get((o["etat"], o["ligne"], o["colonne"]))
        if cible:
            vrai[(o["societe"], *cible)] = o["attendu"]
    print(f"=== {lecteur} ===")
    for decision, nom in ((1, "7 rapports scannés (décision)"), (0, "Addoha (hors décision)")):
        sel = [o for o in out if o["decision"] == decision]
        sortie_n = [o for o in sel if o["chiffre_de_sortie"]]
        s = lambda c: sum(o[c] for o in sel)  # noqa: E731
        print(f"{nom} : {len(sel)} valeurs")
        print(f"  lus : exacts {s('exact')}, faux passant le format {s('faux_passe_format')}, "
              f"absents {s('absent')}")
        print(f"  avant format : justes {s('avant_format_juste')}, faux {s('avant_format_faux')}")
        print(f"  présentes sur la page (diagnostic) : {s('presente_page')}")
        print(f"  retenus : exacts {sum(o['retenu_exact'] for o in sortie_n)}/{len(sortie_n)}, "
              f"faux {sum(o['retenu_faux'] for o in sortie_n)}")
        print(f"  lecture des lignes : {dict(Counter(o['lecture_ligne'] for o in sel))}")
    print("par rapport (lus exacts / valeurs ; contrôles principaux) :")
    faux_ok = 0
    for k, r in analyses.items():
        sel = [o for o in out if o["societe"] == k[0]]
        statuts = []
        for c in r.checks:
            if c.name.startswith("continuité"):
                continue
            mot = c.status
            if c.status == OK:
                for chiffre, col in _CONTROLES.get(c.name, []):
                    val = getattr(r.figures, chiffre)
                    x = getattr(val, col) if val is not None else None
                    att = vrai.get((k[0], chiffre, col))
                    if att is not None and not _egal(x, att):
                        mot = "FAUX OK"
                        faux_ok += 1
            statuts.append(f"{c.name} {mot}")
        print(f"  {k[0]} : {sum(o['exact'] for o in sel)}/{len(sel)} ; " + " ; ".join(statuts))
    print(f"faux OK : {faux_ok}")
    t = {c: s for c, s in temps.items() if s is not None}
    if t:
        print(f"temps : {len(t)} pages, {sum(t.values()):.0f} s, "
              f"moyenne {sum(t.values()) / len(t):.1f} s par page, max {max(t.values()):.0f} s")
    with open(sortie, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    with open(sortie.with_name(sortie.stem + "_temps.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["lecteur", "fichier", "page", "secondes"])
        for (f, p), s in sorted(temps.items()):
            w.writerow([lecteur, f, p, "" if s is None else round(s, 1)])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
