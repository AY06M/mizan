# Mizan

> *Mizan* (ميزان) signifie « balance » en arabe : celle du bilan, et celle de l'auditeur qui pèse les chiffres.

Mizan est un outil en Python qui lit les rapports financiers annuels (PDF) des sociétés cotées à la Bourse de Casablanca et en extrait le total du bilan et le résultat net des comptes sociaux, au format CGNC, puis 14 chiffres clés (chiffre d'affaires, résultats intermédiaires du CPC, capitaux propres, dettes de financement, stocks, clients, fournisseurs, trésorerie), chacun retenu seulement si un calcul le confirme, et des indicateurs qui en découlent (marges, dettes de financement / capitaux propres, trésorerie nette, créances clients en jours de CA, variations). Il vérifie ces chiffres par les égalités comptables (actif = passif, résultat net du bilan = résultat net du CPC, pour l'exercice et l'exercice précédent) et relit la page autrement quand elles ne tiennent pas. Chaque chiffre garde sa page et sa méthode de lecture, et quand Mizan ne peut pas vérifier, il l'écrit au lieu de deviner.

**Version 0.8.0** (décembre 2026), projet personnel.

## Exemple de sortie

Sorties réelles de `mizan analyse data/raw` sur deux rapports du jeu de développement : Cimar, entièrement vérifié, puis ALM, dont la page 28 est scannée.

```
Cimar_RFA_2025.pdf  (80 p., bilan p. 46, méthode : pypdfium2, unité : dirhams)
   total actif 7 888 813 493.81 | résultat net 1 242 674 880.15
   [OK] actif = passif : actif 7 888 813 493.81 / passif 7 888 813 493.81
   [OK] résultat net bilan = CPC : bilan 1 242 674 880.15 / CPC 1 242 674 880.15
   [OK] colonnes du CPC : (1) + (2) = (3)
   [OK] actif N-1 = passif N-1 : actif 4 802 795 230.72 / passif 4 802 795 230.72
   [OK] résultat net N-1 : bilan = CPC : bilan 899 492 066.58 / CPC 899 492 066.58
ALM_RFA_2025.pdf  (56 p., bilan p. 25, méthode : pypdfium2 et ocr-doctr, unité : dirhams)
   total actif 1 252 030 933.06 | résultat net 61 978 359.15
   [OK] actif = passif : actif 1 252 030 933.06 / passif 1 252 030 933.06
   [NON VÉRIFIABLE] résultat net bilan = CPC : non vérifiable : lecture OCR non confirmée par un calcul (bilan 61 978 359.15 / CPC 61 978 359.15)
   [NON VÉRIFIABLE] colonnes du CPC : colonnes (1) et (2) non séparées sur cette ligne
   [OK] actif N-1 = passif N-1 : actif 1 257 842 161.07 / passif 1 257 842 161.07
   [NON VÉRIFIABLE] résultat net N-1 : bilan = CPC : non vérifiable : lecture OCR non confirmée par un calcul (bilan 54 553 439.07 / CPC 54 553 439.07)
   lu, non confirmé : resultat_net_cpc N = 61 978 359.15 (p. 28, confiance 1.0) ; resultat_net_cpc N-1 = 54 553 439.07 (p. 28, confiance 1.0)
```

Chez ALM, le résultat net du CPC, lu par l'image, est égal à celui du bilan, mais aucun calcul ne le confirme sur la page (résultat avant impôts − impôts). Mizan le montre « lu, non confirmé » et ne compte pas de OK. Le CSV et le JSON donnent les mêmes informations, avec la page, la ligne lue et la règle de chaque chiffre.

## Résultats du test v0.8

Jeu de test scellé de 28 rapports, lancé une seule fois en mode par défaut, avec un critère de décision commité avant le lancement. Le lancement s'est fait sur batterie, sans interruption.

| Contrôle | OK | Non vérifiable | Échec |
|---|---|---|---|
| Actif = passif | 25/28 | 3 | 0 |
| Résultat net bilan = CPC | 24/28 | 4 | 0 |
| Actif N-1 = passif N-1 | 25/28 | 3 | 0 |
| Résultat net N-1 | 24/28 | 4 | 0 |
| Colonnes du CPC, (1) + (2) = (3) | 9/28 | 18 | 1 (Oulmès) |

**Chiffres clés** (option `--chiffres-cles`) : sur les rapports dont les deux contrôles principaux sont OK, **535/672 retenus (79,6 %)** ; sur les rapports neufs, **80/112 (71 %)**. 60 valeurs retenues tirées au hasard et vérifiées à l'œil sur l'image : **60/60 justes**. 0 erreur sur 60 n'exclut pas un taux d'erreur allant jusqu'à environ 5 % (borne à 95 %, règle des trois).

**Rapports mesurés à leur premier passage dans le test**, toutes versions confondues : actif = passif **31/46**, résultat net bilan = CPC **28/46**. Ce total mélange plusieurs versions (v0.2 à v0.8), chaque lot étant mesuré avec la version de son arrivée ; le détail par lot est dans [docs/evaluation.md](docs/evaluation.md).

Réserves :
- **Le score est flatté.** 23 des 28 rapports avaient déjà servi à un test précédent, et la plupart des rapports du test avaient été gardés parce qu'ils réussissaient les contrôles. Le total au premier passage ci-dessus est plus bas.
- **Rapports neufs :** 5, mais AL Darna 2025 est un rapport neuf d'une société déjà testée ; seules 4 sociétés sont vraiment nouvelles (Aradei Capital, Cartier Saada, RDS, Zellidja).
- **Ancre du CPC refusée** chez AFG, MOX, Sonasid, TGCC et Total : leurs chiffres clés du CPC (70 valeurs) ne sont pas lus. Limite notée sans correction ; ces rapports restent en test.
- **La lecture par l'image n'a réussi que sur 1 vrai scan sur 4 dans les tests** (Stroc en v0.6, actif = passif seulement ; Promopharm, AFI et Involys non vérifiables). Quatre scans ne suffisent pas à estimer un taux de réussite.
- **Second lecteur Qwen :** il n'a donné aucun contrôle OK de plus sur les scans neufs (test v0.7). L'option reste expérimentale et désactivée par défaut.
- **Aucun faux « OK » constaté**, mais c'est une vérification par l'unité, l'ordre de grandeur et le titre des pages, pas une preuve.
- Non vérifiables : Cartier Saada, Lydec et OCP sur les deux contrôles principaux ; S2M sur le résultat net.

L'historique complet, avec tous les résultats défavorables, est dans [docs/evaluation.md](docs/evaluation.md).

## Le pipeline actuel

```mermaid
flowchart TD
    A["Rapport annuel PDF"] --> B["Texte des pages (pypdfium2)"]
    B --> C["Repérage du bilan et du CPC sociaux<br/>(classifieur TF-IDF, ou règles)"]
    C --> D["Unité et extraction : totaux, résultat net, N et N-1"]
    D --> E{"Contrôles comptables"}
    E -- "contrôle principal non OK" --> F["Relecture d'après la position des mots (pdfplumber)"]
    F --> E
    E -- "pages d'état scannées, extra [ocr]" --> G["Lecture par l'image (docTR) :<br/>150 DPI pour repérer, 300 DPI pour extraire"]
    G --> H["Confirmation par un calcul :<br/>brut − amortissements = net, RAI − impôts = RN"]
    H --> I
    E -- "plusieurs jeux d'états cohérents" --> J["Non vérifiable"]
    E --> I["OK / ÉCHEC / non vérifiable, avec page et méthode<br/>terminal, CSV, JSON"]
```

Deux sécurités : un rapport où deux jeux d'états différents passent les contrôles est déclaré non vérifiable ; un chiffre lu par l'image n'est retenu que si un calcul ou un contrôle le confirme.

## Installation

Python 3.11 ou plus récent.

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows (macOS / Linux : source .venv/bin/activate)
pip install -e ".[dev]"
pytest
mizan analyse data/raw --csv eval/resultats.csv --json eval/resultats.json
mizan analyse data/raw --chiffres-cles eval/chiffres_cles.csv   # en plus : les 14 chiffres clés
mizan analyse data/raw --ratios eval/ratios.csv                 # en plus : indicateurs et variations
```

`--chiffres-cles fichier.csv` écrit une ligne par chiffre clé et par exercice : statut (retenu, lu non confirmé, absent), valeur en dirhams (ou « cellule vide »), force et calcul qui le confirme, ou raison, page et ligne lue.

`--ratios fichier.csv` (désactivé par défaut) écrit les indicateurs de N et N-1 et la variation de N-1 à N des 14 chiffres clés, chacun avec sa formule, ses composants (valeur dans l'unité de la page, page, force) et sa force, la plus faible des composants. Extrait réel, Maroc Telecom 2020 (dev, publié en milliers de dirhams) :

```
indicateur;exercice;statut;valeur;unite;force;composants
marge d'exploitation;N;calculé;0.4066;fraction;faible;III N 8 249 364,00 (p. 202, forte) ; CA N 20 289 226,00 (p. 202, faible)
marge nette;N;calculé;0.3080;fraction;faible;résultat net N 6 248 419,00 (p. 202, confirmé par « résultat net bilan = CPC ») ; CA N 20 289 226,00 (p. 202, faible)
dettes de financement / capitaux propres;N;calculé;0.0005;fraction;forte;DF N 6 874,00 (p. 201, forte) ; CP N 14 603 256,00 (p. 201, forte)
trésorerie nette;N;calculé;-10496568000.0;dirhams;forte;TRA N 554 212,00 (p. 200, forte) ; TRP N 11 050 780,00 (p. 201, forte)
créances clients en jours de CA;N;calculé;111.27;jours;faible;CLI N 6 271 041,00 (p. 200, moyenne) ; CA N 20 289 226,00 (p. 202, faible)
```

(valeurs arrondies ici ; le CSV les donne en entier). Aucun seuil, aucun jugement : Mizan donne le chiffre et d'où il vient. Formules, règles et mesure : [docs/ratios.md](docs/ratios.md).

Les PDF ne sont pas redistribués. Ils se téléchargent depuis la [liste des états financiers des émetteurs](https://www.ammc.ma/fr/liste-etats-financiers-emetteurs) de l'AMMC et se placent dans `data/raw/`. `data/sources.csv` donne la société, l'année, le nom de fichier et le jeu de chaque rapport ; sa colonne `url_ammc` est vide, il n'y a pas de lien par rapport.

Lecture par l'image des pages scannées (optionnelle, docTR sur CPU, environ 5 s par page) :

```bash
pip install -e ".[ocr]" --extra-index-url https://download.pytorch.org/whl/cpu
set MIZAN_OCR_CACHE=.cache\ocr    # facultatif : garde les pages lues (macOS / Linux : export)
```

Sans cet extra, un rapport scanné reste « états scannés : lecture par l'image nécessaire ». Option `--second-lecteur qwen` (désactivée par défaut) : Qwen3-VL 8B, via Ollama, relit les mêmes pages quand docTR laisse un chiffre principal manquant ou non confirmé ; un chiffre de Qwen n'est retenu qu'avec les mêmes confirmations, au centime. Sans Ollama, docTR seul.

## Limites

- Seuls le total du bilan, le résultat net et 14 chiffres clés sont extraits, et seuls les comptes sociaux au format CGNC sont traités. Les chiffres clés ne sont lus que dans la couche texte, sur des états dont le total est confirmé. Les banques, assurances et sociétés de financement sont exclues.
- Les jeux sont petits : 28 rapports de développement, 28 de test.
- Indicateurs (`--ratios`) : validés sur le développement (0 faux sur 185 valeurs face à une référence ; 10 indicateurs recalculés par l'auteur à partir des pages des rapports, 10/10 ; les cases à lire avaient été repérées par un assistant IA), pas encore testés sur le jeu scellé. Ils supposent un exercice de 12 mois ; les créances clients sont en général TTC et nettes de provisions, face à un CA hors taxes, d'où « créances en jours de CA » et non « délai de paiement ». « Dettes de financement / capitaux propres » ne couvre pas la trésorerie passif.
- La lecture par l'image est lente (2 à 7 minutes par rapport scanné) et échoue sur les scans flous ou inclinés (HPS, Maghreb Steel).
- La vérité terrain se limite à 84 valeurs (72 de 7 rapports aux états scannés et 12 d'un rapport avec texte, Addoha) et 224 chiffres clés de 8 rapports avec texte. Les 84 valeurs ont été transcrites avec assistance IA et validées par des égalités comptables ; toutes les valeurs ont été vérifiées à l'œil par l'auteur. Les autres rapports avec texte sont jugés par les seuls contrôles.
- Mizan est un outil d'aide à l'analyse. Ce n'est ni un avis d'audit ni un conseil en investissement.

## Prévu

- Lecteurs d'images : E3 a comparé docTR, Granite-Docling et Qwen3-VL (docTR conservé) ; Qwen en second lecteur reste expérimental après le test v0.7. La lecture par l'image est gelée.
- Comparer, sur les mêmes rapports, les règles seules, un LLM seul et le pipeline de Mizan.
- Contrôle des sous-totaux.
- Délai fournisseurs, variations atypiques, contrôle ESG du quota de femmes administratrices.
- Publication d'un jeu de données ouvert.

Cadrage, outils existants et architecture prévue : [docs/cadrage.md](docs/cadrage.md).

---

**Auteur :** Aymen Ibnelhabib, élève ingénieur en IA et science des données (EMSI Casablanca), [LinkedIn](https://linkedin.com/in/aymenibnelhabib)

**Licence :** [MIT](LICENSE) pour le code. Les rapports restent la propriété de leurs émetteurs.
