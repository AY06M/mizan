"""Ligne de commande.

Exemple :
    mizan analyse data/raw
    mizan analyse data/raw --csv eval/resultats.csv --json eval/resultats.json
    mizan analyse data/raw --reperage regles   (le classifieur est le mode par défaut)
    mizan analyse data/raw --second-lecteur qwen   (Qwen3-VL via Ollama, si docTR ne suffit pas)
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from dataclasses import asdict
from pathlib import Path

from .checks import ECHEC, OK, check_continuite
from .extract import LECTURE_QWEN
from .pipeline import (ACCORD_NON_PROBANT, REPERAGE_CLASSIFIEUR, REPERAGE_REGLES, SECOND_QWEN,
                       ReportResult, analyse_report, company_key)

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
    s = r.second_lecteur
    if s is not None:
        row["second_lecteur_appele"] = "oui" if s.appele else "non"
        row["second_lecteur_pages"] = " ; ".join(map(str, s.pages_lues)) or None
        row["second_lecteur_retenus"] = " ; ".join(s.retenus) or None
        row["egalites_docTR_Qwen"] = " ; ".join(s.egalites_mixtes) or None
        row["accords_docTR_Qwen"] = " ; ".join(s.accords) or None
        row["second_lecteur_message"] = s.message or None
    for c in r.checks:
        row[f"controle: {c.name}"] = c.status
    return row


def non_confirmes(f) -> str:
    """Chiffres lus par OCR et non confirmés, pour le CSV et le terminal."""
    return " ; ".join(
        f"{x['chiffre']} {x['colonne']} = {_fmt(x['valeur'])} (p. {x['page']}, "
        + (f"confiance {x['confiance']})" if x.get("lecture") != LECTURE_QWEN else "lu par Qwen)")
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
        s = r.second_lecteur
        if s is not None and s.appele:
            print(f"   second lecteur Qwen : pages {', '.join(map(str, s.pages_lues)) or 'aucune'} ; "
                  f"retenus : {', '.join(s.retenus) or 'aucun'}")
            if s.egalites_mixtes:
                print(f"   égalités entre docTR et Qwen : {', '.join(s.egalites_mixtes)}")
            if s.accords:
                print(f"   {ACCORD_NON_PROBANT} : {', '.join(s.accords)}")
            if s.message:
                print(f"   {s.message}")
    total = len(results)
    for name in ("actif = passif", "résultat net bilan = CPC",
                 "actif N-1 = passif N-1", "résultat net N-1 : bilan = CPC"):
        n_ok = sum(any(c.name == name and c.status == OK for c in r.checks) for r in results)
        print(f"\n{name} : {n_ok}/{total} rapports")


def _write_chiffres_cles(results: list[ReportResult], path: str) -> None:
    """Une ligne par chiffre clé et par exercice : valeur, statut, calcul, force, page, ligne."""
    rows = []
    for r in results:
        for c in r.chiffres_cles:
            for col, cc in (("N", c.n), ("N-1", c.n1)):
                valeur = None if cc.valeur is None else cc.valeur * c.facteur
                rows.append({
                    "fichier": r.file, "societe": r.societe, "annee": r.annee, "chiffre": c.code,
                    "libelle": c.libelle, "exercice": col, "statut": cc.statut,
                    "valeur_dirhams": "cellule vide" if cc.vide and cc.statut != "absent" else valeur,
                    "force": cc.force or None, "calcul": cc.calcul or None,
                    "raison": cc.raison or None, "calculs_en_echec": cc.echecs or None,
                    "page": c.page, "ligne": c.ligne or None, "regles": c.regles or None,
                })
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8-sig") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]) if rows else ["fichier"], delimiter=";")
        writer.writeheader()
        writer.writerows(rows)


def _write_ratios(results: list[ReportResult], path: str) -> None:
    """Étape F3 : une ligne par indicateur et par exercice, puis une par variation."""
    from .ratios import calculer
    rows = []
    for r in results:
        indicateurs = calculer([asdict(c) for c in r.chiffres_cles], [asdict(c) for c in r.checks],
                                asdict(r.figures))
        for i in indicateurs:
            rows.append({
                "fichier": r.file, "societe": r.societe, "annee": r.annee, "type": i.type,
                "indicateur": i.nom, "exercice": i.exercice, "statut": i.statut, "valeur": i.valeur,
                "unite": i.unite or None, "montant_dirhams": i.montant_dh, "force": i.force or None,
                "formule": i.formule, "composants": i.composants or None, "mention": i.mention or None,
            })
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8-sig") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]) if rows else ["fichier"], delimiter=";")
        writer.writeheader()
        writer.writerows(rows)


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
    if args.second_lecteur == SECOND_QWEN:
        from .second_lecteur import disponible
        message = disponible()
        if message:
            print(f"Second lecteur Qwen indisponible : {message}. Analyse avec docTR seul.",
                  file=sys.stderr)
        else:
            options["second_lecteur"] = SECOND_QWEN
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
    if args.chiffres_cles:
        _write_chiffres_cles(results, args.chiffres_cles)
        print(f"Chiffres clés enregistrés dans {args.chiffres_cles}")
    if args.ratios:
        _write_ratios(results, args.ratios)
        print(f"Indicateurs et variations enregistrés dans {args.ratios}")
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
    p.add_argument("--chiffres-cles", help="fichier CSV des 14 chiffres clés (séparateur ;)")
    p.add_argument("--ratios", help="fichier CSV des indicateurs (marges, dettes de financement / capitaux "
                                    "propres, trésorerie nette, "
                                    "créances en jours de CA) et des variations des chiffres clés "
                                    "(séparateur ; ; désactivé par défaut)")
    p.add_argument("--reperage", choices=[REPERAGE_REGLES, REPERAGE_CLASSIFIEUR],
                   default=REPERAGE_CLASSIFIEUR,
                   help="repérage des pages : classifieur (par défaut) ou règles")
    p.add_argument("--second-lecteur", choices=[SECOND_QWEN], default=None,
                   help="second lecteur d'images si docTR laisse un chiffre principal manquant ou "
                        "non confirmé : qwen (Qwen3-VL via Ollama ; désactivé par défaut)")
    p.set_defaults(func=cmd_analyse)
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
