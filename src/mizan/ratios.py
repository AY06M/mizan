"""Étape F3 : indicateurs et variations, calculés depuis les chiffres clés retenus.

Cinq indicateurs, pour N et N-1 :
- marge d'exploitation = III / CA ;
- marge nette = résultat net / CA, le résultat net étant celui du CPC, chiffre
  principal confirmé par le contrôle « résultat net bilan = CPC » de l'exercice
  (sinon non calculable). XI − XII n'est utilisé que par la référence
  (scripts/reference_ratios.py) ;
- dettes de financement / capitaux propres = DF / CP. Le nom dit ce qui est
  mesuré : ce n'est pas tout l'endettement (Maroc Telecom 2020 : 0,05 %, mais
  11,05 milliards de DH de trésorerie passif, hors dettes de financement) ;
- trésorerie nette = TRA − TRP, en dirhams ;
- créances clients en jours de CA = CLI / CA × 360. Ce n'est pas un délai de
  paiement : les créances sont en général TTC et nettes de provisions, le CA est
  hors taxes.
Et la variation de N-1 à N de chacun des 14 chiffres clés.

Règles :
- composant absent ou « lu, non confirmé » : non calculable, avec la raison ;
- dénominateur vide, nul ou négatif : non calculable ;
- cellule vide ailleurs : compte pour zéro, avec la mention ;
- variation relative seulement si N et N-1 sont strictement positifs, sinon en
  montant (dirhams) ;
- chiffres de deux états : seulement si le contrôle principal qui les relie est OK
  pour l'exercice, ce qui garantit la même unité ;
- force = la plus faible des chiffres clés composants ; le résultat net du CPC,
  confirmé par le contrôle bilan = CPC, ne l'abaisse pas. Chaque composant est donné
  avec sa page et sa valeur ;
- aucun seuil, aucun jugement.

Les valeurs sont calculées en dirhams (valeur de la page × facteur de l'unité) ;
marges, dettes de financement / capitaux propres et variations relatives sont des fractions (0,1234 = 12,34 %).
Les entrées sont les chiffres clés, les contrôles et les chiffres principaux sous
forme de dict (comme dans le JSON de sortie, dataclasses.asdict). Les chiffres
principaux sont déjà en dirhams.
"""

from __future__ import annotations

from dataclasses import dataclass

RETENU = "retenu"
CALCULE = "calculé"
NON_CALCULABLE = "non calculable"
RANG_FORCE = {"faible": 0, "moyenne": 1, "forte": 2}
INDICATEURS = ("marge d'exploitation", "marge nette", "dettes de financement / capitaux propres",
               "trésorerie nette",
               "créances clients en jours de CA")
CHIFFRES = ("CA", "III", "VI", "VII", "X", "XI", "XII", "CP", "DF", "STK", "CLI", "FRN", "TRA", "TRP")
ETAT = {**{k: "cpc" for k in ("CA", "III", "VI", "VII", "X", "XI", "XII")},
        **{k: "passif" for k in ("CP", "DF", "FRN", "TRP")},
        **{k: "actif" for k in ("STK", "CLI", "TRA")}}
# Contrôle principal qui relie deux états, par exercice.
_LIEN = {frozenset(("actif", "passif")): {"N": ["actif = passif"], "N-1": ["actif N-1 = passif N-1"]},
         frozenset(("actif", "cpc")): {"N": ["actif = passif", "résultat net bilan = CPC"],
                                       "N-1": ["actif N-1 = passif N-1", "résultat net N-1 : bilan = CPC"]},
         frozenset(("passif", "cpc")): {"N": ["résultat net bilan = CPC"],
                                        "N-1": ["résultat net N-1 : bilan = CPC"]}}
_COL = {"N": "n", "N-1": "n1"}


@dataclass
class Indicateur:
    type: str  # « indicateur » ou « variation »
    nom: str
    exercice: str  # N, N-1, ou « N-1 → N »
    statut: str = NON_CALCULABLE
    valeur: float | None = None
    unite: str = ""  # fraction, jours, dirhams
    montant_dh: float | None = None  # variations : montant en dirhams, toujours donné
    force: str = ""
    formule: str = ""
    composants: str = ""  # code, exercice, valeur de la page, page, force
    mention: str = ""  # cellules vides comptées pour zéro, ou raison du non-calcul


class _NonCalculable(Exception):
    pass


def _fmt(x: float) -> str:
    e, d = f"{abs(x):,.2f}".split(".")
    return ("−" if x < 0 else "") + e.replace(",", " ") + "," + d


class _Lecteur:
    """Lit les composants d'un calcul et retient leur force, page et mentions."""

    def __init__(self, chiffres: dict[str, dict], ex: str, figures: dict | None = None,
                 ok: dict[str, bool] | None = None):
        self.chiffres, self.ex = chiffres, ex
        self.figures, self.ok = figures or {}, ok or {}
        self.forces: list[str] = []
        self.etats: set[str] = set()
        self.composants: list[str] = []
        self.mentions: list[str] = []

    def _col(self, code: str, ex: str | None = None) -> tuple[dict, dict, str]:
        ex = ex or self.ex
        c = self.chiffres.get(code)
        col = (c or {}).get(_COL[ex]) or {}
        if c is None or col.get("statut") != RETENU:
            statut = col.get("statut") or "absent"
            raison = col.get("raison") or ""
            raise _NonCalculable(f"{code} {ex} {statut}" + (f" ({raison})" if raison else ""))
        self.forces.append(col.get("force") or "faible")
        self.etats.add(ETAT[code])
        return c, col, ex

    def terme(self, code: str, ex: str | None = None) -> float:
        """Numérateur ou terme : une cellule vide compte pour zéro."""
        c, col, ex = self._col(code, ex)
        if col.get("vide"):
            self.composants.append(f"{code} {ex} cellule vide (p. {c.get('page')}, {col.get('force')})")
            self.mentions.append(f"{code} {ex} cellule vide, compte pour zéro")
            return 0.0
        self.composants.append(f"{code} {ex} {_fmt(col['valeur'])} (p. {c.get('page')}, {col.get('force')})")
        return col["valeur"] * (c.get("facteur") or 1.0)

    def resultat_net(self) -> float:
        """Résultat net du CPC (chiffre principal, en dirhams), confirmé par le bilan."""
        controle = "résultat net bilan = CPC" if self.ex == "N" else "résultat net N-1 : bilan = CPC"
        f = self.figures.get("resultat_net_cpc") or {}
        v = f.get("n" if self.ex == "N" else "n1")
        if v is None:
            raise _NonCalculable(f"résultat net du CPC {self.ex} non lu")
        if not self.ok.get(controle):
            raise _NonCalculable(f"résultat net du CPC {self.ex} non confirmé (contrôle « {controle} » non OK)")
        self.etats.add("cpc")
        page_val = v / (f.get("facteur") or 1.0)
        self.composants.append(f"résultat net {self.ex} {_fmt(page_val)} (p. {f.get('page')}, "
                               f"confirmé par « {controle} »)")
        return v

    def denominateur(self, code: str) -> float:
        c, col, ex = self._col(code)
        if col.get("vide"):
            raise _NonCalculable(f"{code} {ex} cellule vide (dénominateur)")
        if col["valeur"] <= 0:
            raise _NonCalculable(f"{code} {ex} nul ou négatif (dénominateur) : {_fmt(col['valeur'])}")
        self.composants.append(f"{code} {ex} {_fmt(col['valeur'])} (p. {c.get('page')}, {col.get('force')})")
        return col["valeur"] * (c.get("facteur") or 1.0)

    def force(self) -> str:
        return min(self.forces, key=lambda f: RANG_FORCE.get(f, 0)) if self.forces else ""


def _lien_ok(etats: set[str], ex: str, ok: dict[str, bool]) -> str:
    """"" si les états sont reliés par un contrôle OK pour l'exercice, sinon la raison."""
    if len(etats) < 2:
        return ""
    for paire, noms in _LIEN.items():
        if paire <= etats:
            manquants = [n for n in noms[ex] if not ok.get(n)]
            if manquants:
                return f"chiffres de deux états : contrôle « {manquants[0]} » non OK"
    return ""


def calculer(chiffres_cles: list[dict], checks: list[dict], figures: dict | None = None) -> list[Indicateur]:
    """Indicateurs (N, N-1) et variations d'un rapport. figures : chiffres principaux (pour le
    résultat net du CPC) ; sans eux, la marge nette est non calculable."""
    chiffres = {c["code"]: c for c in chiffres_cles}
    ok = {k["name"]: k["status"] == "ok" for k in checks}
    out: list[Indicateur] = []
    formules = {
        "marge d'exploitation": ("fraction", "III / CA", lambda l: l.terme("III") / l.denominateur("CA")),
        "marge nette": ("fraction", "résultat net / CA", lambda l: l.resultat_net() / l.denominateur("CA")),
        "dettes de financement / capitaux propres": ("fraction", "DF / CP", lambda l: l.terme("DF") / l.denominateur("CP")),
        "trésorerie nette": ("dirhams", "TRA − TRP", lambda l: l.terme("TRA") - l.terme("TRP")),
        "créances clients en jours de CA": ("jours", "CLI / CA × 360",
                                            lambda l: l.terme("CLI") / l.denominateur("CA") * 360),
    }
    for ex in ("N", "N-1"):
        for nom in INDICATEURS:
            unite, formule, f = formules[nom]
            ind = Indicateur("indicateur", nom, ex, unite=unite, formule=formule)
            lecteur = _Lecteur(chiffres, ex, figures, ok)
            try:
                v = f(lecteur)
                lien = _lien_ok(lecteur.etats, ex, ok)
                if lien:
                    raise _NonCalculable(lien)
                ind.statut, ind.valeur, ind.force = CALCULE, v, lecteur.force()
                ind.mention = " ; ".join(lecteur.mentions)
            except _NonCalculable as e:
                ind.mention = f"non calculable : {e}"
            ind.composants = " ; ".join(lecteur.composants)
            out.append(ind)
    for code in CHIFFRES:
        ind = Indicateur("variation", code, "N-1 → N", formule=f"{code} N − {code} N-1")
        lecteur = _Lecteur(chiffres, "N")
        try:
            a = lecteur.terme(code, "N")
            b = lecteur.terme(code, "N-1")
            ind.montant_dh = a - b
            if a > 0 and b > 0:
                ind.valeur, ind.unite = (a - b) / b, "fraction"
                ind.formule = f"({code} N − {code} N-1) / {code} N-1"
            else:
                ind.valeur, ind.unite = a - b, "dirhams"
            ind.statut, ind.force = CALCULE, lecteur.force()
            ind.mention = " ; ".join(lecteur.mentions)
        except _NonCalculable as e:
            ind.mention = f"non calculable : {e}"
        ind.composants = " ; ".join(lecteur.composants)
        out.append(ind)
    return out
