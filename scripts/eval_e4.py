"""Étape E4 : Qwen en second lecteur, sur les 7 rapports scannés du dev.

    python scripts/eval_e4.py SORTIE.csv

Compare docTR seul et docTR + Qwen (option second_lecteur="qwen") sur les chiffres
de sortie de la vérité terrain (eval/verite_terrain_scans.csv) : retenus exacts,
retenus faux, faux "OK", contrôles OK, pages envoyées à Qwen. Qwen n'est pas
relancé : ses lectures viennent du cache de l'étape E3 (.cache/e3/qwen3-vl/, mode
« cache seul ») ; docTR vient de .cache/ocr/.

Score de développement : les corrections de E4 viennent des erreurs vues sur ces
mêmes 72 valeurs.
"""

from __future__ import annotations

import csv
import sys
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from mizan import ocr, second_lecteur  # noqa: E402
from mizan.checks import OK  # noqa: E402
from mizan.extract import LECTURE_QWEN  # noqa: E402
from mizan.page_classifier import PageClassifier  # noqa: E402
from mizan.pipeline import SECOND_QWEN, analyse_report, identify  # noqa: E402

from eval_ocr_verite import _RETENUS  # noqa: E402

SCANS = ["Dari Couspate", "HPS", "Maghreb Steel", "Colorado", "ALM", "Stroc", "Promopharm"]
_CONTROLES = {
    "actif = passif": [("total_actif", "n"), ("total_passif", "n")],
    "résultat net bilan = CPC": [("resultat_net_bilan", "n"), ("resultat_net_cpc", "n")],
    "actif N-1 = passif N-1": [("total_actif", "n1"), ("total_passif", "n1")],
    "résultat net N-1 : bilan = CPC": [("resultat_net_bilan", "n1"), ("resultat_net_cpc", "n1")],
}
CONFIGS = (("docTR seul", None), ("docTR + Qwen", SECOND_QWEN))


def _egal(x: float | None, attendu: str) -> bool:
    return x is not None and Decimal(str(round(x, 2))) == Decimal(attendu)


def main(argv: list[str]) -> int:
    sortie = Path(argv[0])
    ocr.set_cache_dir(ROOT / ".cache" / "ocr")
    second_lecteur.set_cache_dir(ROOT / ".cache" / "e3" / "qwen3-vl", cache_seul=True)
    clf = PageClassifier.load()
    pdfs = {identify(p)[0]: p for p in sorted((ROOT / "data" / "raw").glob("*.pdf"))}
    with open(ROOT / "eval" / "verite_terrain_scans.csv", encoding="utf-8") as fh:
        verite = [v for v in csv.DictReader(fh) if v["societe"] in SCANS]

    out, bilan = [], {}
    for config, second in CONFIGS:
        tot = {"retenus": 0, "exacts": 0, "faux": 0, "faux_ok": 0, "controles_ok": 0,
               "pages_qwen": 0, "pages_lues": 0}
        details = []
        for societe in SCANS:
            r = analyse_report(pdfs[societe], classifier=clf, second_lecteur=second)
            f = r.figures
            tot["controles_ok"] += sum(1 for c in r.checks
                                       if c.status == OK and not c.name.startswith("continuité"))
            s = r.second_lecteur
            if s is not None and s.appele:
                tot["pages_qwen"] += len(s.pages_envoyees)
                tot["pages_lues"] += len(s.pages_lues)
            vrai = {}
            for v in verite:
                if v["societe"] != societe:
                    continue
                cible = _RETENUS.get((v["etat"], v["ligne"], v["colonne"]))
                if not cible:
                    continue
                vrai[cible] = v["valeur"]
                val = getattr(f, cible[0])
                x = getattr(val, cible[1]) if val is not None else None
                lecture = val.lecture if val is not None and x is not None else ""
                row = {"config": config, "societe": societe, "page": v["page"], "etat": v["etat"],
                       "ligne": v["ligne"], "colonne": v["colonne"], "attendu": v["valeur"],
                       "retenu": "" if x is None else round(x, 2), "lecture": lecture,
                       "retenu_exact": int(_egal(x, v["valeur"])),
                       "retenu_faux": int(x is not None and not _egal(x, v["valeur"]))}
                out.append(row)
                tot["retenus"] += 1
                tot["exacts"] += row["retenu_exact"]
                tot["faux"] += row["retenu_faux"]
                if row["retenu_faux"]:
                    details.append(f"FAUSSE RETENUE : {societe} {v['etat']} {v['ligne']} {v['colonne']} : "
                                   f"{x:,.2f} au lieu de {v['valeur']} ({lecture})")
            for c in r.checks:
                if c.status != OK:
                    continue
                for chiffre, col in _CONTROLES.get(c.name, []):
                    val = getattr(f, chiffre)
                    x = getattr(val, col) if val is not None else None
                    att = vrai.get((chiffre, col))
                    if att is not None and not _egal(x, att):
                        tot["faux_ok"] += 1
                        details.append(f"FAUX OK : {societe} {c.name} ({c.detail})")
                        break
            ligne = f"  {societe} : " + " ; ".join(f"{c.name} {c.status}" for c in r.checks)
            if s is not None and s.appele:
                ligne += (f"\n      Qwen : pages {s.pages_envoyees} (lues {s.pages_lues}) ; retenus "
                          f"{s.retenus or 'aucun'} ; égalités docTR/Qwen {s.egalites_mixtes or 'aucune'} ; "
                          f"accords {s.accords or 'aucun'}" + (f" ; {s.message}" if s.message else ""))
            details.append(ligne)
        bilan[config] = tot
        print(f"=== {config} ===")
        for d in sorted(details, key=lambda d: not d.startswith(("FAUSSE", "FAUX"))):
            print(d)
        print(f"  retenus exacts {tot['exacts']}/{tot['retenus']}, retenus faux {tot['faux']}, "
              f"faux OK {tot['faux_ok']}, contrôles OK {tot['controles_ok']}/35, pages envoyées à "
              f"Qwen {tot['pages_qwen']} (lues {tot['pages_lues']})")
    with open(sortie, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
