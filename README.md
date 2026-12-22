# Mizan — agent d'analyse des comptes des sociétés cotées marocaines

> *Mizan* (ميزان) signifie « balance » en arabe : celle du bilan, et celle de l'auditeur qui pèse les chiffres.

Mizan lit les rapports financiers annuels publiés par les sociétés cotées à la Bourse de Casablanca, en extrait les chiffres clés, **vérifie leur cohérence comme le ferait un auditeur**, puis signale les variations qui méritent une question. Chaque chiffre renvoie à la page du rapport d'où il vient, et un humain valide toujours la note finale.

**Statut :** projet personnel en cours (décembre 2026). Version 0.1 : extraction des totaux du bilan et du résultat net, contrôles comptables, tests automatiques.

## Démarrage rapide

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows (macOS / Linux : source .venv/bin/activate)
pip install -e ".[dev]"
pytest                            # lance les tests automatiques
mizan analyse data/raw --csv eval/resultats.csv --json eval/resultats.json
```

Les rapports PDF se téléchargent sur le site de l'AMMC (voir `data/sources.csv`) et se placent dans `data/raw/`.

Lecture par l'image des pages scannées (optionnelle, docTR sur CPU) :

```bash
pip install -e ".[ocr]" --extra-index-url https://download.pytorch.org/whl/cpu
set MIZAN_OCR_CACHE=.cache\ocr    # facultatif : garde les pages lues (macOS / Linux : export)
```

Sans cet extra, un rapport scanné reste « états scannés : lecture par l'image nécessaire ».

---

## 1. Le problème

Les sociétés cotées publient chaque année un rapport financier annuel sur le site de l'AMMC. Ce sont des PDF de 80 à 170 pages qui mêlent le rapport de gestion, le rapport ESG, les états financiers sociaux et consolidés, et les rapports des commissaires aux comptes.

Les chiffres sont publics, mais enfermés dans ces PDF :
- un analyste ou un auditeur doit retrouver les bonnes pages et recopier les montants à la main ;
- les mises en page changent d'une société à l'autre, et parfois d'une année à l'autre ;
- les bases de données structurées sur les entreprises marocaines existent, mais elles sont payantes.

## 2. Ce que fait Mizan

```mermaid
flowchart TD
    A["Rapport annuel PDF (site de l'AMMC)"] --> B["Localiser les pages du bilan et du CPC"]
    B --> C["Extraire les chiffres clés"]
    C --> D{"Contrôles comptables réussis ?"}
    D -- "non" --> E["Autre méthode d'extraction, puis lecture de l'image de la page"]
    E --> C
    D -- "oui" --> F["Ratios, variations atypiques, contrôle ESG"]
    F --> G["Note pour l'auditeur, avec renvoi aux pages"]
    G --> H["Validation humaine"]
```

Ce qui en fait un **agent** plutôt qu'un simple script : les égalités comptables servent de juge. Si une extraction ne les respecte pas, l'agent décide lui-même de relire la page, de changer de méthode ou de marquer le chiffre « à vérifier ».

## 3. Ce qui existe déjà, et l'angle de Mizan

| Outil | Ce qu'il fait | Différence avec Mizan |
|---|---|---|
| [DataSnipper](https://www.g2.com/products/datasnipper) | Complément Excel utilisé par les Big Four pour extraire des données de PDF et les relier à leur source | Commercial, générique, centré sur Excel |
| [MindBridge](https://mindbridge.ai/products/ai-auditor) | Détection d'anomalies sur les écritures comptables d'une entreprise | Travaille sur la comptabilité interne, pas sur les rapports publiés |
| Deloitte Omnia | Plateforme d'audit de Deloitte, avec des agents IA | Outil interne |
| [Inforisk](https://lematin.ma/economie/data-ia-inforisk-tiers-de-confiance-de-la-decision-economique/350657) | Base commerciale de bilans d'entreprises marocaines | Données payantes, sans contrôles visibles |
| [Docling](https://research.ibm.com/blog/docling-generative-AI) (IBM, licence MIT) | Conversion de documents complexes en données exploitables | Brique de lecture, utilisée par Mizan |
| Recherche ([Infinity-Parser2](https://arxiv.org/pdf/2607.07836), [documents budgétaires indiens](https://arxiv.org/abs/2511.10659)) | Extraction d'états financiers par LLM avec validation par les totaux | Approche dont Mizan s'inspire |

**L'angle de Mizan :**
1. **Les comptes marocains.** Format CGNC, rapports en français, deux façons d'écrire les nombres, actif et passif parfois côte à côte, PDF parfois compressés à la source.
2. **Des contrôles comptables explicites**, qui rendent chaque extraction vérifiable.
3. **Une évaluation chiffrée et reproductible**, avec trois approches comparées sur les mêmes rapports.
4. **Les règles locales :** le rapport ESG exigé par l'AMMC (circulaire n° 03/19) et le quota de femmes administratrices.
5. **Un jeu de données ouvert** de chiffres extraits et vérifiés, publié avec le code.

## 4. Les données

- **Source :** [liste des états financiers des émetteurs](https://www.ammc.ma/fr/liste-etats-financiers-emetteurs) sur le site de l'AMMC. Ce sont des documents publics.
- **Périmètre de départ :** les **comptes sociaux** (format CGNC) de **sociétés non financières**. Les banques, assurances et sociétés de financement sont exclues : leur plan comptable est différent.
- **Les PDF ne sont pas redistribués** dans ce dépôt. Le fichier `data/sources.csv` donne, pour chaque rapport, la société, l'année et le lien vers la page de l'AMMC.
- **Échantillon initial (10 rapports) :** CTM 2024 et 2025, Jet Contractors 2024 et 2025, Cosumar 2025, Label'Vie 2025, LafargeHolcim Maroc 2025, Lesieur Cristal 2025, Marsa Maroc 2025, Sothema 2025.
- **Extension prévue :** 25 sociétés, deux exercices chacune.

## 5. Test de faisabilité (décembre 2026)

Un premier script, sans aucune saisie manuelle, a cherché le bilan et le CPC des comptes sociaux dans chaque rapport, puis a appliqué deux contrôles.

| Rapport | Pages | Bilan social | Total du bilan (actif = passif) | Résultat net : bilan = CPC |
|---|---|---|---|---|
| CTM 2024 | 91 | p. 59-60 | ✅ 1 047 882 072,55 DH | ✅ 69 887 786,57 |
| CTM 2025 | 80 | p. 52 | ✅ 938 308 672,73 DH | ✅ 70 171 925,75 |
| Cosumar 2025 | 161 | p. 137 | ✅ 8 672 271 679,55 DH | ✅ 694 683 454,26 |
| Jet Contractors 2024 | 72 | p. 38 | ✅ 3 921 073 795,93 DH | ✅ 76 817 079,29 |
| Jet Contractors 2025 | 88 | p. 50 | ✅ 5 646 901 866,67 DH | ❌ texte du CPC abîmé |
| Label'Vie 2025 | 91 | p. 67-68 | ✅ 12 983 162 971,90 DH | ✅ 182 722 106,44 |
| LafargeHolcim Maroc 2025 | 100 | p. 61-62 | ✅ 16 426 195 969,31 DH | ✅ 1 940 785 515,45 |
| Lesieur Cristal 2025 | 92 | p. 70 | ✅ 3 999 556 818,97 DH | ✅ −50 266 102,93 |
| Marsa Maroc 2025 | 170 | p. 135-136 | ✅ 5 876 223 646,82 DH | ✅ 1 393 703 488,45 |
| Sothema 2025 | 91 | p. 55 | ✅ 3 763 620 172,16 DH | ✅ 325 360 568,66 |

**Résultats du premier test :**
- les 10 rapports ont une couche de texte exploitable ;
- le contrôle actif = passif réussit sur **10 rapports sur 10** ;
- le contrôle du résultat net réussit sur **9 sur 10**. L'échec vient du PDF de Jet Contractors 2025, compressé tel qu'il est publié : la page est lisible à l'œil, mais son texte caché, lu avec l'outil `pdftotext`, est abîmé ;
- la comparaison sur deux ans fonctionne : pour CTM et Jet Contractors, la colonne « exercice précédent » du rapport 2025 est identique aux chiffres du rapport 2024.

**Résultats de la version 0.1** (module Python, `mizan analyse data/raw`, environ 5 secondes pour les 10 rapports) :

| Contrôle | Résultat |
|---|---|
| Actif = passif | 10 / 10 |
| Résultat net : bilan = CPC | 10 / 10 |
| Continuité entre deux années (CTM, Jet Contractors) | 4 / 4 |
| Colonnes du CPC, (1) + (2) = (3) | 3 / 3 vérifiables |

- Jet Contractors 2025 passe désormais : la bibliothèque pypdfium2 lit correctement le texte que `pdftotext` abîmait.
- Lesieur Cristal 2025 échoue à la première lecture, puis réussit à la deuxième tentative, qui relit les pages en respectant la mise en page (pdfplumber). C'est la première brique de la boucle de l'agent.
- Chaque chiffre est enregistré avec sa page et sa ligne d'origine (`eval/resultats.json`).

**Lecture du jeu de développement (version 0.3, 16 rapports) :** 11 rapports sur 16 sont lus entièrement par pypdfium2, sans règle particulière ; parmi eux, Dari Couspate (scanné) et HPS (états sociaux scannés) n'ont aucun chiffre extrait. Les 5 autres demandent une relecture par pdfplumber ou une règle de position : Akdital (séparation par position), Maroc Telecom (en-tête daté, montant sans séparateurs), Lesieur Cristal, SBM et Stokvis (relecture par pdfplumber). La méthode et la règle de chaque chiffre figurent dans `eval/resultats_v0.3B.csv` et le JSON détaillé.

**Difficultés repérées, à traiter dans l'extracteur :**
- les nombres s'écrivent avec des espaces (`938 308 672,73`) ou des points (`5.876.223.646,82`) comme séparateurs de milliers ;
- les montants sont en dirhams dans les états financiers, mais en milliers de dirhams (KMAD) dans les résumés du rapport de gestion ;
- l'actif et le passif sont parfois sur la même page, côte à côte, et leurs colonnes se mélangent dans le texte extrait ;
- un même PDF peut contenir deux pages du rapport côte à côte ;
- les libellés varient : `TOTAL GÉNÉRAL I+II+III` ou `TOTAL ACTIF (I + II + III)` ;
- chaque rapport contient plusieurs bilans (sociaux, consolidés, tableaux de synthèse) : il faut reconnaître le bon.

## 6. Les contrôles comptables

| Contrôle | Ce qu'il vérifie |
|---|---|
| Actif = passif | Le total général de l'actif net égale celui du passif |
| Résultat net | Le résultat du CPC égale celui inscrit au passif du bilan |
| Actif N-1 = passif N-1 | La colonne « exercice précédent » du bilan est équilibrée elle aussi |
| Résultat net N-1 | La colonne « exercice précédent » du CPC égale le résultat N-1 du bilan |
| Brut − amortissements = net | Pour chaque ligne et chaque total de l'actif |
| Colonnes du CPC | Opérations de l'exercice + exercices précédents = total de l'exercice |
| Continuité entre années | La colonne « exercice précédent » du rapport N égale les chiffres du rapport N−1 |
| Sous-totaux | La somme des lignes égale chaque sous-total (I, II, III…) |

Quand deux lectures d'un même chiffre sont possibles (texte rapide ou relecture par pdfplumber), les contrôles servent aussi à choisir entre elles, ce qui réduit un peu leur valeur de preuve. Le risque reste faible, car une égalité exacte au dirham près entre deux chiffres faux est très improbable. Pour chaque chiffre, la méthode de lecture et la règle appliquée sont enregistrées dans les résultats.

## 7. Chiffres extraits

- **Bilan :** total du bilan, immobilisations nettes, stocks, clients et comptes rattachés, trésorerie actif, capitaux propres, dettes de financement, fournisseurs et comptes rattachés, résultat net.
- **CPC :** chiffre d'affaires, résultat d'exploitation, résultat financier, résultat non courant, impôt sur les résultats, résultat net.

## 8. Analyse

- **Ratios :** marge nette, marge d'exploitation, endettement (dettes de financement / capitaux propres), délai de paiement des clients, délai de paiement des fournisseurs.
- **Variations atypiques :** règles simples (par exemple, des créances clients qui augmentent bien plus vite que le chiffre d'affaires), puis Isolation Forest sur l'ensemble des sociétés.
- **ESG :** vérifier dans le rapport ESG la part de femmes au conseil d'administration, par rapport au [quota de 30 % fixé par la loi sur les SA](https://fnh.ma/article/actualite-financiere-maroc/pratiques-esg).

Mizan **signale**, il ne conclut pas. Une variation atypique est une question à poser, jamais une accusation.

## 9. Évaluation

Les règles sont écrites sur le jeu de développement. Le jeu de test est scellé : l'analyse n'y est lancée qu'une fois par version, sans correction. Un rapport de test examiné en détail passe en développement et est remplacé par un rapport neuf.

| Version | Jeu | Rapports | Actif = passif | Résultat net bilan = CPC |
|---|---|---|---|---|
| v0.1 | développement | 10 | 10/10 | 10/10 |
| v0.2 | test, 1er lot | 15 | 11/15 | 10/15 |
| v0.3 | développement | 16 | 14/16 | 14/16 |
| v0.3 | test, 9 rapports conservés | 9 | 9/9 | 9/9 |
| v0.2 | test, 6 nouveaux rapports | 6 | 5/6 | 4/6 |
| v0.3 | test, 6 nouveaux rapports | 6 | 5/6 | 4/6 |
| v0.4 | développement | 18 | 15/18 | 15/18 |
| v0.4 | test, 13 rapports conservés | 13 | 13/13 | 13/13 |
| v0.3 | test, 6 nouveaux rapports (2e lot) | 6 | 4/6 | 4/6 |
| v0.4 | test, 6 nouveaux rapports (2e lot) | 6 | 4/6 | 4/6 |
| v0.6 (OCR) | développement | 23 | 19/23 | 18/23 |
| v0.5 (classifieur) | test, 24 rapports conservés | 24 | 19/24 | 18/24 |
| v0.6 (OCR) | test, 24 rapports conservés | 24 | 20/24 | 18/24 |
| v0.6 (OCR) | test, 1 rapport neuf (AL Darna 2024) | 1 | 1/1 | 1/1 |

**Test v0.6 complet : actif = passif 21/25, résultat net bilan = CPC 19/25.** À lire avec deux réserves :
- une partie de ces rapports a été conservée d'une version à l'autre parce qu'elle réussissait déjà, ce qui flatte le score ;
- l'OCR n'a donné un OK que sur 1 scan sur 3 (Stroc ; Promopharm et Addoha restent non vérifiables).

Sur les 12 rapports neufs des deux lots, mesurés à leur premier passage : actif = passif 9/12, résultat net bilan = CPC 8/12, aucun faux "OK" constaté. Ni la v0.3 ni la v0.4 n'ont amélioré ces scores par rapport à la version précédente : les échecs restants sont propres à chaque société (repérage des pages, scans, présentation des montants). Mizan privilégie la précision : quand il ne peut pas vérifier, il le dit.

Sur les 6 nouveaux rapports, la v0.3 n'améliore pas les deux contrôles principaux par rapport à la v0.2. Elle ajoute les contrôles N-1 et remplace un ÉCHEC trompeur (Microdata, chiffre pris hors des états) par "non vérifiable".

Les 9 rapports conservés avaient tous réussi en v0.2 : ils mesurent la non-régression, pas la généralisation, qui se lit sur les 6 nouveaux rapports. En v0.2, une erreur silencieuse avait été trouvée (Maroc Telecom : unité en KDH et colonne N-1) ; elle a motivé l'ajout de la détection d'unité et des contrôles N-1. Aucun faux « OK » constaté en v0.3 : unités et ordres de grandeur vérifiés, et la seule valeur douteuse (résultat net 2023 de TotalEnergies Marketing Maroc, en baisse de 88 %) est confirmée par une source externe.

### Règles ou classifieur (v0.5)

La v0.5 ajoute un repérage des pages par classifieur (régression logistique sur TF-IDF, option `--reperage classifieur`), à côté des règles. Les deux modes ont été lancés une seule fois sur le jeu de test (25 rapports), avec un critère de décision écrit et commité avant le lancement (voir `eval/journal.md`).

**15 rapports conservés** (tous réussis par les règles en v0.4 : ils avantagent les règles)

| Mode | Actif = passif | Résultat net bilan = CPC | Différence avec v0.4 |
|---|---|---|---|
| v0.4 (règles) | 15/15 | 15/15 | — |
| v0.5 règles | 14/15 | 14/15 | Risma : non vérifiable (deux jeux d'états cohérents) |
| v0.5 classifieur | 15/15 | 15/15 | mêmes chiffres ; AFG : CPC lu sur sa copie (mêmes chiffres) |

**10 rapports neufs** (actif = passif / résultat net bilan = CPC)

| Rapport | Règles | Classifieur |
|---|---|---|
| Addoha 2025 | NV / NV | NV / NV (états scannés) |
| Auto Nejma 2025 | OK / OK | OK / OK |
| DHO 2025 | OK / OK | OK / OK |
| Lydec 2024 | NV / NV | NV / NV |
| Mutandis 2025 | OK / OK | OK / OK |
| OCP 2022 | NV / NV | NV / NV |
| Oulmès 2025 | OK / OK | OK / OK |
| Promopharm 2025 | NV / NV (états scannés) | NV / NV (états scannés) |
| S2M 2025 | NV / NV | OK / NV |
| Stroc 2025 | NV / NV (états scannés) | NV / NV (états scannés) |
| **Total** | **4/10 / 4/10** | **5/10 / 4/10** |

NV : non vérifiable. Les contrôles N-1 suivent les mêmes scores.

Aucun faux "OK" constaté dans aucun mode. Pour chaque OK, l'unité, l'ordre de grandeur et le titre des pages retenues ont été vérifiés : ce sont tous des comptes sociaux de l'émetteur.

**Décision :** le classifieur devient le mode de repérage par défaut. Le critère avait été écrit avant le test : strictement plus de rapports OK sur un contrôle principal, sans moins sur l'autre. `--reperage regles` reste disponible. Le modèle chargé est celui qui a passé le test : son empreinte SHA-256 est vérifiée, et tout autre fichier est refusé.

**Ce que la décision ne prouve pas :** l'écart tient à un seul rapport (S2M) et à un seul contrôle (actif = passif). Ce n'est pas une preuve de supériorité. Sur le dev, les deux modes ont les mêmes scores.

**Avantages mesurés du classifieur :**
- **Précision du repérage** (validation croisée par société, sur le dev) : 0,81 pour les pages du bilan et 0,79 pour celles du CPC, contre 0,33 et 0,29 pour les règles. Le rappel est le même (1,00).
- **Diagnostics plus justes :**
  - quand aucun bilan n'est lu, le classifieur signale des états scannés (Colorado en dev, Addoha en test) ;
  - Disway : il ne prend pas le passif consolidé, et évite un faux échec.

**Les combinaisons ne sont plus un avantage.** Le chiffre du test (49 combinaisons contre 146 pour les règles) date d'avant la correction de sécurité. Le classifieur cherche maintenant un second jeu cohérent sur toutes les pages de probabilité supérieure à 0,5. En dev, il essaie 124 combinaisons contre 142 pour les règles, et 54 contre 46 sans Risma.

**La leçon de Risma :** des états au même modèle CGNC ont le même texte, et donc la même probabilité pour le classifieur. Ici, les comptes sociaux de Risma et ceux d'une autre entité figuraient dans le même rapport. Le classifieur avait réussi au test seulement parce que la page de l'autre entité était hors des 3 premières candidates, à égalité de probabilité. Seule la recherche d'un second jeu cohérent protège : elle porte désormais sur toutes les pages de probabilité supérieure à 0,5. Risma est maintenant « non vérifiable : plusieurs jeux d'états cohérents » dans les deux modes, et il est passé en développement.

### Lecture par l'image (étape E2)

**Moteur choisi : docTR** (modèles `fast_base` et `crnn_vgg16_bn`, sur CPU). Le critère a été écrit avant la mesure : le nombre de chiffres de la vérité terrain des scans lus exactement par le lecteur par position. docTR en lit 10 sur 48, Tesseract 5 (français) 5 sur 48.

**Fonctionnement.** L'OCR n'est tenté que si le rapport serait sinon « scanné », ou s'il manque un chiffre principal alors que le document a des pages scannées. Il se fait en deux passes :
- toutes les pages scannées sont lues à 150 DPI, pour que le classifieur trouve les états sur le texte OCR ;
- seules les pages candidates sont relues à 300 DPI, pour l'extraction.

Sur le texte OCR seulement, les libellés sont comparés de façon approchée. Le seuil, 0,85, a été fixé avant la mesure, et une table des confusions classiques de l'OCR (1/I/l, 0/O, 5/S, 8/B) s'applique à la seule partie libellé. Chaque chiffre lu garde la mention « ocr-doctr » et la plus faible confiance docTR de ses mots.

**Sécurités :**
- **Format des montants.** Un montant écrit avec séparateurs doit avoir un premier groupe de 1 à 3 chiffres, puis des groupes d'exactement 3. Sinon, la ligne est non vérifiable.
- **Confirmation par un calcul.**
  - « Actif = passif » n'est OK que si brut − amortissements = net sur la ligne du total. La colonne N-1 est confirmée par la même ligne et tracée « confirmation indirecte (ligne N confirmée) ».
  - « Résultat net » n'est OK que si le résultat avant impôts − les impôts = le résultat net au CPC, colonne par colonne.
  - Sans confirmation, un OK comme un échec devient « non vérifiable : lecture OCR non confirmée par un calcul ». Pour un échec, l'écart constaté est affiché.

**Résultats sur les 5 scans du dev** (`eval/ocr_pipeline_mesures.csv`, mêmes chiffres dans les deux modes) :
- 12 chiffres exacts sur 34 et **aucun chiffre faux**.
- **Colorado est entièrement vérifié** : 8 chiffres sur 8, et les 5 contrôles OK.
- ALM : les 2 résultats nets du CPC sont exacts, mais non confirmés. Son libellé « Impôts sur les bénéfices » est propre à ALM sur les CPC de référence du dev, et n'a pas été ajouté.
- Dari Couspate (2 chiffres sur 8), HPS et Maghreb Steel (0 sur 8) : non vérifiables.

Sur le texte OCR, le classifieur met les pages de référence au rang 1 (CPC : rang 1 ou 2). Sur les 18 rapports avec texte, rien ne change.

**Test v0.6** (jeu scellé, 25 rapports, lancé une fois en mode par défaut, critère commité avant) :
- **Stroc 2025**, scanné : actif = passif OK par OCR, N et N-1, confirmé par brut − amortissements = net. C'est le seul gain. Le résultat net du CPC est lu et confirmé (résultat avant impôts − impôts), mais celui du bilan n'est pas trouvé : sa ligne est mêlée à celle des capitaux propres. Le contrôle « résultat net » reste donc non vérifiable. Comptes sociaux (STROC INDUSTRIE SA, modèle normal), en dirhams. Le résultat net (476 019,82 DH, contre −12,58 MDH en 2024) concorde avec les communiqués de presse. Le total du bilan (387 072 949,74 DH) n'est **pas confirmé par une source externe**.
- **Promopharm 2025**, scanné : bien repéré, mais non vérifiable. Les montants sont écrits avec des points comme séparateurs de milliers (« 1.219.927.998,22 »), une forme que le lecteur OCR ne reconnaît pas comme montant.
- **Addoha 2025** : l'OCR lit les 58 pages scannées, mais le classifieur retient les états des pages avec texte (25 à 27), où le total de l'actif n'est pas lu. Il reste non vérifiable.
- **Rapports avec texte** : aucune régression, aucune nouvelle abstention, aucun faux « OK ».
- **Décision** (critère, `eval/journal.md`) : aucun faux « OK », et un des 3 scans connus (Stroc) obtient actif = passif OK. **La lecture par l'image est recommandée** (extra `[ocr]`). Trois scans ne suffisent pas à estimer un taux de réussite.

**Limites :**
- **Temps.** L'OCR coûte environ 5 s par page sur CPU, soit 2 à 7 minutes par rapport scanné, contre quelques secondes pour un rapport avec texte.
- **Scans flous.** Chez HPS, le libellé du total lu « TOTAL GENERALIHIHI » reste sous le seuil, et une ligne du passif est mêlée à d'autres montants. Le rapport reste non vérifiable.
- **Chiffres insérés par docTR.** docTR insère parfois un chiffre (« 473391 183,21 » pour 47 339 183,21) ou en double un (« 6801 111 341,80 »). Le contrôle de format les rejette : on perd le chiffre, mais on ne retient rien de faux.
- **Points comme séparateurs de milliers** (« 1.219.927.998,22 ») : acceptés depuis la v0.6-B, avec le même contrôle de format. Un point utilisé aussi comme séparateur décimal (Addoha, « 19.099.559.579.37 ») n'est pas lu.
- **Montants sans séparateurs.** Un montant lu sans séparateurs ne peut pas être jugé par le format. Seule la confirmation par un calcul le protège.

**Vérité terrain :** environ 10 chiffres par rapport, saisis et vérifiés à la main sur 25 sociétés.

**Trois approches comparées sur les mêmes rapports :**

| Approche | Description |
|---|---|
| A. Règles | Docling ou pdfplumber, puis expressions régulières |
| B. LLM seul | La page est envoyée au LLM, qui renvoie directement les chiffres en JSON |
| C. Mizan | Localisation des pages, extraction, contrôles comptables, nouvelles tentatives, lecture de l'image en secours |

**Métriques :**
- justesse par champ (au dirham près) ;
- part des rapports qui passent tous les contrôles comptables ;
- justesse de la localisation des pages ;
- temps et coût de traitement par rapport.


## 10. Architecture technique

- **Langage :** Python
- **Lecture des PDF :** Docling, pdfplumber, PyMuPDF
- **LLM :** modèle local avec Ollama (les données ne sortent pas de la machine), modèle via API en option pour comparaison
- **Agent :** LangGraph
- **Validation des données :** Pydantic
- **Stockage :** DuckDB
- **API et déploiement :** FastAPI, Docker
- **Démo :** Streamlit

```
mizan/
├── data/
│   ├── raw/               # jeu de développement, PDF non versionnés
│   ├── test/              # jeu de test scellé, PDF non versionnés
│   └── sources.csv        # société, année, fichier, lien AMMC, jeu (dev ou test)
├── src/mizan/
│   ├── amounts.py         # lecture des montants (espaces, points, négatifs)
│   ├── pdftext.py         # lecture du texte des PDF (pypdfium2, pdfplumber)
│   ├── locate.py          # repérage des pages du bilan et du CPC
│   ├── extract.py         # extraction des totaux et du résultat net
│   ├── units.py           # unité des états (dirhams, milliers, millions)
│   ├── positions.py       # relecture des montants d'après la position des mots
│   ├── checks.py          # contrôles comptables
│   ├── pipeline.py        # analyse d'un rapport, avec nouvelle tentative
│   └── cli.py             # ligne de commande « mizan »
├── tests/                 # tests automatiques (pytest)
├── eval/                  # résultats d'analyse
├── pyproject.toml
└── README.md
```

À venir : `agent.py` (orchestration avec LangGraph), `analysis/` (ratios, variations, ESG), `api.py` (FastAPI), `app/` (démo Streamlit), `Dockerfile`.

## 11. Feuille de route

- [x] **Semaine 0 :** test de faisabilité sur 10 rapports
- [x] **Semaine 1, partie 1 :** extraction des totaux du bilan et du résultat net, contrôles comptables, tests automatiques (v0.1)
- [ ] **Semaine 1, partie 2 :** autres chiffres clés (chiffre d'affaires, résultat d'exploitation, capitaux propres, créances clients…) et sous-totaux
- [ ] **Semaine 2 :** agent (localisation, nouvelles tentatives, lecture de l'image en secours), extension à 25 sociétés
- [ ] **Semaine 3 :** ratios, variations atypiques, contrôle ESG
- [ ] **Semaine 4 :** vérité terrain, comparaison des trois approches, publication du jeu de données
- [ ] **Semaine 5 :** API, Docker, démo, vidéo de présentation

## 12. Limites connues

- Seuls les comptes sociaux au format CGNC sont traités. Les comptes consolidés, souvent en normes IFRS, viendront ensuite.
- Les banques, assurances et sociétés de financement sont exclues.
- Les pages scannées demandent une lecture par l'image (docTR, extra `[ocr]`), plus lente et moins sûre : voir « Lecture par l'image ».
- Mizan est un outil d'aide à l'analyse. Ce n'est ni un avis d'audit ni un conseil en investissement.

## 13. Principes

- **Traçabilité :** chaque chiffre renvoie à sa page dans le rapport source.
- **Humain dans la boucle :** aucune conclusion sans validation humaine.
- **Honnêteté des résultats :** les échecs sont mesurés et publiés, pas cachés.
- **Données publiques uniquement.**

---

**Auteur :** Aymen Ibnelhabib, élève ingénieur en IA et science des données (EMSI Casablanca), [LinkedIn](https://linkedin.com/in/aymenibnelhabib)

**Licence :** MIT pour le code. Les rapports restent la propriété de leurs émetteurs.
