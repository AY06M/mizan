"""Ligne de commande.

Exemple :
    mizan analyse data/raw
    mizan analyse data/raw --csv eval/resultats.csv --json eval/resultats.json
    mizan analyse data/raw --reperage regles   (le classifieur est le mode par défaut)
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from dataclasses import asdict
from pathlib import Path

from .checks import ECHEC, OK, check_continuite
from .pipeline import REPERAGE_CLASSIFIEUR, REPERAGE_REGLES, ReportResult, analyse_report, company_key

_ICON = {OK: "OK", ECHEC: "ÉCHEC"}


def _fmt(x: float | None) -> str:
    return "—" if x is None else f"{x:,.2f}".replace(",", " ")


def _add_continuity(results: list[ReportResult]) -> None:
    """Ajoute le contrôle de continuité quand on a deux années d'une même société."""
    by_key = {(company_key(r.societe), r.annee): r for r in results if r.annee}
    for r in results:
        if not r.annee:
            continue
        previous = by_key.get((company_key(r.societe), r.annee - 1))
        if previous:
            r.checks.extend(check_continuite(r.figures, previous.figures))


def _row(r: ReportResult) -> dict:
    f = r.figures
    row = {
        "fichier": r.file,
        "societe": r.societe,
        "annee": r.annee,
        "nb_pages": r.nb_pages,
        "methode": r.methode,
        "statut": r.statut,
        "unite": r.unite,
    }
    for name, value in [
        ("total_actif", f.total_actif),
        ("total_passif", f.total_passif),
        ("resultat_net_bilan", f.resultat_net_bilan),
        ("resultat_net_cpc", f.resultat_net_cpc),
    ]:
        row[f"page_{name}"] = value.page if value else None
        row[f"{name}_n"] = value.n if value else None
        row[f"{name}_n1"] = value.n1 if value else None
        row[f"{name}_lecture"] = value.lecture if value else None
        row[f"{name}_regles"] = value.regles if value else None
        row[f"{name}_confiance"] = value.confiance if value else None
    t = r.reperage
    row["reperage"] = t.mode if t else None
    row["combinaisons_essayees"] = t.combinaisons if t else None
    row["combinaisons_securite"] = t.combinaisons_securite if t else None
    row["pages_ocr"] = " ; ".join(map(str, t.ocr_pages)) if t else None
    row["lus_non_confirmes"] = non_confirmes(f) or None
    row["confirmation_ocr"] = " ; ".join(f"{k}={'oui' if v else 'non'}"
                                         for k, v in f.ocr_confirmation.items()) or None
    for etat in ("actif", "passif", "cpc"):
        kept = t.retenues.get(etat) if t else None
        row[f"page_{etat}_rang"] = kept.rang if kept else None
        row[f"page_{etat}_probabilite"] = kept.probabilite if kept else None
    if t:
        for etat, tried in t.essayees.items():
            row[f"pages_essayees_{etat}"] = " ; ".join(
                str(e.page) if e.probabilite is None else f"{e.page} ({e.probabilite:.2f})"
                for e in tried)
    for c in r.checks:
        row[f"controle: {c.name}"] = c.status
    return row


def non_confirmes(f) -> str:
    """Chiffres lus par OCR et non confirmés, pour le CSV et le terminal."""
    return " ; ".join(
        f"{x['chiffre']} {x['colonne']} = {_fmt(x['valeur'])} (p. {x['page']}, confiance {x['confiance']})"
        for x in f.non_confirmes)


def _print_table(results: list[ReportResult]) -> None:
    print()
    for r in results:
        f = r.figures
        page = f.total_actif.page if f.total_actif else "—"
        print(f"{r.file}  ({r.nb_pages} p., bilan p. {page}, méthode : {r.methode}, "
              f"unité : {r.unite or '—'})")
        if r.statut != "analysé":
            print(f"   statut : {r.statut}")
        print(f"   total actif {_fmt(f.total_actif.n if f.total_actif else None)}"
              f" | résultat net {_fmt(f.resultat_net_bilan.n if f.resultat_net_bilan else None)}")
        for c in r.checks:
            print(f"   [{_ICON.get(c.status, 'NON VÉRIFIABLE')}] {c.name} : {c.detail}")
        if f.non_confirmes:
            print(f"   lu, non confirmé : {non_confirmes(f)}")
    total = len(results)
    for name in ("actif = passif", "résultat net bilan = CPC",
                 "actif N-1 = passif N-1", "résultat net N-1 : bilan = CPC"):
        n_ok = sum(any(c.name == name and c.status == OK for c in r.checks) for r in results)
        print(f"\n{name} : {n_ok}/{total} rapports")


def cmd_analyse(args: argparse.Namespace) -> int:
    folder = Path(args.dossier)
    pdfs = sorted(folder.glob("*.pdf"))
    if not pdfs:
        print(f"Aucun PDF dans {folder}", file=sys.stderr)
        return 1
    options = {"reperage": REPERAGE_REGLES}
    if args.reperage == REPERAGE_CLASSIFIEUR:
        from .page_classifier import ClassifierUnavailable, PageClassifier
        try:
            options = {"reperage": REPERAGE_CLASSIFIEUR, "classifier": PageClassifier.load()}
        except ClassifierUnavailable as exc:
            print(f"Erreur : {exc}", file=sys.stderr)
            return 2
    results = []
    for pdf in pdfs:
        print(f"Analyse de {pdf.name}…", flush=True)
        try:
            results.append(analyse_report(pdf, **options))
        except RuntimeError as exc:  # ClassifierUnavailable : comptes consolidés en mode classifieur
            print(f"Erreur : {exc}", file=sys.stderr)
            return 2
    _add_continuity(results)
    _print_table(results)

    if args.csv:
        rows = [_row(r) for r in results]
        columns = list(dict.fromkeys(k for row in rows for k in row))
        Path(args.csv).parent.mkdir(parents=True, exist_ok=True)
        with open(args.csv, "w", newline="", encoding="utf-8-sig") as fh:
            writer = csv.DictWriter(fh, fieldnames=columns, delimiter=";")
            writer.writeheader()
            writer.writerows(rows)
        print(f"\nRésultats enregistrés dans {args.csv}")
    if args.json:
        Path(args.json).parent.mkdir(parents=True, exist_ok=True)
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump([asdict(r) for r in results], fh, ensure_ascii=False, indent=1)
        print(f"Détails (avec les lignes sources) enregistrés dans {args.json}")
    return 0


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None:
            reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(prog="mizan", description="Analyse des rapports annuels AMMC")
    sub = parser.add_subparsers(dest="commande", required=True)
    p = sub.add_parser("analyse", help="analyser tous les PDF d'un dossier")
    p.add_argument("dossier", help="dossier contenant les rapports PDF")
    p.add_argument("--csv", help="fichier CSV de sortie (séparateur ;)")
    p.add_argument("--json", help="fichier JSON détaillé de sortie")
    p.add_argument("--reperage", choices=[REPERAGE_REGLES, REPERAGE_CLASSIFIEUR],
                   default=REPERAGE_CLASSIFIEUR,
                   help="repérage des pages : classifieur (par défaut) ou règles")
    p.set_defaults(func=cmd_analyse)
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
