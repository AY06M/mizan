"""Contrôles comptables : les égalités que des comptes justes doivent respecter.

Ces contrôles jouent le rôle de juge. Si une extraction ne les respecte pas,
c'est presque toujours l'extraction qui s'est trompée, pas le rapport.
"""

from __future__ import annotations

from dataclasses import dataclass

from .extract import LECTURE_OCR, REGLE_COLONNES_NON_DETAILLEES, Figures, Value

TOLERANCE = 1.0  # écart accepté, en unités de présentation (1 DH, ou 1 KDH pour des milliers)

OK = "ok"
ECHEC = "echec"
NON_VERIFIABLE = "non_verifiable"


@dataclass
class CheckResult:
    name: str
    status: str
    detail: str


def _equal(a: float, b: float, facteur: float = 1.0) -> bool:
    return abs(a - b) <= TOLERANCE * facteur


def _pair(name: str, a: Value | None, b: Value | None, attr: str,
          labels: tuple[str, str], missing: str) -> CheckResult:
    """Compare la même colonne (n ou n1) de deux chiffres."""
    x = getattr(a, attr) if a is not None else None
    y = getattr(b, attr) if b is not None else None
    if x is None or y is None:
        return CheckResult(name, NON_VERIFIABLE, missing)
    facteur = max(a.facteur, b.facteur)  # un arrondi d'une unité affichée
    status = OK if _equal(x, y, facteur) else ECHEC
    return CheckResult(name, status, f"{labels[0]} {_fmt(x)} / {labels[1]} {_fmt(y)}")


NON_CONFIRME_OCR = "non vérifiable : lecture OCR non confirmée par un calcul"


CONFIRMATION_INDIRECTE = "confirmation indirecte (ligne N confirmée)"


def _gate_ocr(result: CheckResult, fig: Figures, key: str, a: Value | None, b: Value | None,
              attr: str, quoi: str, indirecte: bool = False) -> CheckResult:
    """Un contrôle qui porte sur un chiffre lu par OCR ne conclut que si un autre calcul
    (fig.ocr_confirmation[key]) confirme la lecture ; sinon il n'est pas vérifiable.

    Un échec non confirmé garde l'écart constaté dans le détail. indirecte : la
    confirmation porte sur une autre colonne de la même ligne (N pour N-1), et le
    détail le dit.
    """
    if result.status == NON_VERIFIABLE:
        return result
    if not any(v is not None and v.lecture == LECTURE_OCR for v in (a, b)):
        return result
    if not fig.ocr_confirmation.get(key, False):
        if result.status == ECHEC:
            ecart = abs(getattr(a, attr) - getattr(b, attr))
            return CheckResult(result.name, NON_VERIFIABLE,
                               f"{quoi} lus différents de {_fmt(ecart)} DH, lecture OCR non confirmée "
                               f"({result.detail})")
        return CheckResult(result.name, NON_VERIFIABLE, f"{NON_CONFIRME_OCR} ({result.detail})")
    if indirecte:
        return CheckResult(result.name, result.status, f"{result.detail} ; {CONFIRMATION_INDIRECTE}")
    return result


def _fmt(x: float | None) -> str:
    return "—" if x is None else f"{x:,.2f}".replace(",", " ")


def _missing_net_income(fig: Figures) -> str:
    if fig.total_actif is None:
        return "total de l'actif introuvable : résultat net du bilan non ancré"
    return "résultat net introuvable au bilan ou au CPC"


def check_actif_passif(fig: Figures) -> CheckResult:
    """Le total de l'actif net doit égaler le total du passif (CGNC : équilibre du bilan)."""
    r = _pair("actif = passif", fig.total_actif, fig.total_passif, "n",
              ("actif", "passif"), "total de l'actif ou du passif introuvable")
    return _gate_ocr(r, fig, "bilan", fig.total_actif, fig.total_passif, "n", "actif et passif")


def check_resultat_net(fig: Figures) -> CheckResult:
    """Le résultat net du CPC doit égaler celui inscrit au passif du bilan."""
    r = _pair("résultat net bilan = CPC", fig.resultat_net_bilan, fig.resultat_net_cpc, "n",
              ("bilan", "CPC"), _missing_net_income(fig))
    return _gate_ocr(r, fig, "resultat_n", fig.resultat_net_bilan, fig.resultat_net_cpc, "n",
                     "résultats nets du bilan et du CPC")


def check_actif_passif_n1(fig: Figures) -> CheckResult:
    """La colonne « exercice précédent » du bilan doit, elle aussi, être équilibrée."""
    r = _pair("actif N-1 = passif N-1", fig.total_actif, fig.total_passif, "n1",
              ("actif", "passif"), "colonne N-1 du total de l'actif ou du passif introuvable")
    return _gate_ocr(r, fig, "bilan", fig.total_actif, fig.total_passif, "n1",
                     "actif et passif N-1", indirecte=True)


def check_resultat_net_n1(fig: Figures) -> CheckResult:
    """Résultat net N-1 : le bilan et la colonne « exercice précédent » du CPC doivent concorder."""
    r = _pair("résultat net N-1 : bilan = CPC", fig.resultat_net_bilan, fig.resultat_net_cpc, "n1",
              ("bilan", "CPC"), _missing_net_income(fig) + " (colonne N-1)")
    return _gate_ocr(r, fig, "resultat_n1", fig.resultat_net_bilan, fig.resultat_net_cpc, "n1",
                     "résultats nets N-1 du bilan et du CPC")


def check_cpc_colonnes(fig: Figures) -> CheckResult:
    """Sur la ligne du résultat net : (1) exercice + (2) exercices précédents = (3) total."""
    name = "colonnes du CPC"
    if fig.cpc_colonnes_non_detaillees:
        return CheckResult(name, NON_VERIFIABLE,
                           f"{REGLE_COLONNES_NON_DETAILLEES} (règle à confirmer, vue chez une seule société)")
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
        status = OK if _equal(cur.n1, prev.n, max(cur.facteur, prev.facteur)) else ECHEC
        results.append(CheckResult(name, status, f"N-1 {_fmt(cur.n1)} / rapport précédent {_fmt(prev.n)}"))
    return results


MENTION_N1_INDIRECTE = "N-1 : " + CONFIRMATION_INDIRECTE


def retenir_confirmes(fig: Figures, checks: list[CheckResult]) -> None:
    """Ne garde, parmi les chiffres lus par OCR, que ceux qu'un calcul ou un contrôle OK
    confirme ; les autres passent dans fig.non_confirmes (colonne par colonne).

    - total de l'actif : brut − amortissements = net sur la ligne (N ; N-1 par
      confirmation indirecte, mentionnée) ;
    - total du passif : « actif = passif » OK (N), « actif N-1 = passif N-1 » OK
      (N-1, confirmation indirecte, mentionnée) ;
    - résultat net du CPC : résultat avant impôts − impôts = résultat net, ou le
      contrôle du résultat net OK, colonne par colonne ;
    - résultat net du bilan : le contrôle du résultat net OK, colonne par colonne.

    checks : résultat de run_checks(fig), calculé avant ce tri (les contrôles
    gardent les valeurs lues dans leur détail).
    """
    ok = {c.name: c.status == OK for c in checks}
    conf = fig.ocr_confirmation
    regles = {
        "total_actif": ((conf.get("bilan", False), False), (conf.get("bilan", False), True)),
        "total_passif": ((ok.get("actif = passif", False), False),
                         (ok.get("actif N-1 = passif N-1", False), True)),
        "resultat_net_cpc": ((conf.get("resultat_n", False) or ok.get("résultat net bilan = CPC", False), False),
                             (conf.get("resultat_n1", False)
                              or ok.get("résultat net N-1 : bilan = CPC", False), False)),
        "resultat_net_bilan": ((ok.get("résultat net bilan = CPC", False), False),
                               (ok.get("résultat net N-1 : bilan = CPC", False), False)),
    }
    for nom, ((ok_n, _), (ok_n1, indirect_n1)) in regles.items():
        v = getattr(fig, nom)
        if v is None or v.lecture != LECTURE_OCR:
            continue
        for col, confirme in (("n", ok_n), ("n1", ok_n1)):
            valeur = getattr(v, col)
            if valeur is None or confirme:
                continue
            fig.non_confirmes.append({"chiffre": nom, "colonne": "N" if col == "n" else "N-1",
                                      "valeur": valeur, "page": v.page, "confiance": v.confiance,
                                      "ligne": v.line})
            setattr(v, col, None)
        if v.n1 is not None and indirect_n1 and MENTION_N1_INDIRECTE not in v.regles:
            v.regles = " ; ".join(x for x in (v.regles, MENTION_N1_INDIRECTE) if x)
        if v.n is None and v.n1 is None:
            setattr(fig, nom, None)


def run_checks(fig: Figures, previous: Figures | None = None) -> list[CheckResult]:
    """Lance tous les contrôles disponibles sur un rapport."""
    results = [
        check_actif_passif(fig),
        check_resultat_net(fig),
        check_cpc_colonnes(fig),
        check_actif_passif_n1(fig),
        check_resultat_net_n1(fig),
    ]
    if previous is not None:
        results.extend(check_continuite(fig, previous))
    return results
