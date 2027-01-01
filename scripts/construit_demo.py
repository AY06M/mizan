"""Page de démonstration fixe (étape D1) : site/index.html, site/donnees.js, site/extraits/.

Usage : python scripts/construit_demo.py

Analyse avec Mizan les 3 rapports du dev retenus pour la démonstration (data/raw/), puis écrit
dans site/donnees.js tout ce que la page affiche : contrôles principaux, chiffres clés,
indicateurs. Aucun chiffre de rapport n'est écrit à la main dans la page. Un chiffre absent ou
« lu, non confirmé » est écrit sans valeur, avec sa raison.

Chaque extrait d'image montre l'en-tête du tableau et la ligne lue, jamais la page entière.
Le montant est entouré par la page elle-même (rectangle placé sur l'extrait), pour N ou N-1.
"""

from __future__ import annotations

import io
import json
import re
import sys
from dataclasses import asdict
from pathlib import Path

import pdfplumber
import pypdfium2 as pdfium
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from mizan.chiffres_cles import LIBELLES, NON_CONFIRME, RETENU  # noqa: E402
from mizan.pipeline import analyse_report  # noqa: E402
from mizan.ratios import CALCULE, INDICATEURS, calculer  # noqa: E402

# Rapport -> cas montré et extrait affiché à l'ouverture (chiffre, exercice). Le texte du cas est
# dans la page ; ses chiffres viennent des données.
RAPPORTS = {"Cimar_RFA_2025.pdf": ("tout confirmé", "CA", "N"),
            "Maroc_Telecom_doc_enregistrement_universel_2020.pdf": ("ratio juste qui peut tromper", "TRP", "N"),
            "LafargeHolcim_RFA_2025.pdf": ("abstention", "CA", "N")}
AUTEUR = {"texte": "Projet personnel d'Aymen Ibnelhabib, élève ingénieur en IA et science des données "
                   "(EMSI Casablanca)"}
SITE = ROOT / "site"
EXTRAITS = SITE / "extraits"
DPI = 130
DEPOT = "https://github.com/AY06M/mizan"
CONTROLES = {"actif = passif": ("total_actif", "total_passif", "Total de l'actif", "Total du passif"),
             "résultat net bilan = CPC": ("resultat_net_bilan", "resultat_net_cpc",
                                          "Résultat net au bilan", "Résultat net au CPC")}
# En-tête de colonne d'un état CGNC : « Exercice », « Exercice précédent », « Brut », « Net »,
# « Totaux de l'exercice », une date de clôture ou une année.
ENTETE = re.compile(r"(?i)^(exercice|pr[ée]c[ée]dent|brut|net|totaux|amortissements|"
                    r"\d{2}/\d{2}/\d{4}|20\d\d|n|n-1)$")
MONTANT = re.compile(r"^[−(-]?[\d.,\u00a0\u202f]*\d[\d.,\u00a0\u202f)]*$")


def vrai_montant(texte: str) -> bool:
    # Un chiffre seul non nul, nu ou entre parenthèses (« 1 », « (1) »), numérote une colonne ou
    # renvoie à une note : ce n'est pas un montant. « 0 » en est un.
    return bool(MONTANT.match(texte)) and not re.fullmatch(r"\(?[1-9]\)?", texte)

# Formules en mots et composants de chaque indicateur (codes des chiffres clés ; RN : résultat net
# du CPC, chiffre principal confirmé par le contrôle bilan = CPC).
FORMULES = {"marge d'exploitation": ("résultat d'exploitation ÷ chiffre d'affaires", ["III", "CA"]),
            "marge nette": ("résultat net ÷ chiffre d'affaires", ["RN", "CA"]),
            "dettes de financement / capitaux propres": ("dettes de financement ÷ capitaux propres", ["DF", "CP"]),
            "trésorerie nette": ("trésorerie actif − trésorerie passif", ["TRA", "TRP"]),
            "créances clients en jours de CA": ("créances clients ÷ chiffre d'affaires × 360", ["CLI", "CA"])}

# Mesures et limites reprises de la documentation, écrites pour qui ne connaît pas le projet
# (résultats défavorables compris). tests/test_demo.py vérifie que chaque nombre cité figure
# dans le document source.
MESURES = [
    ("Premier passage sur 46 rapports que l'outil n'avait jamais vus : Mizan a confirmé que le total de "
     "l'actif égale celui du passif pour 31/46 rapports, et que le résultat net du bilan égale celui du "
     "compte de produits et charges pour 28/46. Pour les autres, il a écrit « non vérifiable », sauf 3 "
     "échecs du contrôle.", "docs/evaluation.md"),
    ("Chiffres clés, sur les rapports de test dont les deux contrôles sont confirmés : 535/672 chiffres "
     "retenus (79,6 %). 60 chiffres retenus tirés au hasard, comparés à l'œil aux pages des rapports : "
     "60/60 justes. Cela n'exclut pas un taux d'erreur allant jusqu'à environ 5 %.", "docs/evaluation.md"),
    ("La plupart des rapports de test avaient été gardés d'une version à l'autre parce qu'ils réussissaient "
     "les contrôles, ce qui flatte ces scores.", "docs/evaluation.md"),
    ("Les trois rapports de cette page font partie de ceux qui ont servi à mettre l'outil au point : ils "
     "montrent comment il fonctionne, pas sa fiabilité.", "docs/evaluation.md"),
    ("Indicateurs : comparés à un calcul indépendant sur 8 rapports de mise au point, 0 faux sur 185 "
     "valeurs ; pas encore mesurés sur des rapports nouveaux.", "docs/ratios.md"),
]
LIMITES = [
    ("Comptes sociaux au format comptable marocain (CGNC) seulement : ni comptes consolidés, ni banques, "
     "assurances ou sociétés de financement.", "README.md"),
    ("Seuls le total du bilan, le résultat net et 14 chiffres clés sont extraits.", "README.md"),
    ("Rapports scannés (pages en image, sans texte) : dans les tests, la lecture par l'image n'a réussi que "
     "sur 1 vrai scan sur 4. Elle est lente et échoue sur les scans flous ou inclinés.", "docs/evaluation.md"),
    ("Certaines présentations du compte de produits et charges ne sont pas reconnues : chez AFG, MOX, "
     "Sonasid, TGCC et Total, 70 valeurs n'ont pas été lues.", "docs/evaluation.md"),
    ("Les indicateurs supposent un exercice de 12 mois. Les créances clients sont en général toutes taxes "
     "comprises, le chiffre d'affaires hors taxes : le nombre de jours n'est pas un délai de paiement.",
     "docs/ratios.md"),
    ("Mizan ne dit pas si un chiffre est bon ou mauvais : aucun seuil, aucun jugement.", "docs/ratios.md"),
    ("Petits échantillons : 28 rapports de mise au point, 28 de test ; 224 chiffres clés vérifiés à la main "
     "sur 8 rapports.", "docs/evaluation.md"),
]


def nom_rapport(fichier: str) -> str:
    if "RFA" in fichier:
        return "rapport financier annuel"
    if "enregistrement_universel" in fichier:
        return "document d'enregistrement universel"
    return "rapport annuel"


def bornes_zone(c: dict) -> tuple[float, float]:
    m = re.search(r"x (\d+)–(\d+)", c.get("zone") or "")
    if m:
        return float(m.group(1)), float(m.group(2))
    return c["boite"][0], c["boite"][2]


def bande_entete(mots: list[dict], haut_ligne: float, xs: list[tuple[float, float]],
                 gauche: float, droite: float, label_droite: float) -> tuple[float, float] | None:
    """Bande verticale de l'en-tête des colonnes : mots d'en-tête au-dessus de la ligne, placés
    au-dessus d'une colonne de montants lue. None si rien n'est trouvé."""
    def sur_colonne(w):
        return any(w["x0"] < x1 + 25 and w["x1"] > x0 - 25 for x0, x1 in xs)
    cands = [w for w in mots if w["bottom"] < haut_ligne and gauche - 5 <= w["x0"] <= droite + 5
             and ENTETE.match(w["text"].strip(" :.()")) and sur_colonne(w)]
    if not cands:
        return None
    bas = max(w["bottom"] for w in cands)
    bloc = [w for w in cands if w["bottom"] >= bas - 50]
    haut = min(w["top"] for w in bloc)
    # Fin de la colonne des libellés : premier montant du tableau, entre l'en-tête et la ligne lue
    # (la ligne lue peut n'avoir de montant que dans les dernières colonnes).
    label_droite = min([label_droite] + [w["x0"] for w in mots if bas < w["top"] and w["bottom"] < haut_ligne + 1
                                         and gauche <= w["x0"] <= droite and vrai_montant(w["text"])])
    # Étend la bande, vers le haut et vers le bas, aux mots sans montant qui la touchent (titres de
    # colonnes sur plusieurs lignes : « Opérations » au-dessus, « précédents » en dessous), sans
    # atteindre la ligne lue ni dépasser 90 pt de hauteur.
    # Seuls comptent les mots placés au-dessus des colonnes de montants (pas ceux de la colonne
    # des libellés : titre de page, rubriques du tableau), hors des rangées qui portent un montant.
    # Un chiffre seul, non nul (« 1 », « 2 », « 4 »), numérote les colonnes dans les modèles CGNC :
    # ce n'est pas un montant, la rangée reste dans l'en-tête.
    montants = [w for w in mots if w["x0"] > label_droite - 2 and w["bottom"] < haut_ligne - 1
                and vrai_montant(w["text"])]

    def sur_rangee_chiffree(w):
        return any(min(w["bottom"], m["bottom"]) - max(w["top"], m["top"]) > 0.5 * (w["bottom"] - w["top"])
                   for m in montants)
    dans = [w for w in mots if label_droite - 2 < w["x0"] <= droite + 5 and w["bottom"] < haut_ligne - 1
            and not vrai_montant(w["text"]) and not sur_rangee_chiffree(w)]
    while True:
        proches = [w for w in dans if w["top"] < bas + 7 and w["bottom"] > haut - 7]
        h2 = min([haut] + [w["top"] for w in proches])
        b2 = max([bas] + [w["bottom"] for w in proches])
        if (h2, b2) == (haut, bas) or b2 - h2 > 90:
            break
        haut, bas = h2, b2
    # Marges : 6 pt au-dessus, 4 pt en dessous, réduites de moitié de l'écart au texte voisin
    # (pas de bout de titre ni de rangée rogné au bord de l'extrait).
    zone = [w for w in mots if gauche - 5 <= w["x0"] <= droite + 5]
    au_dessus = [haut - w["bottom"] for w in zone if w["bottom"] <= haut]
    en_dessous = [w["top"] - bas for w in zone if w["top"] >= bas and w["top"] < haut_ligne - 1]
    m_haut = min([6.0] + [e / 2 for e in au_dessus])
    m_bas = min([4.0] + [e / 2 for e in en_dessous])
    return haut - m_haut, min(bas + m_bas, haut_ligne - 2)


def rangees(mots: list[dict]) -> list[tuple[float, float]]:
    """Rangées de texte (haut, bas), de haut en bas : mots qui se chevauchent verticalement."""
    out: list[list[float]] = []
    for w in sorted(mots, key=lambda w: w["top"]):
        if out and w["top"] < out[-1][1] - 1:
            out[-1][1] = max(out[-1][1], w["bottom"])
        else:
            out.append([w["top"], w["bottom"]])
    return [tuple(r) for r in out]


def colonnes_de_page(chiffres: list[dict]) -> dict[tuple[int, str], tuple[float, float]]:
    """Position habituelle de chaque colonne (page, « n » ou « n1 ») : bord droit médian et largeur
    médiane des montants lus sur la même page. Sert à entourer une case vide, qui n'a pas de
    montant à situer : les montants d'un état CGNC sont alignés à droite dans leur colonne."""
    par: dict[tuple[int, str], list[tuple[float, float]]] = {}
    for c in chiffres:
        for k in ("n", "n1"):
            if c.get("page") and c[k].get("x") and not c[k].get("vide"):
                par.setdefault((c["page"], k), []).append(tuple(c[k]["x"]))
    out = {}
    for cle, xs in par.items():
        droites = sorted(b for _, b in xs)
        largeurs = sorted(b - a for a, b in xs)
        d, l = droites[len(droites) // 2], largeurs[len(largeurs) // 2]
        out[cle] = (d - l, d)
    return out


def extrait(doc, plumber, c: dict, nom: str, cols_page: dict | None = None) -> dict | None:
    """Écrit l'extrait (en-tête entier, puis la ligne lue avec une ligne au-dessus et une en
    dessous) et renvoie la position de chaque montant, en fractions de l'image."""
    if not c.get("boite") or not c.get("page"):
        return None
    p = c["page"]
    largeur, hauteur = doc[p - 1].get_size()
    x0, top, x1, bottom = c["boite"]
    if x0 < 0 or top < 0 or x1 > largeur or bottom > hauteur:
        return None  # couche texte décalée : pas d'extrait
    # À gauche, le début du libellé de la ligne (la zone peut commencer au bord de la page,
    # avec un titre de marge) ; à droite, le bord de la zone, pour montrer toutes les colonnes.
    _, droite = bornes_zone(c)
    gauche, droite = max(0, x0 - 8), min(largeur, max(droite, x1) + 6)
    xs = [tuple(col["x"]) for col in (c["n"], c["n1"]) if col.get("x")]
    if not xs:
        xs = [((gauche + droite) / 2, droite)]
    mots = plumber.pages[p - 1].extract_words(keep_blank_chars=False)
    # Fin de la colonne des libellés : premier montant de la ligne lue.
    sur_ligne = [w for w in mots if w["top"] < bottom - 1 and w["bottom"] > top + 1
                 and gauche <= w["x0"] <= droite and MONTANT.match(w["text"])]
    label_droite = min((w["x0"] for w in sur_ligne), default=(gauche + droite) / 2)
    entete = bande_entete(mots, top, xs, gauche, droite, label_droite)
    s = DPI / 72
    image = doc[p - 1].render(scale=s).to_pil().convert("L")

    # Une rangée de texte entière au-dessus et en dessous de la ligne lue (au plus 40 pt plus loin).
    rs = rangees([w for w in mots if gauche - 5 <= w["x0"] <= droite + 5])
    dessus = [r for r in rs if r[1] <= top + 1 and r[0] < top - 1 and top - r[0] <= 40]
    dessous = [r for r in rs if r[0] >= bottom - 1 and r[1] > bottom + 1 and r[1] - bottom <= 40]
    # Marge : 3 pt, ou moins si la rangée suivante est plus proche (pas de texte rogné au bord).
    def marge(r, voisines):
        ecarts = [max(0.0, (v[0] - r[1]) if v[0] >= r[1] else (r[0] - v[1])) / 2 for v in voisines]
        return min([3.0] + ecarts)
    avant = [r for r in rs if dessus and r[1] <= dessus[-1][0] + 1 and r != dessus[-1]]
    apres = [r for r in rs if dessous and r[0] >= dessous[0][1] - 1 and r != dessous[0]]
    h_ctx = min(top - 4, dessus[-1][0] - marge(dessus[-1], avant[-1:])) if dessus else top - 4
    b_ctx = max(bottom + 4, dessous[0][1] + marge(dessous[0], apres[:1])) if dessous else bottom + 4
    # En-tête collé au contexte (ligne lue juste sous l'en-tête) : une seule bande.
    if entete and entete[1] >= h_ctx - 3:
        bandes = [(entete[0], b_ctx)]
    else:
        bandes = [entete, (h_ctx, b_ctx)] if entete else [(h_ctx, b_ctx)]

    def bande(a, b):
        return image.crop((int(gauche * s), int(a * s), int(droite * s), int(b * s)))
    morceaux = [bande(*b) for b in bandes]
    sep = 6
    h = sum(m.height for m in morceaux) + sep * (len(morceaux) - 1)
    out = Image.new("L", (morceaux[0].width, h), 255)
    y = 0
    for k, m in enumerate(morceaux):
        out.paste(m, (0, y))
        y += m.height
        if k < len(morceaux) - 1:
            for xx in range(0, out.width, 6):  # pointillé entre l'en-tête et la ligne
                out.putpixel((xx, y + sep // 2), 170)
            y += sep
    # Ligne lue dans l'image : décalage de la dernière bande, plus sa position dans la bande.
    y_ligne = h - morceaux[-1].height + (top - 2 - bandes[-1][0]) * s
    h_ligne = (bottom - top + 4) * s
    buf = io.BytesIO()
    out.quantize(colors=32).save(buf, format="PNG", optimize=True)
    (EXTRAITS / nom).write_bytes(buf.getvalue())
    vert = {"y": round(y_ligne / h, 4), "h": round(h_ligne / h, 4)}

    def cadre(col, k):
        if col["statut"] != RETENU:
            return None
        x = col.get("x") or (col.get("vide") and (cols_page or {}).get((p, k)))
        if not x:
            return None
        a, b = x
        return {"x": round((a - gauche - 4) * s / out.width, 4),
                "l": round((b - a + 8) * s / out.width, 4), **vert, "vide": bool(col.get("vide"))}
    return {"fichier": f"extraits/{nom}", "largeur": out.width, "hauteur": h,
            "entete": entete is not None, "N": cadre(c["n"], "n"), "N-1": cadre(c["n1"], "n1"),
            # Ligne entière, entourée quand aucun montant n'est retenu (chiffre refusé).
            "ligne": {"x": 0.003, "l": 0.994, **vert}}


def colonne(col: dict, facteur: float) -> dict:
    statut = col["statut"]
    d = {"statut": statut, "force": col.get("force") or None}
    if statut == RETENU:
        d.update(valeur_dh=None if col["vide"] else col["valeur"] * facteur, vide=bool(col["vide"]),
                 calcul=col.get("calcul") or "")
    else:
        d.update(valeur_dh=None, vide=False,
                 raison=col.get("raison") or ("lu, non confirmé" if statut == NON_CONFIRME else "absent"))
        if statut == NON_CONFIRME and col.get("echecs"):
            d["raison"] = f"{d['raison']} ; {col['echecs']}" if col.get("raison") else col["echecs"]
    return d


def valeur_principale(v: dict | None, ex: str):
    if not v:
        return None
    x = v["n"] if ex == "N" else v["n1"]
    return {"valeur_dh": x, "page": v["page"]} if x is not None else None


def rapport(fichier: str, cas: str, preuve: tuple[str, str]) -> dict:
    pdf = ROOT / "data" / "raw" / fichier
    res = analyse_report(pdf)
    figures, checks = asdict(res.figures), [asdict(c) for c in res.checks]
    chiffres = [asdict(c) for c in res.chiffres_cles]
    doc, plumber = pdfium.PdfDocument(str(pdf)), pdfplumber.open(str(pdf))
    racine = Path(fichier).stem.lower()
    controles = []
    for nom, (a, b, la, lb) in CONTROLES.items():
        ch = next((c for c in checks if c["name"] == nom), None)
        controles.append({"nom": nom, "statut": ch["status"] if ch else "absent",
                          "detail": ch["detail"] if ch else "",
                          "gauche": {"libelle": la, **(valeur_principale(figures.get(a), "N") or {})},
                          "droite": {"libelle": lb, **(valeur_principale(figures.get(b), "N") or {})}})
    lignes = []
    cols_page = colonnes_de_page(chiffres)
    for c in chiffres:
        f = c.get("facteur") or 1.0
        img = extrait(doc, plumber, c, f"{racine}_{c['code'].lower()}.png", cols_page)
        lignes.append({"code": c["code"], "libelle": LIBELLES[c["code"]], "etat": c["etat"],
                       "page": c["page"], "ligne_lue": c.get("ligne") or "",
                       "N": colonne(c["n"], f), "N-1": colonne(c["n1"], f), "extrait": img})
    par_code = {l["code"]: l for l in lignes}
    rn = figures.get("resultat_net_cpc") or {}

    def composant(code: str, ex: str) -> dict:
        if code == "RN":
            v = rn.get("n" if ex == "N" else "n1")
            return {"libelle": "Résultat net", "valeur_dh": v, "vide": False, "page": rn.get("page"),
                    "force": None, "confirme": "contrôle résultat net bilan = CPC"}
        l, x = par_code[code], par_code[code][ex]
        return {"libelle": l["libelle"], "statut": x["statut"], "valeur_dh": x["valeur_dh"], "vide": x["vide"],
                "page": l["page"], "force": x["force"], "raison": x.get("raison")}
    indicateurs, evolutions = [], {}
    for i in calculer(chiffres, checks, figures):
        if i.type == "variation":
            evolutions[i.nom] = {"statut": i.statut, "valeur": i.valeur if i.statut == CALCULE else None,
                                 "unite": i.unite, "montant_dh": i.montant_dh if i.statut == CALCULE else None,
                                 "mention": i.mention}
            continue
        mots, codes = FORMULES[i.nom]
        indicateurs.append({"nom": i.nom, "exercice": i.exercice, "statut": i.statut,
                            "valeur": i.valeur if i.statut == CALCULE else None, "unite": i.unite,
                            "force": i.force or None, "formule": mots,
                            "composants": [composant(c, i.exercice) for c in codes], "mention": i.mention})
    for l in lignes:
        l["evolution"] = evolutions.get(l["code"])
    # Affichage comme dans le rapport : unité de la page, centimes seulement si le rapport en écrit.
    diviseur = max(set(c.get("facteur") or 1.0 for c in chiffres), key=[c.get("facteur") or 1.0 for c in chiffres].count)
    en_page = [x["valeur_dh"] / diviseur for l in lignes for x in (l["N"], l["N-1"]) if x["valeur_dh"] is not None]
    decimales = 2 if any(abs(v - round(v)) > 1e-6 for v in en_page) else 0
    plumber.close()
    unite = res.unite or figures.get("unite") or ""
    return {"fichier": fichier, "cas": cas, "preuve": {"code": preuve[0], "exercice": preuve[1]},
            "affichage": {"diviseur": diviseur, "decimales": decimales,
                          "unite": "milliers de dirhams" if diviseur == 1000 else "dirhams"},
            "societe": res.societe, "annee": res.annee, "rapport": nom_rapport(fichier),
            "nb_pages": res.nb_pages, "unite": unite, "controles": controles, "chiffres": lignes,
            "indicateurs": indicateurs}


def main() -> int:
    EXTRAITS.mkdir(parents=True, exist_ok=True)
    for vieux in EXTRAITS.glob("*.png"):
        vieux.unlink()
    donnees = {"source": "Produit par scripts/construit_demo.py à partir de l'analyse de Mizan ; "
                         "ne pas modifier à la main.",
               "depot": DEPOT, "ordre_indicateurs": list(INDICATEURS),
               "rapports": [rapport(f, cas, (code, ex)) for f, (cas, code, ex) in RAPPORTS.items()],
               "auteur": AUTEUR,
               "mesures": [{"texte": t, "source": s} for t, s in MESURES],
               "limites": [{"texte": t, "source": s} for t, s in LIMITES]}
    texte = json.dumps(donnees, ensure_ascii=False, indent=1)
    (SITE / "donnees.js").write_text(
        "// Produit par scripts/construit_demo.py : ne pas modifier à la main.\n"
        f"window.MIZAN_DEMO = {texte};\n", encoding="utf-8")
    taille = sum(p.stat().st_size for p in SITE.rglob("*") if p.is_file())
    for r in donnees["rapports"]:
        retenus = sum(c[ex]["statut"] == RETENU for c in r["chiffres"] for ex in ("N", "N-1"))
        sans_entete = [c["code"] for c in r["chiffres"] if c["extrait"] and not c["extrait"]["entete"]]
        print(f"{r['societe']} {r['annee']} : {retenus}/28 retenus ; "
              f"contrôles {[c['statut'] for c in r['controles']]} ; extraits sans en-tête : {sans_entete}")
    print(f"site/ : {taille / 1e6:.2f} Mo")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
