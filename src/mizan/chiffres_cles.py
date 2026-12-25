"""Extraction des 14 chiffres clés (étape F2), sur les pages avec texte seulement.

Cadrage : docs/chiffres_cles.md. Pour chaque chiffre, N et N-1 :
- CPC : chiffre d'affaires, résultats d'exploitation, financier, courant, non
  courant, avant impôts, impôts sur les résultats ;
- bilan : capitaux propres, dettes de financement, stocks, clients, fournisseurs,
  trésorerie actif, trésorerie passif.

Principes :
- Les colonnes sont ancrées sur les totaux que l'extraction principale a déjà
  confirmés (actif = passif, résultat net du bilan = CPC) : la ligne du TOTAL
  GÉNÉRAL de l'actif et du passif, la ligne du résultat net du CPC. Les montants
  N et N-1 de cette ligne donnent la position des deux colonnes ; un montant
  d'une autre ligne appartient à la colonne dont il chevauche la position.
- La zone de l'état se déduit de la même ligne : à gauche, elle commence après
  les montants d'un tableau voisin (double page, ESG à côté du CPC) ; à droite,
  elle s'arrête après la colonne N-1 ; en bas, à la ligne d'ancrage (l'ESG ou un
  autre tableau imprimé dessous en est exclu). Les tableaux voisins sont donc
  exclus par leur position, jamais par leur titre.
- Une ligne est reconnue par son libellé approché (sans accents, sans espaces ni
  ponctuation, préfixe court toléré) et par l'ordre des lignes du modèle CGNC.
  Les numéros romains n'identifient jamais une ligne : les totaux I, II, IV, V,
  VIII et IX du CPC et les TOTAL I, II, III du bilan sont pris par leur rang.
- Un chiffre n'est retenu que si un calcul le confirme ; sinon il est « lu, non
  confirmé », avec la raison. La tolérance d'un calcul est d'une unité du dernier
  chiffre imprimé par terme arrondi : n centimes ou n unités de la page pour une
  somme de n termes.
- Force de la confirmation : forte (au moins deux calculs tiennent, dont un entre
  sous-totaux du modèle), moyenne (un calcul du modèle, ou deux calculs de détail),
  faible (une seule somme de lignes de détail, ou brut − amortissements = net seul).
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field

from .amounts import _AMOUNT, _to_float, after_detached_dash, is_clean_except_dashes, is_clean_zone
from .positions import AMBIGU, dash_kinds, segment

# Statuts d'un chiffre, colonne par colonne.
RETENU = "retenu"
NON_CONFIRME = "lu, non confirmé"
ABSENT = "absent"

FORTE, MOYENNE, FAIBLE = "forte", "moyenne", "faible"
MODELE, LIGNES = "modèle", "lignes"  # nature d'un calcul : entre sous-totaux, ou somme de détail

# Règles de lecture, enregistrées avec chaque chiffre.
REGLE_LIBELLE_DESSUS = "libellé sur la ligne précédente"
REGLE_CARACTERES_ESPACES = "caractères espacés recollés (à confirmer)"
REGLE_SUITE_CPC = "CPC en deux parties, raccordées par le résultat courant"

CIBLES = ("CA", "III", "VI", "VII", "X", "XI", "XII", "CP", "DF", "STK", "CLI", "FRN", "TRA", "TRP")
LIBELLES = {
    "CA": "Chiffre d'affaires", "III": "Résultat d'exploitation", "VI": "Résultat financier",
    "VII": "Résultat courant", "X": "Résultat non courant", "XI": "Résultat avant impôts",
    "XII": "Impôts sur les résultats", "CP": "Capitaux propres", "DF": "Dettes de financement",
    "STK": "Stocks", "CLI": "Clients et comptes rattachés", "FRN": "Fournisseurs et comptes rattachés",
    "TRA": "Trésorerie actif", "TRP": "Trésorerie passif",
}
ETAT = {**{k: "cpc" for k in ("CA", "III", "VI", "VII", "X", "XI", "XII")},
        **{k: "actif" for k in ("STK", "CLI", "TRA")},
        **{k: "passif" for k in ("CP", "DF", "FRN", "TRP")}}

_LETTRE = re.compile(r"[A-Za-zÀ-ÿ]")
# Préfixe toléré avant un libellé : numéro romain, lettre de rubrique, lettre d'un titre vertical.
_PREFIXE = r"^.{0,6}?"


def compact(text: str) -> str:
    """Libellé approché : minuscules sans accents, lettres et parenthèses seulement.

    Sans espaces, un libellé à caractères espacés (« R E S U L T A T ») se lit comme
    les autres.
    """
    ascii_text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z()]", "", ascii_text)


def _p(motif: str) -> re.Pattern:
    return re.compile(_PREFIXE + motif)


# Libellés (forme compacte). Variantes relevées sur le dev (docs/chiffres_cles.md, section 2).
# La lettre de rubrique s'écrit avec ou sans parenthèses (« Stocks F » : Cimar, Stokvis).
L = {
    "CA": _p(r"chiffres?daffaires"),
    "VM": _p(r"ventesdemarchandises"),
    "VB": _p(r"ventesdebiensetservices"),
    "III": _p(r"resultats?dexploitations?"),
    "VI": _p(r"resultats?financiers?"),
    "VII": _p(r"resultats?courants?"),
    "X": _p(r"resultats?noncourants?"),
    "XI": _p(r"resultats?avantimpots?"),
    "XII": _p(r"impots?surles(resultats?|societes|benefices)"),
    "XIII": _p(r"resultats?nets?(?!eninstance)"),
    # Parenthèse fermante facultative : souvent imprimée seule, hors du libellé (« TOTAL II (F+G+H+I »).
    "TOTAL": re.compile(r"^.{0,6}?total[ivx]*(\(.*)?$"),
    "TG": _p(r"totalgeneral|total(actif|passif)$"),
    "STK": _p(r"stocks?(\(?f\)?)?$"),
    "G": _p(r"creancesdelactifcirculant"),
    "CLI": _p(r"clientsetcomptesrattaches"),
    "H": _p(r"titres(et)?valeursdeplacement"),
    "ECA": _p(r"ecarts?deconversionactif"),
    "CP": _p(r"(totaldes)?capitauxpropres(\(?a\)?)?$"),
    "B": _p(r"capitauxpropresassimiles"),
    "DF": _p(r"dettesdefinancement(\(?c\)?)?$"),
    "D": _p(r"provisionsdurables"),
    "ECP": _p(r"ecarts?deconversionpassif"),
    "F": _p(r"dettesdupassifcirculant"),
    "FRN": _p(r"fournisseursetcomptesrattaches"),
    "PG": _p(r"autresprovisionspourrisques"),
    "TRESO": _p(r"tresorerie"),
}
# Lignes de détail nommées, pour les sommes dont les bornes ne sont pas des rubriques.
LIGNES_CP = [_p(m) for m in (r"capital(social|personnel)", r"primes?d", r"ecarts?dereevaluation",
                              r"reservelegale", r"autresreserves", r"reportanouveau",
                              r"resultats?nets?eninstance", r"resultats?nets?delexercice")]
MOINS_CP = _p(r"moi?ns")
LIGNES_DF = [_p(r"empruntsobligataires"), _p(r"autresdettesdefinancement")]
# Titres d'un bloc de trésorerie qui répètent le total (Cimar, Label'Vie, Microdata, Maroc Telecom).
TITRE_TRESO = _p(r"tresorerie")


@dataclass
class Montant:
    value: float
    x0: float
    x1: float
    centimes: bool


@dataclass
class Ligne:
    """Une ligne d'un état, dans la zone de son tableau."""

    page: int
    label: str
    cle: str  # libellé compact
    montants: list[Montant] | None  # None : séparation ambiguë
    top: float
    bottom: float
    regles: set[str] = field(default_factory=set)
    cols: dict[str, float | None] = field(default_factory=dict)  # colonne -> valeur
    x0: float = 0.0  # étendue horizontale des mots de la ligne
    x1: float = 0.0
    xs: dict[str, tuple[float, float]] = field(default_factory=dict)  # colonne -> position du montant
    y_libelle: float | None = None  # milieu vertical des mots du libellé
    y_montants: float | None = None  # milieu vertical des mots des montants

    @property
    def texte(self) -> str:
        m = "" if self.montants is None else " ".join(f"{a.value:.2f}" for a in self.montants)
        return f"{self.label} {m}".strip()


@dataclass
class Colonnes:
    """Position (x0, x1) de chaque colonne utile, prise sur la ligne d'ancrage."""

    spans: dict[str, tuple[float, float]]
    left: float
    right: float
    centimes: bool


@dataclass
class Colonne:
    """Un chiffre clé, pour une colonne (N ou N-1)."""

    valeur: float | None = None  # unité de la page ; None avec vide=True : cellule vide
    vide: bool = False
    statut: str = ABSENT
    calcul: str = ""  # calculs qui confirment, avec leur écart
    force: str = ""
    raison: str = ""
    echecs: str = ""  # calculs qui ne tiennent pas
    x: tuple[float, float] | None = None  # position horizontale du montant, en points


@dataclass
class ChiffreCle:
    code: str
    libelle: str
    etat: str
    page: int | None = None
    ligne: str = ""
    facteur: float = 1.0
    regles: str = ""
    zone: str = ""  # partie de la zone de l'état qui contient la ligne
    boite: tuple[float, float, float, float] | None = None  # (x0, haut, x1, bas) de la ligne, en points
    n: Colonne = field(default_factory=Colonne)
    n1: Colonne = field(default_factory=Colonne)


# --- Lecture des lignes -------------------------------------------------------------


def _cw(w: dict) -> float:
    return (w["x1"] - w["x0"]) / max(1, len(w["text"]))


def recolle(words: list[dict], regles: set[str]) -> list[dict]:
    """Recolle les mots sans lettres qui se touchent (écart sous un quart de chiffre).

    pdfplumber réunit normalement ces caractères ; s'il ne l'a pas fait (texte à
    caractères espacés, Stokvis p. 13), le montant serait illisible. Vu chez une
    seule société : à confirmer.
    """
    out: list[dict] = []
    for w in words:
        if (out and not _LETTRE.search(w["text"]) and not _LETTRE.search(out[-1]["text"])
                and w["x0"] - out[-1]["x1"] < 0.25 * min(_cw(w), _cw(out[-1]))):
            out[-1] = dict(out[-1], text=out[-1]["text"] + w["text"], x1=w["x1"])
            regles.add(REGLE_CARACTERES_ESPACES)
        else:
            out.append(dict(w))
    return out


def montants(zone: list[dict], regles: set[str]) -> list[Montant] | None:
    """Montants d'une zone de mots, avec leur position, ou None si la séparation est ambiguë.

    Même ordre que l'extraction principale : texte d'abord s'il est sans ambiguïté
    (point décimal compris), sinon sens des tirets par leur position, sinon
    séparation par la position des mots.
    """
    if not zone:
        return []
    text, spans = "", []
    for w in zone:
        start = len(text) + (1 if text else 0)
        text = f"{text} {w['text']}" if text else w["text"]
        spans.append((start, len(text), w))

    def par_texte(signes: list[bool] | None = None) -> list[Montant]:
        out = []
        it = iter(signes or [])
        flags = after_detached_dash(text) if signes is not None else []
        for k, m in enumerate(_AMOUNT.finditer(text)):
            ws = [w for s, e, w in spans if s < m.end() and e > m.start()]
            v = _to_float(m)
            if flags and flags[k] and next(it):
                v = -v
            out.append(Montant(v, ws[0]["x0"], ws[-1]["x1"], bool(re.search(r"[.,]\d{2}\)?$", m.group(0)))))
        return out

    if is_clean_zone(text):
        return par_texte()
    if is_clean_except_dashes(text):
        kinds = dash_kinds(zone, regles)
        if kinds == AMBIGU or len(kinds) != sum(after_detached_dash(text)):
            return None
        return par_texte(kinds)
    amounts = segment(zone, regles)
    if amounts == AMBIGU:
        return None
    return [Montant(a.value, a.x0, a.x1, a.centimes) for a in amounts]


def horizontaux(row: list[dict]) -> list[dict]:
    """Mots de la ligne sans les mots écrits verticalement (titres de marge, voir positions._words)."""
    return [w for w in row if not w.get("vertical")]


def segments(row: list[dict]) -> list[tuple[list[dict], list[dict]]]:
    """Découpe une ligne de la page en (mots du libellé, mots des montants), de gauche à droite.

    Un mot avec des lettres qui suit des montants commence un nouveau segment : sur une
    double page, chaque tableau a le sien. Seul un mot qui contient un chiffre est un
    montant : « + », « - », « ( » ou « +/- » entre deux mots du libellé appartiennent à sa
    formule (« TOTAL GÉNÉRAL I + II + III », « RÉSULTAT NET (XI - XII) »). Devant le premier
    montant, un tiret reste du côté des montants : signe ou cellule vide, la position décide.
    """
    out: list[tuple[list[dict], list[dict]]] = []
    lab: list[dict] = []
    num: list[dict] = []
    for w in horizontaux(row):
        if _LETTRE.search(w["text"]):
            if any(re.search(r"\d", x["text"]) for x in num):
                out.append((lab, num))
                lab, num = [], []
            else:
                lab += num  # ponctuation de la formule du libellé
                num = []
            lab.append(w)
        else:
            num.append(w)
    if lab or num:
        out.append((lab, num))
    return out


def _milieu(words: list[dict]) -> float | None:
    """Milieu vertical médian d'un groupe de mots."""
    ys = sorted((w["top"] + w.get("bottom", w["top"] + 8)) / 2 for w in words)
    return ys[len(ys) // 2] if ys else None


def _lignes(rows: list[list[dict]], page: int, left: float, right: float) -> list[Ligne]:
    """Lignes de la zone [left, right] de la page, libellé et montants."""
    out: list[Ligne] = []
    for row in rows:
        ws = [w for w in horizontaux(row) if left <= (w["x0"] + w["x1"]) / 2 <= right]
        if not ws:
            continue
        regles: set[str] = set()
        last = max((i for i, w in enumerate(ws) if _LETTRE.search(w["text"])), default=-1)
        lab = ws[:last + 1]
        zone = recolle(ws[last + 1:], regles)
        label = " ".join(w["text"] for w in lab)
        ligne = Ligne(page, label, compact(label), montants(zone, regles),
                      min(w["top"] for w in ws), max(w.get("bottom", w["top"] + 8) for w in ws), regles,
                      x0=min(w["x0"] for w in ws), x1=max(w["x1"] for w in ws),
                      y_libelle=_milieu(lab), y_montants=_milieu(zone))
        prev = out[-1] if out else None
        # Libellé imprimé seul, montants sur la ligne suivante sans libellé
        # (LafargeHolcim, Stokvis, Maroc Telecom).
        if (prev is not None and not ligne.cle and ligne.montants and prev.montants == []
                and prev.cle and ligne.top - prev.bottom < (prev.bottom - prev.top)):
            prev.montants, prev.bottom, prev.y_montants = ligne.montants, ligne.bottom, ligne.y_montants
            prev.x0, prev.x1 = min(prev.x0, ligne.x0), max(prev.x1, ligne.x1)
            prev.regles |= ligne.regles | {REGLE_LIBELLE_DESSUS}
            continue
        out.append(ligne)
    return out


# --- Ancrage des colonnes et de la zone ------------------------------------------------


def _egal(a: float, b: float) -> bool:
    return abs(a - b) < 0.005


def _amount_like(w: dict) -> bool:
    t = w["text"]
    return not _LETTRE.search(t) and (len(re.sub(r"\D", "", t)) >= 3 or bool(re.search(r",\d{2}", t)))


def ancre(rows: list[list[dict]], label: re.Pattern, n: float, n1: float | None,
          actif: bool = False) -> tuple[int, Colonnes] | None:
    """(indice de la ligne, colonnes) de la ligne d'ancrage : libellé et montants N, N-1 connus.

    Plusieurs lignes peuvent porter les mêmes montants : l'ESG imprimé à côté du CPC
    (SBM, Jet Contractors, Sothema) répète le résultat net, souvent plus haut sur la
    page. On garde, par position, le tableau qui a le plus de lignes chiffrées au-dessus
    de sa ligne d'ancrage : l'état complet, pas le tableau voisin.
    """
    candidats = ancres(rows, label, n, n1, actif)
    return candidats[0] if candidats else None


def ancres(rows, label, n, n1, actif=False) -> list[tuple[int, Colonnes]]:
    """Toutes les lignes d'ancrage possibles, la plus grande zone d'abord."""
    candidats = list(_ancres(rows, label, n, n1, actif))

    def taille(c):
        index, cols = c
        return sum(1 for ln in _lignes(rows[:index + 1], 0, cols.left, cols.right) if ln.montants)
    return sorted(candidats, key=taille, reverse=True)


def _ancres(rows, label, n, n1, actif):
    for index, row in enumerate(rows):
        for lab, num in segments(row):
            regles: set[str] = set()
            ms = montants(recolle(num, regles), regles)
            if not ms or not label.search(compact(" ".join(w["text"] for w in lab))):
                continue
            i = next((k for k, m in enumerate(ms) if _egal(m.value, n)), None)
            if i is None:
                continue
            j = next((k for k in range(i + 1, len(ms)) if n1 is not None and _egal(ms[k].value, n1)), None)
            if n1 is not None and j is None:
                continue
            spans = {"N": (ms[i].x0, ms[i].x1)}
            last = i
            if j is not None:
                spans["N-1"] = (ms[j].x0, ms[j].x1)
                last = j
            brut_amort = i >= 2 and abs(ms[i - 2].value - ms[i - 1].value - n) < 0.005
            if not actif and brut_amort:
                continue  # ligne de l'actif (brut, amortissements, net) : pas celle du passif
            if actif:
                if not brut_amort:
                    continue
                spans["brut"] = (ms[i - 2].x0, ms[i - 2].x1)
                spans["amort"] = (ms[i - 1].x0, ms[i - 1].x1)
            x_label = lab[0]["x0"] if lab else ms[0].x0
            left = max((w["x1"] for r in rows for w in r if w["x1"] < x_label - 1 and _amount_like(w)),
                       default=0.0)
            nxt = ms[last + 1].x0 if last + 1 < len(ms) else None
            marge = 40.0 if nxt is None else min(40.0, (nxt - ms[last].x1) / 2)
            yield index, Colonnes(spans, left, ms[last].x1 + marge, ms[i].centimes)


def placer(lignes: list[Ligne], cols: Colonnes) -> None:
    """Range chaque montant dans la colonne dont il chevauche la position."""
    for ligne in lignes:
        ligne.cols = {c: None for c in cols.spans}
        for m in ligne.montants or []:
            hits = [c for c, (x0, x1) in cols.spans.items() if m.x0 < x1 and x0 < m.x1]
            if len(hits) == 1:
                ligne.cols[hits[0]] = m.value
                ligne.xs[hits[0]] = (m.x0, m.x1)


# --- Zones des trois états -----------------------------------------------------------


@dataclass
class Zone:
    lignes: list[Ligne]
    cols: Colonnes
    regles: set[str] = field(default_factory=set)
    raison: str = ""
    ids: set = field(default_factory=set)  # (page, gauche, droite) des parties de la zone


def zone_bilan(rows: list[list[dict]], page: int, n: float, n1: float | None,
               actif: bool) -> Zone | None:
    found = ancre(rows, L["TG"], n, n1, actif)
    if found is None:
        return None
    index, cols = found
    lignes = _lignes(rows[:index + 1], page, cols.left, cols.right)
    # Portrait avec un autre état au-dessus : on commence après son total général.
    starts = [k for k, ln in enumerate(lignes[:-1]) if L["TG"].search(ln.cle) and ln.montants]
    if starts:
        lignes = lignes[starts[-1] + 1:]
    placer(lignes, cols)
    return Zone(lignes, cols, ids={(page, cols.left, cols.right)})


# Rubriques du modèle, numéro romain et « total des » tolérés devant ; pas « autres produits
# d'exploitation » (ESG).
PRODUITS_EXPLOITATION = re.compile(r"^[ivx]{0,4}(totaldes)?produitsdexploitation(\(.*)?$")
CHARGES_EXPLOITATION = re.compile(r"^[ivx]{0,4}(totaldes)?chargesdexploitation(\(.*)?$")
SANS_EXPLOITATION = "ancre du CPC refusée : zone sans les totaux des produits et des charges d'exploitation"


def exploitation(lignes: list[Ligne]) -> bool:
    """Vrai si la zone porte les produits et les charges d'exploitation, avec leurs totaux.

    C'est ce qui distingue le CPC de l'ESG (état des soldes de gestion) imprimé à côté,
    qui répète le résultat net : l'ESG n'a pas ces deux rubriques. Chacune doit être
    suivie de sa ligne « TOTAL » avant la rubrique suivante, ou porter elle-même ses
    montants. La présence du total suffit, même si ses montants sont illisibles.
    """
    stop = _find(lignes, L["III"])
    stop = len(lignes) if stop is None else stop
    p = next((i for i in range(stop) if PRODUITS_EXPLOITATION.search(lignes[i].cle)), None)
    c = next((i for i in range((p or 0) + 1, stop) if CHARGES_EXPLOITATION.search(lignes[i].cle)), None)
    if p is None or c is None:
        return False

    def total(i, j):
        return lignes[i].montants != [] or any(
            L["TOTAL"].search(ln.cle) and not L["TG"].search(ln.cle) for ln in lignes[i + 1:j])
    return total(p, c) and total(c, stop)


def zone_cpc(rows_of, page: int, n: float, n1: float | None) -> Zone | None:
    """Zone du CPC : de son début à la ligne du résultat net. rows_of(page) donne les lignes de mots.

    Si la partie du résultat net ne contient pas le résultat d'exploitation, le CPC est
    coupé (Cimar, Microdata, Stokvis) : la première partie est cherchée à gauche sur la
    même page, puis sur la page précédente, par la ligne du résultat courant répétée en
    tête de la seconde partie, dont elle porte les mêmes montants.

    Sécurité : une ancre dont la zone (première partie comprise) ne porte pas les totaux
    des produits et des charges d'exploitation est refusée (voir exploitation) ; la
    suivante est essayée. Sans ancre acceptée, la zone est vide, avec la raison.
    """
    rows = rows_of(page)
    candidats = ancres(rows, L["XIII"], n, n1)
    if not candidats:
        return None
    for index, cols in candidats:
        zone = _zone_cpc(rows_of, rows, page, index, cols)
        if exploitation(zone.lignes):
            return zone
    return Zone([], candidats[0][1], raison=SANS_EXPLOITATION)


def _zone_cpc(rows_of, rows, page, index, cols) -> Zone:
    lignes = _lignes(rows[:index + 1], page, cols.left, cols.right)
    starts = [k for k, ln in enumerate(lignes[:-1]) if L["TG"].search(ln.cle) and ln.montants]
    if starts:
        lignes = lignes[starts[-1] + 1:]
    placer(lignes, cols)
    zone = Zone(lignes, cols, ids={(page, cols.left, cols.right)})
    if any(L["III"].search(ln.cle) for ln in lignes):
        return zone
    vii = next((ln for ln in lignes if L["VII"].search(ln.cle) and ln.cols.get("N") is not None), None)
    if vii is None:
        zone.raison = "CPC coupé : première partie introuvable (pas de résultat courant répété)"
        return zone
    autres = [(page, [[w for w in r if w["x1"] <= cols.left] for r in rows])]
    if page > 1:
        autres.append((page - 1, rows_of(page - 1)))
    for p, rs in autres:
        rs = [r for r in rs if r]
        got = ancre(rs, L["VII"], vii.cols["N"], vii.cols.get("N-1"))
        if got is None:
            continue
        k, cols1 = got
        avant = _lignes(rs[:k + 1], p, cols1.left, cols1.right)
        placer(avant, cols1)
        # La ligne répétée de la seconde partie est retirée : la première partie la porte.
        zone.lignes = avant + [ln for ln in lignes if ln is not vii]
        zone.ids.add((p, cols1.left, cols1.right))
        zone.regles.add(REGLE_SUITE_CPC)
        return zone
    zone.raison = "CPC coupé : première partie introuvable"
    return zone


# --- Repérage des lignes par libellé et par ordre ------------------------------------


def _find(lignes: list[Ligne], motif: re.Pattern, start: int = 0, stop: int | None = None) -> int | None:
    """Première ligne du libellé qui porte des montants ; à défaut, la première sans montant
    (rubrique vide : ses cellules sont vides)."""
    stop = len(lignes) if stop is None else stop
    hits = [i for i in range(start, stop) if motif.search(lignes[i].cle)]
    return next((i for i in hits if lignes[i].montants != []), hits[0] if hits else None)


def _totaux(lignes: list[Ligne], start: int, stop: int) -> list[int]:
    """Lignes « TOTAL » (suivi seulement d'un numéro et d'une formule) avec montants, dans l'ordre."""
    return [i for i in range(start, stop)
            if L["TOTAL"].search(lignes[i].cle) and not L["TG"].search(lignes[i].cle)
            and lignes[i].montants]


def reperer_cpc(lignes: list[Ligne]) -> dict[str, int | None]:
    pos: dict[str, int | None] = {}
    pos["XIII"] = len(lignes) - 1 if lignes else None
    pos["III"] = _find(lignes, L["III"])
    pos["VI"] = _find(lignes, L["VI"], (pos["III"] or 0) + 1) if pos["III"] is not None else None
    pos["VII"] = _find(lignes, L["VII"], (pos["VI"] or 0) + 1) if pos["VI"] is not None else None
    pos["X"] = _find(lignes, L["X"], (pos["VII"] or 0) + 1) if pos["VII"] is not None else None
    pos["XI"] = _find(lignes, L["XI"], (pos["X"] or 0) + 1) if pos["X"] is not None else None
    pos["XII"] = _find(lignes, L["XII"], (pos["XI"] or 0) + 1) if pos["XI"] is not None else None
    stop_ca = pos["III"] if pos["III"] is not None else len(lignes)
    pos["CA"] = _find(lignes, L["CA"], 0, stop_ca)
    pos["VM"] = _find(lignes, L["VM"], 0, stop_ca)
    pos["VB"] = _find(lignes, L["VB"], 0, stop_ca)
    # Totaux par leur rang entre deux résultats : produits puis charges.
    for a, b, (p, c) in ((None, "III", ("I", "II")), ("III", "VI", ("IV", "V")), ("VII", "X", ("VIII", "IX"))):
        lo = 0 if a is None else pos[a]
        hi = pos[b]
        pos[p] = pos[c] = None
        if lo is None or hi is None:
            continue
        t = _totaux(lignes, lo + (0 if a is None else 1), hi)
        if len(t) == 2:
            pos[p], pos[c] = t
    return pos


def reperer_actif(lignes: list[Ligne]) -> dict[str, int | None]:
    pos: dict[str, int | None] = {"TG": len(lignes) - 1 if lignes else None}
    t = _totaux(lignes, 0, len(lignes) - 1)
    pos["TI"], pos["TII"], pos["TRA"] = (t[0], t[1], t[2]) if len(t) == 3 else (None, None, None)
    lo = (pos["TI"] or 0) + 1 if pos["TI"] is not None else 0
    hi = pos["TII"] if pos["TII"] is not None else len(lignes)
    pos["STK"] = _find(lignes, L["STK"], lo, hi)
    pos["G"] = _find(lignes, L["G"], (pos["STK"] or lo), hi)
    pos["CLI"] = _find(lignes, L["CLI"], pos["G"] + 1, hi) if pos["G"] is not None else None
    pos["H"] = _find(lignes, L["H"], (pos["G"] or lo), hi)
    pos["ECA"] = _find(lignes, L["ECA"], (pos["G"] or lo), hi)
    return pos


def reperer_passif(lignes: list[Ligne]) -> dict[str, int | None]:
    pos: dict[str, int | None] = {"TG": len(lignes) - 1 if lignes else None}
    t = _totaux(lignes, 0, len(lignes) - 1)
    pos["TI"], pos["TII"], pos["TRP"] = (t[0], t[1], t[2]) if len(t) == 3 else (None, None, None)
    hi = pos["TI"] if pos["TI"] is not None else len(lignes)
    pos["CP"] = _find(lignes, L["CP"], 0, hi)
    pos["B"] = _find(lignes, L["B"], 0, hi)
    pos["DF"] = _find(lignes, L["DF"], 0, hi)
    pos["D"] = _find(lignes, L["D"], (pos["DF"] or 0), hi)
    pos["ECP"] = _find(lignes, L["ECP"], (pos["DF"] or 0), hi)
    lo = pos["TI"] + 1 if pos["TI"] is not None else 0
    hi2 = pos["TII"] if pos["TII"] is not None else len(lignes)
    pos["F"] = _find(lignes, L["F"], lo, hi2)
    pos["FRN"] = _find(lignes, L["FRN"], (pos["F"] or lo), hi2)
    pos["PG"] = _find(lignes, L["PG"], (pos["F"] or lo), hi2)
    pos["ECPC"] = _find(lignes, L["ECP"], (pos["PG"] or pos["F"] or lo), hi2)
    return pos


# --- Calculs de contrôle ----------------------------------------------------------------


@dataclass
class Calcul:
    texte: str
    nature: str  # MODELE ou LIGNES ou « ligne » (brut − amortissements = net)
    termes: list[str]  # codes concernés (confirmés ensemble si le calcul tient)
    ecart: float
    tolerance: float
    sans_libelle: bool = False  # somme de bloc avec un montant sur une ligne sans libellé

    @property
    def tient(self) -> bool:
        return abs(self.ecart) <= self.tolerance + 1e-9


def _val(lignes, pos, code, col):
    """(trouvée, valeur) : une rubrique facultative absente compte pour zéro, comme une cellule vide."""
    i = pos.get(code)
    if i is None:
        return False, 0.0
    v = lignes[i].cols.get(col)
    return True, 0.0 if v is None else v


def _somme_bloc(lignes, i, j, col, exclure=None) -> tuple[float, int, bool] | None:
    """(somme, nombre de lignes, montant sans libellé) des lignes strictement entre i et j, ou None.

    Tous les montants entre les deux rubriques comptent, même sur une ligne sans libellé :
    chez SBM p. 67, une lettre du titre vertical ouvre la ligne des mots, les montants des
    « Comptes d'associés » la rejoignent et leur libellé, 3,1 pt plus bas que la lettre,
    en ouvre une autre. Le troisième terme dit si une telle ligne porte un montant dans
    cette colonne (voir SANS_LIBELLE dans extraire).
    """
    if i is None or j is None or j <= i + 1:
        return None
    s, n, sans = 0.0, 0, False
    for ln in lignes[i + 1:j]:
        if ln.montants is None:
            return None
        if not ln.montants or (exclure and ln.cle and exclure.search(ln.cle)):
            continue
        s += ln.cols.get(col) or 0.0
        n += 1
        sans = sans or (not ln.cle and ln.cols.get(col) is not None)
    return (s, n, sans) if n else None


def calculs(z: dict[str, Zone], pos: dict[str, dict], col: str) -> list[Calcul]:
    out: list[Calcul] = []

    def eq(etat, texte, nature, lhs, termes, requis=None, signes=None):
        zone = z.get(etat)
        if zone is None:
            return
        lignes, p = zone.lignes, pos[etat]
        unite = 0.01 if zone.cols.centimes else 1.0
        found, left = _val(lignes, p, lhs, col)
        if not found:
            return
        requis = termes if requis is None else requis
        total = 0.0
        for k, t in enumerate(termes):
            ok, v = _val(lignes, p, t, col)
            if not ok and t in requis:
                return
            total += (signes[k] if signes else 1) * v
        out.append(Calcul(texte, nature, [lhs] + [t for t in termes if p.get(t) is not None],
                          round(left - total, 2), unite * len(termes)))

    eq("cpc", "III = I − II", MODELE, "III", ["I", "II"], signes=[1, -1])
    eq("cpc", "VI = IV − V", MODELE, "VI", ["IV", "V"], signes=[1, -1])
    eq("cpc", "VII = III + VI", MODELE, "VII", ["III", "VI"])
    eq("cpc", "X = VIII − IX", MODELE, "X", ["VIII", "IX"], signes=[1, -1])
    eq("cpc", "XI = VII + X", MODELE, "XI", ["VII", "X"])
    eq("cpc", "XIII = XI − XII", MODELE, "XIII", ["XI", "XII"], signes=[1, -1])
    if "cpc" in z and (pos["cpc"].get("VM") is not None or pos["cpc"].get("VB") is not None):
        eq("cpc", "CA = ventes de marchandises + ventes de biens et services", LIGNES, "CA",
           ["VM", "VB"], requis=[])
    eq("actif", "TOTAL II actif = F + G + H + I", MODELE, "TII", ["STK", "G", "H", "ECA"],
       requis=["STK", "G"])
    eq("actif", "TOTAL GÉNÉRAL actif = I + II + III", MODELE, "TG", ["TI", "TII", "TRA"])
    eq("passif", "TOTAL I passif = A + B + C + D + E", MODELE, "TI", ["CP", "B", "DF", "D", "ECP"],
       requis=["CP"])
    eq("passif", "TOTAL II passif = F + G + H", MODELE, "TII", ["F", "PG", "ECPC"], requis=["F"])
    eq("passif", "TOTAL GÉNÉRAL passif = I + II + III", MODELE, "TG", ["TI", "TII", "TRP"])

    def bloc(etat, code, texte, i, j, exclure=None, aussi=()):
        zone = z.get(etat)
        if zone is None or i is None:
            return
        lignes = zone.lignes
        s = _somme_bloc(lignes, i, j, col, exclure)
        if s is None:
            return
        v = lignes[i].cols.get(col) if code not in ("TRA", "TRP") else lignes[j].cols.get(col)
        v = 0.0 if v is None else v
        unite = 0.01 if zone.cols.centimes else 1.0
        termes = [code] + [a for a in aussi if pos[etat].get(a) is not None
                           and (i < pos[etat][a] < j)]
        out.append(Calcul(f"{texte} = somme de ses {s[1]} lignes", LIGNES, termes,
                          round(v - s[0], 2), unite * s[1], sans_libelle=s[2]))

    if "actif" in z:
        p = pos["actif"]
        nxt = lambda k, *cands: next((p[c] for c in cands if p.get(c) is not None and p[c] > (p[k] or -1)), None)
        bloc("actif", "STK", "Stocks (F)", p.get("STK"), nxt("STK", "G", "H", "ECA", "TII"))
        bloc("actif", "G", "Créances de l'actif circulant (G)", p.get("G"),
             nxt("G", "H", "ECA", "TII"), aussi=("CLI",))
        if p.get("TII") is not None and p.get("TRA") is not None:
            bloc("actif", "TRA", "Trésorerie-actif", p["TII"], p["TRA"], exclure=TITRE_TRESO)
    if "passif" in z:
        p = pos["passif"]
        nxt = lambda k, *cands: next((p[c] for c in cands if p.get(c) is not None and p[c] > (p[k] or -1)), None)
        bloc("passif", "F", "Dettes du passif circulant (F)", p.get("F"),
             nxt("F", "PG", "ECPC", "TII"), aussi=("FRN",))
        if p.get("TII") is not None and p.get("TRP") is not None:
            bloc("passif", "TRP", "Trésorerie-passif", p["TII"], p["TRP"], exclure=TITRE_TRESO)
        out.extend(_listes_passif(z["passif"], p, col))
    # brut − amortissements = net, colonne N, à l'actif.
    if col == "N" and "actif" in z:
        zone, p = z["actif"], pos["actif"]
        unite = 0.01 if zone.cols.centimes else 1.0
        for code in ("STK", "CLI", "TRA"):
            i = p.get(code)
            if i is None:
                continue
            c = zone.lignes[i].cols
            if c.get("brut") is None or c.get("N") is None:
                continue
            out.append(Calcul(f"{LIBELLES[code]} : brut − amortissements et provisions = net", "ligne",
                              [code], round(c["brut"] - (c.get("amort") or 0.0) - c["N"], 2), unite * 2))
    return out


def _listes_passif(zone: Zone, p: dict, col: str) -> list[Calcul]:
    """Capitaux propres et dettes de financement : somme de leurs lignes nommées."""
    out = []
    lignes = zone.lignes
    unite = 0.01 if zone.cols.centimes else 1.0
    i = p.get("CP")
    if i is not None:
        # Lignes avant le total ; s'il est en tête de bloc (Maroc Telecom), lignes après.
        if any(LIGNES_CP[0].search(ln.cle) for ln in lignes[:i]):
            bloc = lignes[:i]
        else:
            bloc = lignes[i + 1:p.get("B") or p.get("DF") or len(lignes)]
        s, n, ok = 0.0, 0, True
        for m in LIGNES_CP:
            hit = next((ln for ln in reversed(bloc) if m.search(ln.cle)), None)
            if hit is None:
                continue
            if hit.montants is None:
                ok = False
                break
            s += hit.cols.get(col) or 0.0
            n += 1
        for ln in bloc:
            if MOINS_CP.search(ln.cle) and ln.montants:
                s -= abs(ln.cols.get(col) or 0.0)
                n += 1
        if ok and n:
            v = lignes[i].cols.get(col) or 0.0
            out.append(Calcul(f"Capitaux propres (A) = somme de ses {n} lignes", LIGNES, ["CP"],
                              round(v - s, 2), unite * n))
    i = p.get("DF")
    if i is not None:
        hi = next((p[c] for c in ("D", "ECP", "TI") if p.get(c) is not None and p[c] > i), len(lignes))
        s, n, ok = 0.0, 0, True
        for m in LIGNES_DF:
            hit = next((ln for ln in lignes[i + 1:hi] if m.search(ln.cle)), None)
            if hit is None:
                continue
            if hit.montants is None:
                ok = False
                break
            s += hit.cols.get(col) or 0.0
            n += 1
        if ok and n:
            v = lignes[i].cols.get(col) or 0.0
            out.append(Calcul(f"Dettes de financement (C) = somme de ses {n} lignes", LIGNES, ["DF"],
                              round(v - s, 2), unite * n))
    return out


def _fmt(x: float) -> str:
    e, d = f"{abs(x):,.2f}".split(".")
    return ("−" if x < 0 else "") + e.replace(",", " ") + "," + d


def _force(tenus: list[Calcul]) -> str:
    """Forte : deux calculs au moins, dont un entre sous-totaux du modèle. Moyenne : un calcul
    du modèle, ou deux calculs de détail. Faible : un seul calcul de détail."""
    modele = any(k.nature == MODELE for k in tenus)
    if len(tenus) >= 2:
        return FORTE if modele else MOYENNE
    return MOYENNE if modele else FAIBLE


# --- Assemblage ---------------------------------------------------------------------------


@dataclass
class Ancres:
    """Totaux déjà confirmés par l'extraction principale, en unité de la page."""

    actif: tuple[int, float, float | None] | None = None  # (page, N, N-1)
    passif: tuple[int, float, float | None] | None = None
    cpc: tuple[int, float, float | None] | None = None
    facteur: dict[str, float] = field(default_factory=dict)
    raisons: dict[str, str] = field(default_factory=dict)


HORS_ZONE = "ligne hors de la zone du résultat net du CPC"
DECALEES = "lignes décalées"
SANS_LIBELLE = "montant sans libellé dans le bloc"


def pages_decalees(lignes: list[Ligne]) -> dict[int, str]:
    """Pages où un bloc de montants a glissé d'une ligne, avec la mesure.

    Sur chaque page, la hauteur de ligne est le pas médian entre deux lignes de montants
    consécutives ; l'écart d'une ligne est la distance verticale entre le milieu de ses
    montants et celui de son libellé. La page est décalée si au moins deux lignes
    consécutives s'écartent de plus d'une demi-hauteur de ligne. Une ligne isolée ne
    suffit pas : un libellé imprimé sur deux lignes porte ses montants entre les deux
    (Microdata p. 46, LabelVie p. 68, Stokvis p. 13). Une somme de bloc ne voit pas ce
    glissement si la première ligne du bloc est vide (Jet Contractors 2024 et 2025).
    """
    out: dict[int, str] = {}
    for page in sorted({ln.page for ln in lignes}):
        ls = [ln for ln in lignes if ln.page == page and ln.montants and ln.y_montants is not None]
        ys = sorted(ln.y_montants for ln in ls)
        pas = sorted(b - a for a, b in zip(ys, ys[1:]) if b - a > 1)
        if not pas:
            continue
        demi = pas[len(pas) // 2] / 2
        ecarts = [abs(ln.y_montants - ln.y_libelle) for ln in ls if ln.cle and ln.y_libelle is not None]
        suite, bloc, grands = 0, 0, []
        for e in ecarts:
            suite = suite + 1 if e > demi else 0
            bloc = max(bloc, suite)
            if e > demi:
                grands.append(e)
        if bloc >= 2:
            grands.sort()
            out[page] = (f"page {page} : {len(grands)} lignes à {_fmt(grands[len(grands) // 2]).rstrip('0').rstrip(',')}"
                         f" pt de leur libellé (médiane), demi-hauteur de ligne "
                         f"{_fmt(demi).rstrip('0').rstrip(',')} pt")
    return out


def _zone_de(ligne: Ligne, zone: Zone) -> str:
    """« page p, x a–b » de la partie de zone qui contient la ligne, ou "" si aucune.

    Pour le CPC, zone.ids ne contient que la zone de la ligne du résultat net et, si le
    CPC est coupé, sa première partie raccordée par le résultat courant.
    """
    for p, left, right in sorted(zone.ids):
        if ligne.page == p and left - 0.5 <= ligne.x0 and ligne.x1 <= right + 0.5:
            return f"page {p}, x {left:.0f}–{right:.0f}"
    return ""


def extraire(rows_of, ancres: Ancres) -> list[ChiffreCle]:
    """Les 14 chiffres clés. rows_of(page) : lignes de mots pdfplumber de la page."""
    zones: dict[str, Zone] = {}
    raisons = dict(ancres.raisons)
    for etat in ("actif", "passif", "cpc"):
        a = getattr(ancres, etat)
        if a is None:
            raisons.setdefault(etat, "total de l'état non confirmé")
            continue
        page, n, n1 = a
        z = (zone_cpc(rows_of, page, n, n1) if etat == "cpc"
             else zone_bilan(rows_of(page), page, n, n1, etat == "actif"))
        if z is None:
            raisons[etat] = "ligne d'ancrage introuvable dans les mots de la page"
            continue
        if not z.lignes:
            raisons[etat] = z.raison
            continue
        zones[etat] = z
    pos = {"cpc": reperer_cpc(zones["cpc"].lignes) if "cpc" in zones else {},
           "actif": reperer_actif(zones["actif"].lignes) if "actif" in zones else {},
           "passif": reperer_passif(zones["passif"].lignes) if "passif" in zones else {}}
    par_col = {col: calculs(zones, pos, col) for col in ("N", "N-1")}
    decalees = {etat: pages_decalees(z.lignes) for etat, z in zones.items()}

    out = []
    for code in CIBLES:
        etat = ETAT[code]
        c = ChiffreCle(code, LIBELLES[code], etat, facteur=ancres.facteur.get(etat, 1.0))
        zone = zones.get(etat)
        i = pos[etat].get(code) if zone else None
        if zone is None or i is None:
            raison = raisons.get(etat) or zone and zone.raison or "ligne introuvable"
            if zone is not None and not zone.raison:
                raison = "ligne introuvable"
            c.n.raison = c.n1.raison = raison
            out.append(c)
            continue
        ligne = zone.lignes[i]
        c.page, c.ligne = ligne.page, ligne.texte
        c.zone = _zone_de(ligne, zone)
        c.boite = (ligne.x0, ligne.top, ligne.x1, ligne.bottom)
        c.regles = " ; ".join(sorted(ligne.regles | zone.regles))
        for col, cc in (("N", c.n), ("N-1", c.n1)):
            if col not in zone.cols.spans:
                cc.raison = "colonne N-1 non identifiée"
                continue
            if ligne.montants is None:
                cc.raison = "séparation des montants ambiguë"
                continue
            v = ligne.cols.get(col)
            cc.valeur, cc.vide, cc.x = v, v is None, ligne.xs.get(col)
            mine = [k for k in par_col[col] if code in k.termes]
            tenus = [k for k in mine if k.tient]
            cc.echecs = "; ".join(f"{k.texte} : écart {_fmt(k.ecart)}" for k in mine if not k.tient)
            if tenus and etat == "cpc" and not c.zone:
                # Contrôle automatique : une valeur du CPC ne vient que de la zone du résultat net.
                cc.statut = NON_CONFIRME
                cc.raison = HORS_ZONE
            elif tenus and cc.vide and any(k.sans_libelle for k in tenus):
                # Sécurité : la cellule vide peut être celle dont le montant est imprimé sur
                # une ligne sans libellé du même bloc ; la somme tient quand même.
                cc.statut = NON_CONFIRME
                cc.raison = (f"{SANS_LIBELLE} ; calcul qui tenait : "
                             + "; ".join(f"{k.texte} : écart {_fmt(k.ecart)}" for k in tenus))
            elif tenus and _force(tenus) != FORTE and ligne.page in decalees[etat]:
                # Sécurité : sur une page aux lignes décalées, un seul calcul peut tenir avec
                # des montants rattachés à la ligne voisine. Seule la force « forte » reste.
                cc.statut = NON_CONFIRME
                cc.raison = (f"{DECALEES} ({decalees[etat][ligne.page]}) ; calcul qui tenait : "
                             + "; ".join(f"{k.texte} : écart {_fmt(k.ecart)}" for k in tenus))
            elif tenus:
                cc.statut = RETENU
                cc.calcul = "; ".join(f"{k.texte} : écart {_fmt(k.ecart)}" for k in tenus)
                cc.force = _force(tenus)
            else:
                cc.statut = NON_CONFIRME
                cc.raison = ("aucun calcul ne tient : " + cc.echecs) if mine else \
                    "aucun calcul possible (termes introuvables)"
        out.append(c)
    return out


# --- Depuis le résultat de l'analyse principale ----------------------------------------

_CONTROLES = {"actif": ("actif = passif", "actif N-1 = passif N-1"),
              "passif": ("actif = passif", "actif N-1 = passif N-1"),
              "cpc": ("résultat net bilan = CPC", "résultat net N-1 : bilan = CPC")}
_FIGURE = {"actif": "total_actif", "passif": "total_passif", "cpc": "resultat_net_cpc"}
_LECTURES_IMAGE = ("ocr-doctr", "ocr-qwen")


def ancres_de(figures: dict, checks: list[dict]) -> Ancres:
    """Ancres tirées des chiffres principaux (forme dict, comme dans le JSON de sortie).

    Un état n'est ancré que si son total est lu dans le texte (jamais par l'image) et
    confirmé par le contrôle principal de l'exercice ; la colonne N-1 seulement si le
    contrôle N-1 est OK.
    """
    ok = {c["name"]: c["status"] == "ok" for c in checks}
    out = Ancres()
    for etat, (c_n, c_n1) in _CONTROLES.items():
        v = figures.get(_FIGURE[etat])
        if not v or v.get("n") is None:
            out.raisons[etat] = "total de l'état non lu"
            continue
        if v.get("lecture") in _LECTURES_IMAGE:
            out.raisons[etat] = "état lu par l'image : hors du champ de F2"
            continue
        if not ok.get(c_n):
            out.raisons[etat] = f"contrôle « {c_n} » non OK"
            continue
        f = v.get("facteur") or 1.0
        n1 = v["n1"] / f if ok.get(c_n1) and v.get("n1") is not None else None
        setattr(out, etat, (v["page"], v["n"] / f, n1))
        out.facteur[etat] = f
    return out


def extraire_pdf(pdf_path, figures: dict, checks: list[dict]) -> list[ChiffreCle]:
    """Les 14 chiffres clés d'un rapport, d'après ses chiffres principaux déjà contrôlés."""
    from .positions import PositionReader
    reader = PositionReader(pdf_path)
    try:
        return extraire(reader.rows, ancres_de(figures, checks))
    finally:
        reader.close()
