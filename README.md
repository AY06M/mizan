# Mizan

> *Mizan* (ميزان) signifie « balance » en arabe : celle du bilan, et celle de l'auditeur qui pèse les chiffres.

Mizan est un outil en Python qui lit les rapports financiers annuels (PDF) des sociétés cotées à la Bourse de Casablanca et en extrait le total du bilan et le résultat net des comptes sociaux, au format CGNC. Il vérifie ces chiffres par les égalités comptables (actif = passif, résultat net du bilan = résultat net du CPC, pour l'exercice et l'exercice précédent) et relit la page autrement quand elles ne tiennent pas. Chaque chiffre garde sa page et sa méthode de lecture, et quand Mizan ne peut pas vérifier, il l'écrit au lieu de deviner.

**Version 0.6.0** (décembre 2026), projet personnel.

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

## Résultats du test v0.7

Jeu de test scellé de 25 rapports, lancé une seule fois en mode par défaut (lecture par l'image avec docTR seul), avec un critère de décision commité avant le lancement.

| Contrôle | OK | Non vérifiable | Échec |
|---|---|---|---|
| Actif = passif | 21/25 | 4 | 0 |
| Résultat net bilan = CPC | 20/25 | 5 | 0 |
| Actif N-1 = passif N-1 | 21/25 | 4 | 0 |
| Résultat net N-1 | 20/25 | 5 | 0 |
| Colonnes du CPC, (1) + (2) = (3) | 8/25 | 16 | 1 (Oulmès) |

**Rapports mesurés à leur premier passage dans le test**, toutes versions confondues : actif = passif **27/41**, résultat net bilan = CPC **24/41**. Ce total mélange plusieurs versions (v0.2 à v0.7), chaque lot étant mesuré avec la version de son arrivée ; le détail par lot est dans [docs/evaluation.md](docs/evaluation.md).

Réserves :
- **Le score v0.7 est flatté.** 22 des 25 rapports avaient déjà servi à un test précédent, et une partie a été gardée parce qu'elle réussissait déjà. Le total au premier passage ci-dessus est plus bas.
- **La lecture par l'image n'a réussi que sur 1 vrai scan sur 5 dans les tests** (Stroc en v0.6, actif = passif seulement ; Promopharm, Addoha, AFI et Involys non vérifiables). Cinq scans ne suffisent pas à estimer un taux de réussite.
- **Second lecteur Qwen :** il n'a donné aucun contrôle OK de plus sur les scans neufs. L'option reste expérimentale et désactivée par défaut.
- **Aucun faux « OK » constaté**, mais c'est une vérification par l'unité, l'ordre de grandeur et le titre des pages, pas une preuve.
- Non vérifiables : AFI, Involys, Lydec et OCP sur les deux contrôles principaux ; S2M sur le résultat net.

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
```

Les PDF ne sont pas redistribués. Ils se téléchargent depuis la [liste des états financiers des émetteurs](https://www.ammc.ma/fr/liste-etats-financiers-emetteurs) de l'AMMC et se placent dans `data/raw/`. `data/sources.csv` donne la société, l'année, le nom de fichier et le jeu de chaque rapport ; sa colonne `url_ammc` est vide, il n'y a pas de lien par rapport.

Lecture par l'image des pages scannées (optionnelle, docTR sur CPU, environ 5 s par page) :

```bash
pip install -e ".[ocr]" --extra-index-url https://download.pytorch.org/whl/cpu
set MIZAN_OCR_CACHE=.cache\ocr    # facultatif : garde les pages lues (macOS / Linux : export)
```

Sans cet extra, un rapport scanné reste « états scannés : lecture par l'image nécessaire ». Option `--second-lecteur qwen` (désactivée par défaut) : Qwen3-VL 8B, via Ollama, relit les mêmes pages quand docTR laisse un chiffre principal manquant ou non confirmé ; un chiffre de Qwen n'est retenu qu'avec les mêmes confirmations, au centime. Sans Ollama, docTR seul.

## Limites

- Seuls le total du bilan et le résultat net sont extraits, et seuls les comptes sociaux au format CGNC sont traités. Les banques, assurances et sociétés de financement sont exclues.
- Les jeux sont petits : 28 rapports de développement, 23 de test (à compléter avant le prochain test).
- La lecture par l'image est lente (2 à 7 minutes par rapport scanné) et échoue sur les scans flous ou inclinés (HPS, Maghreb Steel).
- La vérité terrain se limite à 84 valeurs : 72 de 7 rapports aux états scannés et 12 d'un rapport avec texte (Addoha). Elles ont été transcrites avec assistance IA, validées par des égalités comptables, puis toutes vérifiées à l'œil par l'auteur. Les autres rapports avec texte sont jugés par les seuls contrôles.
- Mizan est un outil d'aide à l'analyse. Ce n'est ni un avis d'audit ni un conseil en investissement.

## Prévu

- Lecteurs d'images : E3 a comparé docTR, Granite-Docling et Qwen3-VL (docTR conservé) ; Qwen en second lecteur reste expérimental après le test v0.7. La lecture par l'image est gelée.
- Comparer, sur les mêmes rapports, les règles seules, un LLM seul et le pipeline de Mizan.
- Autres chiffres clés (chiffre d'affaires, capitaux propres, créances…) et contrôle des sous-totaux.
- Ratios, variations atypiques, contrôle ESG du quota de femmes administratrices.
- Publication d'un jeu de données ouvert.

Cadrage, outils existants et architecture prévue : [docs/cadrage.md](docs/cadrage.md).

---

**Auteur :** Aymen Ibnelhabib, élève ingénieur en IA et science des données (EMSI Casablanca), [LinkedIn](https://linkedin.com/in/aymenibnelhabib)

**Licence :** [MIT](LICENSE) pour le code. Les rapports restent la propriété de leurs émetteurs.
