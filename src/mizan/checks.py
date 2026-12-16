"""Contrôles comptables : les égalités que des comptes justes doivent respecter.

Ces contrôles jouent le rôle de juge. Si une extraction ne les respecte pas,
c'est presque toujours l'extraction qui s'est trompée, pas le rapport.
"""

from __future__ import annotations

from dataclasses import dataclass

from .extract import Figures

TOLERANCE = 1.0  # écart accepté, en dirhams (arrondis)

OK = "ok"
ECHEC = "echec"
NON_VERIFIABLE = "non_verifiable"


@dataclass
class CheckResult:
    name: str
    status: str
    detail: str


def _equal(a: float, b: float) -> bool:
    return abs(a - b) <= TOLERANCE


def _fmt(x: float | None) -> str:
    return "—" if x is None else f"{x:,.2f}".replace(",", " ")


def check_actif_passif(fig: Figures) -> CheckResult:
    """Le total de l'actif net doit égaler le total du passif."""
    name = "actif = passif"
    if (
        fig.total_actif is None
        or fig.total_passif is None
        or fig.total_actif.n is None
        or fig.total_passif.n is None
    ):
        return CheckResult(name, NON_VERIFIABLE, "total de l'actif ou du passif introuvable")
    a, p = fig.total_actif.n, fig.total_passif.n
    status = OK if _equal(a, p) else ECHEC
    return CheckResult(name, status, f"actif {_fmt(a)} / passif {_fmt(p)}")


def check_resultat_net(fig: Figures) -> CheckResult:
    """Le résultat net du CPC doit égaler celui inscrit au passif du bilan."""
    name = "résultat net bilan = CPC"
    if (
        fig.resultat_net_bilan is None
        or fig.resultat_net_cpc is None
        or fig.resultat_net_bilan.n is None
        or fig.resultat_net_cpc.n is None
    ):
        return CheckResult(name, NON_VERIFIABLE, "résultat net introuvable au bilan ou au CPC")
    b, c = fig.resultat_net_bilan.n, fig.resultat_net_cpc.n
    status = OK if _equal(b, c) else ECHEC
    return CheckResult(name, status, f"bilan {_fmt(b)} / CPC {_fmt(c)}")


def check_cpc_colonnes(fig: Figures) -> CheckResult:
    """Sur la ligne du résultat net : (1) exercice + (2) exercices précédents = (3) total."""
    name = "colonnes du CPC"
    if fig.cpc_colonnes_ok is None:
        return CheckResult(name, NON_VERIFIABLE, "colonnes (1) et (2) non séparées sur cette ligne")
    return CheckResult(name, OK if fig.cpc_colonnes_ok else ECHEC, "(1) + (2) = (3)")


def check_continuite(current: Figures, previous: Figures) -> list[CheckResult]:
    """La colonne N-1 du rapport N doit égaler les chiffres N du rapport N-1."""
    results = []
    pairs = [
        ("continuité du total du bilan", current.total_actif, previous.total_actif),
        ("continuité du résultat net", current.resultat_net_bilan, previous.resultat_net_bilan),
    ]
    for name, cur, prev in pairs:
        if cur is None or prev is None or cur.n1 is None or prev.n is None:
            results.append(CheckResult(name, NON_VERIFIABLE, "chiffre manquant"))
            continue
        status = OK if _equal(cur.n1, prev.n) else ECHEC
        results.append(CheckResult(name, status, f"N-1 {_fmt(cur.n1)} / rapport précédent {_fmt(prev.n)}"))
    return results


def run_checks(fig: Figures, previous: Figures | None = None) -> list[CheckResult]:
    """Lance tous les contrôles disponibles sur un rapport."""
    results = [check_actif_passif(fig), check_resultat_net(fig), check_cpc_colonnes(fig)]
    if previous is not None:
        results.extend(check_continuite(fig, previous))
    return results
