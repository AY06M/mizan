# Évaluation : historique complet

Ce document garde tous les résultats publiés depuis le premier test, favorables ou non. Le détail de chaque étape, avec les critères écrits avant chaque test, est dans [`eval/journal.md`](../eval/journal.md).

## Protocole

- Les règles sont écrites sur le jeu de développement (`data/raw/`).
- Le jeu de test (`data/test/`) est scellé. L'analyse n'y est lancée qu'une fois par version, sans correction, avec un critère de décision commité avant le lancement.
- Un rapport de test examiné en détail passe en développement et est remplacé par un rapport neuf, ajouté sans être ouvert.
- Une régression est un « OK » devenu ÉCHEC, ou un chiffre faux. Une abstention due à une sécurité (ambiguïté, confirmation OCR) est comptée à part.
- Chaque correction est une règle générale, justifiée par le CGNC ou vue chez au moins deux sociétés.

## Scores par version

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
| v0.6-B | développement | 26 | 20/26 | 18/26 |
| v0.6-C | développement | 26 | 21/26 | 20/26 |
| v0.7 (docTR seul) | test, 22 rapports conservés | 22 | 20/22 | 19/22 |
| v0.7 (docTR seul) | test, 3 rapports neufs (AFI, Involys, MOX) | 3 | 1/3 | 1/3 |
| v0.8 | test, 23 rapports conservés | 23 | 21/23 | 20/23 |
| v0.8 | test, 5 rapports neufs (AL Darna 2025, Aradei Capital, Cartier Saada, RDS, Zellidja) | 5 | 4/5 | 4/5 |

Les lignes v0.6-B et v0.6-C portent sur le développement : elles mesurent les corrections, pas la généralisation. Le dernier test scellé est celui de la v0.8 (28 rapports : actif = passif 25/28, résultat net bilan = CPC 24/28).

**Test v0.7 complet (lancement A, docTR seul) : actif = passif 21/25, résultat net bilan = CPC 20/25.** À lire avec deux réserves :
- une partie de ces rapports a été conservée d'une version à l'autre parce qu'elle réussissait déjà, ce qui flatte le score ;
- dans les tests, la lecture par l'image n'a réussi que sur 1 vrai scan sur 4 (Stroc en v0.6 ; Promopharm, AFI et Involys sont restés non vérifiables).

Test v0.6 complet, pour mémoire : actif = passif 21/25, résultat net bilan = CPC 19/25.

### Rapports mesurés à leur premier passage dans le test

Chaque lot est mesuré avec la version en place à son arrivée dans le test (`eval/test_v0.*.csv`). Le total mélange donc plusieurs versions.

| Lot | Version | Rapports | Actif = passif | Résultat net bilan = CPC | Échecs |
|---|---|---|---|---|---|
| 1er lot | v0.2 | 15 | 11/15 | 10/15 | résultat net : Akdital, SBM |
| 6 nouveaux rapports | v0.3 | 6 | 5/6 | 4/6 | — |
| 6 nouveaux rapports (2e lot) | v0.4 | 6 | 4/6 | 4/6 | actif = passif : Disway |
| 10 rapports neufs | v0.5 (classifieur) | 10 | 5/10 | 4/10 | — |
| AL Darna 2024 | v0.6 | 1 | 1/1 | 1/1 | — |
| AFI 2025, Involys 2025, MOX 2023 | v0.7 (docTR seul) | 3 | 1/3 | 1/3 | — |
| AL Darna 2025, Aradei Capital 2025, Cartier Saada 2025-26, RDS 2025, Zellidja 2025 | v0.8 | 5 | 4/5 | 4/5 | — |
| **Total** | | **46** | **31/46** | **28/46** | 3 |

Les autres résultats sont « non vérifiable ».

Sur les 12 rapports neufs des deux lots de la v0.3 et de la v0.4, mesurés à leur premier passage : actif = passif 9/12, résultat net bilan = CPC 8/12, aucun faux « OK » constaté. Ni la v0.3 ni la v0.4 n'ont amélioré ces scores par rapport à la version précédente : les échecs restants étaient propres à chaque société (repérage des pages, scans, présentation des montants). Mizan privilégie la précision : quand il ne peut pas vérifier, il le dit.

Sur les 6 nouveaux rapports du 1er lot, la v0.3 n'améliore pas les deux contrôles principaux par rapport à la v0.2. Elle ajoute les contrôles N-1 et remplace un ÉCHEC trompeur (Microdata, chiffre pris hors des états) par « non vérifiable ».

Les 9 rapports conservés avaient tous réussi en v0.2 : ils mesurent la non-régression, pas la généralisation, qui se lit sur les 6 nouveaux rapports. En v0.2, une erreur silencieuse avait été trouvée (Maroc Telecom : unité en KDH et colonne N-1) ; elle a motivé l'ajout de la détection d'unité et des contrôles N-1. Aucun faux « OK » constaté en v0.3 : unités et ordres de grandeur vérifiés, et la seule valeur douteuse (résultat net 2023 de TotalEnergies Marketing Maroc, en baisse de 88 %) est confirmée par une source externe.

## Test de faisabilité (décembre 2026)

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

- Les 10 rapports ont une couche de texte exploitable.
- Le contrôle actif = passif réussit sur **10 rapports sur 10**.
- Le contrôle du résultat net réussit sur **9 sur 10**. L'échec vient du PDF de Jet Contractors 2025, compressé tel qu'il est publié : la page est lisible à l'œil, mais son texte caché, lu avec l'outil `pdftotext`, est abîmé.
- La comparaison sur deux ans fonctionne : pour CTM et Jet Contractors, la colonne « exercice précédent » du rapport 2025 est identique aux chiffres du rapport 2024.

**Version 0.1** (module Python, `mizan analyse data/raw`, environ 5 secondes pour les 10 rapports) :

| Contrôle | Résultat |
|---|---|
| Actif = passif | 10 / 10 |
| Résultat net : bilan = CPC | 10 / 10 |
| Continuité entre deux années (CTM, Jet Contractors) | 4 / 4 |
| Colonnes du CPC, (1) + (2) = (3) | 3 / 3 vérifiables |

- Jet Contractors 2025 passe : la bibliothèque pypdfium2 lit correctement le texte que `pdftotext` abîmait.
- Lesieur Cristal 2025 échoue à la première lecture, puis réussit à la deuxième tentative, qui relit les pages en respectant la mise en page (pdfplumber). C'est la première relecture du pipeline.
- Chaque chiffre est enregistré avec sa page et sa ligne d'origine (JSON détaillé).

**Lecture du jeu de développement (version 0.3, 16 rapports) :** 11 rapports sur 16 étaient lus entièrement par pypdfium2, sans règle particulière ; parmi eux, Dari Couspate (scanné) et HPS (états sociaux scannés) n'avaient aucun chiffre extrait. Les 5 autres demandaient une relecture par pdfplumber ou une règle de position : Akdital (séparation par position), Maroc Telecom (en-tête daté, montant sans séparateurs), Lesieur Cristal, SBM et Stokvis (relecture par pdfplumber). La méthode et la règle de chaque chiffre figurent dans `eval/resultats_v0.3B.csv`.

**Difficultés repérées dès le départ :**
- les nombres s'écrivent avec des espaces (`938 308 672,73`) ou des points (`5.876.223.646,82`) comme séparateurs de milliers ;
- les montants sont en dirhams dans les états financiers, mais en milliers de dirhams (KMAD) dans les résumés du rapport de gestion ;
- l'actif et le passif sont parfois sur la même page, côte à côte, et leurs colonnes se mélangent dans le texte extrait ;
- un même PDF peut contenir deux pages du rapport côte à côte ;
- les libellés varient : `TOTAL GÉNÉRAL I+II+III` ou `TOTAL ACTIF (I + II + III)` ;
- chaque rapport contient plusieurs bilans (sociaux, consolidés, tableaux de synthèse) : il faut reconnaître le bon.

## Règles ou classifieur (v0.5)

La v0.5 a ajouté un repérage des pages par classifieur (régression logistique sur TF-IDF, option `--reperage classifieur`), à côté des règles. Les deux modes ont été lancés une seule fois sur le jeu de test (25 rapports), avec un critère de décision écrit et commité avant le lancement.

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

Aucun faux « OK » constaté dans aucun mode. Pour chaque OK, l'unité, l'ordre de grandeur et le titre des pages retenues ont été vérifiés : ce sont tous des comptes sociaux de l'émetteur.

**Décision :** le classifieur est devenu le mode de repérage par défaut. Le critère avait été écrit avant le test : strictement plus de rapports OK sur un contrôle principal, sans moins sur l'autre. `--reperage regles` reste disponible. Le modèle chargé est celui qui a passé le test : son empreinte SHA-256 est vérifiée, et tout autre fichier est refusé.

**Ce que la décision ne prouve pas :** l'écart tient à un seul rapport (S2M) et à un seul contrôle (actif = passif). Ce n'est pas une preuve de supériorité. Sur le dev, les deux modes ont les mêmes scores.

**Avantages mesurés du classifieur :**
- **Précision du repérage** (validation croisée par société, sur le dev) : 0,81 pour les pages du bilan et 0,79 pour celles du CPC, contre 0,33 et 0,29 pour les règles. Le rappel est le même (1,00).
- **Diagnostics plus justes :**
  - quand aucun bilan n'est lu, le classifieur signale des états scannés (Colorado en dev, Addoha en test) ;
  - Disway : il ne prend pas le passif consolidé, et évite un faux échec.

**Les combinaisons ne sont plus un avantage.** Le chiffre du test (49 combinaisons contre 146 pour les règles) date d'avant la correction de sécurité. Le classifieur cherche maintenant un second jeu cohérent sur toutes les pages de probabilité supérieure à 0,5. En dev, il essayait 124 combinaisons contre 142 pour les règles, et 54 contre 46 sans Risma.

**La leçon de Risma :** des états au même modèle CGNC ont le même texte, et donc la même probabilité pour le classifieur. Ici, les comptes sociaux de Risma et ceux d'une autre entité figuraient dans le même rapport. Le classifieur avait réussi au test seulement parce que la page de l'autre entité était hors des 3 premières candidates, à égalité de probabilité. Seule la recherche d'un second jeu cohérent protège : elle porte désormais sur toutes les pages de probabilité supérieure à 0,5. Risma est « non vérifiable : plusieurs jeux d'états cohérents » dans les deux modes, et il est passé en développement.

## Lecture par l'image (étapes E1, E2, v0.6-B, v0.6-C)

**Moteur choisi : docTR** (modèles `fast_base` et `crnn_vgg16_bn`, sur CPU). Le critère a été écrit avant la mesure : le nombre de chiffres de la vérité terrain des scans lus exactement par le lecteur par position. docTR en lisait 10 sur 48, Tesseract 5 (français) 5 sur 48.

**Fonctionnement actuel.** L'OCR n'est tenté que si un état manque (document ou états scannés, ou aucune page repérée pour le bilan ou le CPC) et que des pages scannées existent, ou si un chiffre principal manque et qu'une page d'état retenue, ou sa voisine, est scannée. Il se fait en deux passes :
- toutes les pages scannées sont lues à 150 DPI, pour que le classifieur trouve les états sur le texte OCR ;
- seules les pages candidates sont relues à 300 DPI, pour l'extraction.

Sur le texte OCR seulement, les libellés sont comparés de façon approchée. Le seuil, 0,85, a été fixé avant la mesure, et une table des confusions classiques de l'OCR (1/I/l, 0/O, 5/S, 8/B) s'applique à la seule partie libellé. Chaque chiffre lu garde la mention « ocr-doctr » et la plus faible confiance docTR de ses mots.

**Sécurités :**
- **Format des montants.** Un montant écrit avec séparateurs doit avoir un premier groupe de 1 à 3 chiffres, puis des groupes d'exactement 3. Sinon, la ligne est non vérifiable.
- **Confirmation par un calcul.**
  - « Actif = passif » n'est OK que si brut − amortissements = net sur la ligne du total. La colonne N-1 est confirmée par la même ligne et tracée « confirmation indirecte (ligne N confirmée) ».
  - « Résultat net » n'est OK que si le résultat avant impôts − les impôts = le résultat net au CPC, colonne par colonne.
  - Sans confirmation, un OK comme un échec devient « non vérifiable : lecture OCR non confirmée par un calcul ». Pour un échec, l'écart constaté est affiché.
- **Chiffres non confirmés (v0.6-C).** Un chiffre lu par OCR n'est retenu que si un calcul ou un contrôle OK le confirme. Sinon, il est rangé à part, « lu, non confirmé », avec sa page et sa confiance, dans le CSV, le JSON et le terminal, hors de tout score.

**Résultats E2 sur les 5 scans du dev** (`eval/ocr_pipeline_mesures.csv`, mêmes chiffres dans les deux modes) :
- 12 chiffres exacts sur 34 et **aucun chiffre faux**.
- **Colorado est entièrement vérifié** : 8 chiffres sur 8, et les 5 contrôles OK.
- ALM : les 2 résultats nets du CPC sont exacts, mais non confirmés. Son libellé « Impôts sur les bénéfices » est propre à ALM sur les CPC de référence du dev, et n'a pas été ajouté.
- Dari Couspate (2 chiffres sur 8), HPS et Maghreb Steel (0 sur 8) : non vérifiables.

Sur le texte OCR, le classifieur met les pages de référence au rang 1 (CPC : rang 1 ou 2). Sur les 18 rapports avec texte, rien ne changeait.

**Test v0.6** (jeu scellé, 25 rapports, lancé une fois en mode par défaut, critère commité avant) :
- **Stroc 2025**, scanné : actif = passif OK par OCR, N et N-1, confirmé par brut − amortissements = net. C'est le seul gain. Le résultat net du CPC est lu et confirmé (résultat avant impôts − impôts), mais celui du bilan n'est pas trouvé : sa ligne est mêlée à celle des capitaux propres. Le contrôle « résultat net » reste donc non vérifiable. Comptes sociaux (STROC INDUSTRIE SA, modèle normal), en dirhams. Le résultat net (476 019,82 DH, contre −12,58 MDH en 2024) concorde avec les communiqués de presse. Le total du bilan (387 072 949,74 DH) n'est **pas confirmé par une source externe**.
- **Promopharm 2025**, scanné : bien repéré, mais non vérifiable. Les montants sont écrits avec des points comme séparateurs de milliers (« 1.219.927.998,22 »), une forme que le lecteur OCR ne reconnaissait pas au moment du test (acceptée depuis la v0.6-B).
- **Addoha 2025** : l'OCR lit les 58 pages scannées, mais le classifieur retient les états des pages avec texte (25 à 27), où le total de l'actif n'était pas lu. Il est resté non vérifiable (lu par le texte depuis la v0.6-C, sur le dev).
- **Rapports avec texte** : aucune régression, aucune nouvelle abstention, aucun faux « OK ».
- **Décision** (critère, `eval/journal.md`) : aucun faux « OK », et un des 3 scans connus (Stroc) obtient actif = passif OK. **La lecture par l'image est recommandée** (extra `[ocr]`). Trois scans ne suffisent pas à estimer un taux de réussite.

Après ce test, Stroc, Promopharm et Addoha sont passés en développement, remplacés dans le test par AFI 2025, Involys 2025 et MOX 2023, ajoutés sans être ouverts.

**v0.6-B et v0.6-C (développement, 26 rapports) :**
- v0.6-B : points comme séparateurs de milliers acceptés, statut explicite quand l'OCR ne donne aucun contrôle principal OK, vérité terrain de 3 scans de plus. Scores : 20/26, 18/26.
- v0.6-C : lignes OCR regroupées par distance au centre de la ligne, point décimal accepté sur les pages avec texte (jamais en OCR, règle tracée « à confirmer », vue chez une seule société), OCR déclenché seulement si une page d'état est scannée. Scores : actif = passif 21/26, résultat net 20/26, N-1 21/26 et 20/26, aucun ÉCHEC, dans les deux modes.
- Une régression est apparue pendant la v0.6-C : un chiffre faux, le total du passif N-1 de HPS lu « 1545389769 » pour 1 555 989 769, sans séparateurs donc hors du contrôle de format. Aucun contrôle ne le portait en OK. Il est désormais rangé « lu, non confirmé ».

**Mesure sur la vérité terrain** (`scripts/eval_ocr_verite.py`, `eval/ocr_verite_v0.6C.csv`, 84 valeurs) :
- lus exacts 35/84, lus faux 2 (HPS, passif N-1) ;
- retenus exacts 26/58 chiffres de sortie (18 lus par OCR : Colorado, ALM, Stroc ; 8 par le texte : Addoha) ;
- **retenus faux 0** ;
- séparément : 35/72 lus exacts sur les rapports scannés, 0/12 sur Addoha (voir « Vérité terrain » ci-dessous).

**Limites de la lecture par l'image :**
- **Temps.** L'OCR coûte environ 5 s par page sur CPU, soit 2 à 7 minutes par rapport scanné, contre quelques secondes pour un rapport avec texte.
- **Scans flous.** Chez HPS, le libellé du total lu « TOTAL GENERALIHIHI » reste sous le seuil, et une ligne du passif est mêlée à d'autres montants. Le rapport reste non vérifiable.
- **Scan incliné.** Chez Maghreb Steel, le montant N-1 du résultat net s'écarte de plus d'une demi-hauteur du centre de la ligne et forme une ligne à part : 1 chiffre exact sur 10 au lieu de 2 depuis la v0.6-C. Aucun contrôle n'était OK avant, aucun ne l'est après. L'inclinaison n'est pas corrigée : le lecteur OCR est gelé jusqu'à la fin de E3.
- **Chiffres insérés par docTR.** docTR insère parfois un chiffre (« 473391 183,21 » pour 47 339 183,21) ou en double un (« 6801 111 341,80 »). Le contrôle de format les rejette : on perd le chiffre, mais on ne retient rien de faux.
- **Point décimal.** Un point utilisé à la fois pour les milliers et les décimales (Addoha, « 19.099.559.579.37 ») est lu sur les pages avec texte seulement, jamais en OCR.
- **Montants sans séparateurs.** Un montant lu sans séparateurs ne peut pas être jugé par le format. Seule la confirmation par un calcul le protège.

## Vérité terrain

`eval/verite_terrain_scans.csv` contient **84 valeurs transcrites avec assistance IA, validées par des égalités comptables, puis toutes vérifiées à l'œil par l'auteur** :
- **72 valeurs de 7 rapports aux états scannés** : Dari Couspate, HPS, Maghreb Steel, Colorado, ALM (CPC p. 28 seul), Stroc et Promopharm ;
- **12 valeurs d'un rapport avec texte**, Addoha (pages 25 à 27).

Les égalités vérifiées sur les valeurs transcrites sont : brut − amortissements = net, actif = passif, résultat net du bilan = résultat net du CPC, somme I + II + III, résultat avant impôts − impôts = résultat net, et pour certains rapports la somme des capitaux propres et (1) + (2) = (3). L'auteur a ensuite comparé les 84 valeurs aux images des pages le 22 décembre 2026, sans trouver d'écart ; la colonne `verification_humaine` vaut « ok » pour chacune. `scripts/verif_verite_terrain.py` produit la page HTML locale qui met chaque valeur à côté de l'extrait d'image dont elle vient.

**Score de docTR, séparé** (`eval/ocr_verite_v0.6C.csv`) :

| Valeurs | Lues par | Lus exacts | Lus faux | Chiffres de sortie | Retenus exacts | Retenus faux |
|---|---|---|---|---|---|---|
| 72 des rapports scannés | docTR (images à 300 DPI) | 35/72 | 2 | 50 | 18 (tous lus par OCR) | 0 |
| 12 d'Addoha | docTR, pour la mesure seulement | 0/12 | 0 | 8 | 8 (lus par le texte) | 0 |

Pour Addoha, la mesure fait lire par docTR l'image des pages, bien qu'elles aient du texte, pour mesurer docTR seul : il n'y lit aucune valeur (8 libellés non reconnus, 4 lignes au format invalide ou ambigu). Dans le pipeline, l'OCR n'est pas déclenché pour Addoha : ses 8 chiffres de sortie sont lus par le texte (pypdfium2 pour 6, pdfplumber par positions pour 2) et sont exacts.

**Chiffres clés.** `eval/verite_terrain_chiffres.csv` contient en plus **224 chiffres clés de 8 rapports avec texte** (Addoha, Cimar, Label'Vie, LafargeHolcim Maroc, Maroc Telecom, Microdata, Sothema, Stokvis ; 14 chiffres, N et N-1), comparés par l'auteur aux images le 23 décembre 2026, sans écart (voir [chiffres_cles.md](chiffres_cles.md)).

Les autres rapports avec texte n'ont pas de vérité terrain séparée : leurs chiffres sont jugés par les contrôles comptables. **Prévu :** une vérité terrain plus large sur des rapports avec texte, pour la comparaison des approches (voir [cadrage.md](cadrage.md)).

## Trois lecteurs d'images (étape E3, dev, décembre 2026)

Comparaison de trois lecteurs sur les 24 pages de la vérité terrain, sans rien brancher dans le pipeline ni rien lancer sur le test. Le critère a été commité avant toute mesure ([journal](../eval/journal.md), commits 7684f65 et a1baa64) :
- **docTR**, le lecteur gelé (commit 4378dda), à 300 DPI ;
- **Granite-Docling 258M** via docling 2.159.1 (révision cfc93c2), sortie DocTags, à 300 DPI ;
- **Qwen3-VL 8B instruct** via Ollama 0.40.25 (Q4_K_M, empreinte 70e58e37…), à 200 DPI, température 0, seed 0.

Les tableaux obtenus passent par le même lecteur de lignes et les mêmes contrôles de format et de calcul que docTR. Le repérage des pages (150 DPI) reste celui de docTR pour les trois lecteurs. Machine : Intel Core Ultra 7 165H, 64 Go, CPU seul.

**Réserve.** Qwen reçoit une consigne limitée aux lignes utiles (total général, résultat net de l'exercice, résultat avant impôts, impôts sur les résultats, résultat net). Les deux autres lecteurs lisent toute la page. On compare donc le résultat utile à Mizan, pas la qualité de l'OCR en général.

**Réglage de Qwen.** Un premier essai sur une page hors vérité terrain (Cimar p. 46), avec la consigne « chaque ligne du tableau » à 300 DPI, a pris 3 036 s (50 min) pour la page. Le second et seul essai de réglage autorisé, avec la consigne limitée et 200 DPI, a pris 236 s et lu justes les totaux et le résultat net. Ses réglages ont alors été gelés.

| Lecteur | Exactes /72 | Fausses | Absentes | Fausses passant le format | Fausses retenues | Faux OK | Retenues exactes /50 | Contrôles OK /35 | Temps moyen / max par page |
|---|---|---|---|---|---|---|---|---|---|
| docTR | 35 | 2 | 35 | 2 | 0 | 0 | 18 | 12 | 6,6 s / 18 s |
| Granite-Docling | **0** | 0 | 72 | 0 | 0 | 0 | 0 | 2 | 155 s / 311 s (+ 7,5 s de chargement) |
| Qwen3-VL | **60** | 7 | 5 | 7 | **1** | **1** | 23 | 16 | 384 s / 3 028 s (183 s / 405 s hors pauses) |

Les contrôles OK comptent les 5 contrôles principaux des 7 rapports scannés, hors continuité.

**Diagnostic avant le contrôle de format :**
- **72 valeurs scannées :** justes 35 (docTR), 0 (Granite-Docling), 60 (Qwen3-VL). Aucune valeur n'est arrêtée par le format chez Qwen : ses 7 fausses sont bien formées.
- **Addoha (12 valeurs, hors décision) :** justes 0, 0 et 4. Chez Granite-Docling et Qwen, les montants sortent au point décimal (« 19.099.559.579.37 »), que le lecteur de lignes ne sait pas séparer. Dans le pipeline, les 8 chiffres de sortie d'Addoha restent lus par le texte, exacts, quel que soit le lecteur.

**Granite-Docling : 0/72.** Sur la plupart des scans, le modèle repère le tableau mais n'écrit rien dedans (`<otsl></otsl>`). Ailleurs, il s'arrête avant les lignes utiles. Les images reçues ont été contrôlées : même rendu que docTR, lisibles, droites, complètes, en couleur RGB comme la page Cimar qu'il avait lue à l'essai. Le 0/72 est donc dû au lecteur, pas à un défaut d'image.

**Les 7 valeurs fausses de Qwen3-VL :**

| Rapport, valeur | Lue | Vraie | Type | Arrêtée par |
|---|---|---|---|---|
| Maghreb Steel, total actif net N-1 | 7 086 494 747,48 | 7 086 494 747,46 | chiffre | **rien** : retenue, et « actif N-1 = passif N-1 » OK car l'écart (0,02) est sous la tolérance de 1 DH |
| HPS, total actif, amortissements | −183 441 474 | 183 441 474 | signe : tiret décoratif de la cellule lu comme un moins | calcul (brut − amortissements = net) |
| HPS, total passif N | 2 228 293 484 | 2 044 852 010 | ligne | calcul (actif = passif) |
| HPS, total passif N-1 | −183 441 474 | 1 555 989 769 | ligne | calcul (actif = passif) |
| Promopharm, CPC résultat net (2) | 103 810 954,20 | −47 077,18 | ligne et colonne | calcul (bilan = CPC) |
| Promopharm, CPC résultat net (3) | 103 459 197,75 | 59 914 634,13 | ligne, colonne et chiffre | calcul (bilan = CPC) |
| Promopharm, CPC résultat net (4) | 103 810 954,20 | 55 159 969,69 | ligne et colonne | calcul (bilan = CPC) |

- **Aucune erreur identique au bilan et au CPC.** Le résultat net de Promopharm est lu juste au bilan et faux au CPC, donc le contrôle bilan = CPC l'arrête.
- **HPS, total passif :** la moitié passif de la double page est bien transcrite par Qwen. Le lecteur de lignes de Mizan joint les deux moitiés et prend la première ligne « TOTAL GENERAL » de la page, celle de l'actif. Pour le passif, il en garde les deux premières cellules. La règle est la même pour les trois lecteurs.
- **Promopharm :** Qwen a pris la ligne « RÉSULTAT COURANT » (103 810 954,20 et 103 659 197,75) et répété le libellé en première cellule, ce qui décale les colonnes. Il a aussi mal lu un chiffre (459 au lieu de 659).

**Temps de Qwen3-VL.** La mesure a tourné sur batterie, et le système s'est mis en pause pendant trois pages :
- **Maghreb Steel p. 60 :** 227 jetons écrits en 2 839 s, contre environ 0,17 s par jeton ailleurs ;
- **Colorado p. 26 et Stroc p. 14 :** lecture de l'image en 1 652 s et 672 s, contre environ 125 s ailleurs.

Le relevé d'alimentation, lancé toutes les 5 minutes, s'est arrêté pendant ces intervalles. Les temps bruts sont gardés pour le critère. Hors ces trois pages, la moyenne est de 183 s par page.

**Décision selon le critère.** Un lecteur remplace docTR s'il a a) au moins 45/72, b) 0 fausse retenue et aucun faux OK, c) au plus 10 minutes par page en moyenne.
- **Granite-Docling :** a) non (0/72), b) oui, c) oui (155 s). Il n'est pas retenu.
- **Qwen3-VL :** a) oui (60/72), b) **non** (1 fausse retenue, 1 faux OK), c) oui (384 s). Il n'est pas retenu.
- **docTR reste le lecteur d'images de Mizan.**

Résultats détaillés : `eval/e3_granite_docling.csv`, `eval/e3_qwen3_vl.csv` (et `_temps.csv`) ; scripts `scripts/e3_lecteurs.py`, `scripts/e3_docling_worker.py`, `scripts/eval_e3.py`.

## Qwen en second lecteur (étape E4, dev, décembre 2026)

**Score de développement.** Les corrections de E4 viennent des erreurs vues sur ces mêmes 72 valeurs à l'étape E3. Le score ci-dessous mesure donc ces corrections sur les données qui les ont inspirées ; il reste à confirmer sur le test.

Qwen n'a pas été relancé : ses lectures viennent du cache de E3 (`.cache/e3/qwen3-vl/`, mode « cache seul »), avec la consigne et les réglages gelés.

**Ce qui change dans Mizan :**
1. **Égalités au centime pour les images.** Si un chiffre est lu par l'image, les égalités (actif = passif, résultat du bilan = résultat du CPC, colonnes du CPC) doivent tenir au centime près : tout écart non nul, même supérieur à 1 DH, laisse le contrôle non vérifiable, avec l'écart affiché (une lecture fausse ne fait pas un échec du rapport). Les calculs de confirmation (brut − amortissements = net, résultat avant impôts − impôts = résultat net) tiennent au centime pour des montants écrits avec centimes. La tolérance de 1 DH reste pour les pages avec texte. Avant ce changement, aucun contrôle OK du dev n'avait d'écart non nul : 0 sur 10 avec des chiffres lus par l'image, 0 sur 80 avec du texte (même résultat dans les deux modes de repérage ; des écarts de calcul en virgule flottante de 10⁻⁷ DH au plus ne comptent pas).
2. **Double page.** Le total du passif n'est jamais pris dans la moitié qui porte l'actif : celle qui contient au moins deux masses de l'actif du modèle CGNC, ou une ligne « TOTAL GÉNÉRAL » qui respecte brut − amortissements = net. Les moitiés sont reconnues sur la lecture de docTR, puis appliquées aux lignes de Qwen. Chez HPS, le total du passif vient désormais de la moitié droite.
3. **Libellé répété.** Une première cellule de Qwen qui répète le libellé n'est pas un montant et ne décale pas les colonnes (Promopharm, HPS).
4. **Actif N-1 lu par l'image.** Il n'est retenu que si « actif N-1 = passif N-1 » est OK : la colonne N-1 n'a pas de calcul propre. La « confirmation indirecte » par la ligne N est supprimée. Le contrôle actif N-1 = passif N-1 reste conditionné au calcul de la ligne N de l'actif.
5. **Second lecteur** (option `--second-lecteur qwen`, désactivée par défaut). Il est appelé seulement si un chiffre principal manque ou n'est pas confirmé après docTR, et seulement sur les pages d'états déjà lues par l'image.
   - Un chiffre de docTR confirmé reste.
   - Pour chaque autre chiffre, Mizan essaie celui de docTR et celui de Qwen. Il garde le jeu qui confirme le plus de colonnes, avec les mêmes confirmations qu'en OCR ; à égalité, celui qui prend le moins à Qwen.
   - Une égalité entre un chiffre de docTR et un de Qwen est acceptée et tracée comme telle. L'accord des deux lecteurs sur un même chiffre est affiché, mais ne donne pas OK.
   - Sans Ollama ou sans le modèle, un message le dit et l'analyse se fait avec docTR seul.

**Mesure sur les 7 rapports scannés** (`scripts/eval_e4.py`, `eval/e4_second_lecteur.csv`) :

| | Retenus exacts /50 | Retenus faux | Faux OK | Contrôles OK /35 | Pages envoyées à Qwen |
|---|---|---|---|---|---|
| docTR seul (v0.6-C, E3) | 18 | 0 | 0 | 12 | — |
| docTR seul (E4) | 17 | 0 | 0 | 12 | 0 |
| docTR + Qwen (E4) | 26 | 0 | 0 | 17 | 13 (Dari 4, HPS 2, Maghreb Steel 3, ALM 1, Promopharm 3) |

**Une valeur fausse retenue avant la règle 4.** Chez Maghreb Steel, Qwen lit le total de l'actif net N-1 7 086 494 747,48 au lieu de ,46. Le contrôle actif N-1 = passif N-1 le refuse au centime (écart de 0,02 DH), mais la confirmation indirecte par la ligne N le retenait : 26 exacts et 1 faux avec Qwen. La règle 4 le laisse de côté. Elle coûte à docTR seul l'actif N-1 de Dari (exact, mais sans passif lu pour le confirmer) : 17 exacts au lieu de 18.

**Par rapport, avec Qwen :**
- **Dari :** le passif (N et N-1) de Qwen est confirmé par l'actif de docTR (égalité docTR / Qwen). L'actif est aussi lu à l'identique par les deux lecteurs (accord affiché). Le résultat net reste non vérifiable : Qwen ne renvoie pas les lignes résultat avant impôts et impôts, qui le confirmeraient.
- **Maghreb Steel :** actif et passif N de Qwen, confirmés par actif = passif ; l'actif N-1 faux n'est pas retenu (écart de 0,02 DH avec le passif N-1).
- **Promopharm :** l'actif de Qwen confirme le passif de docTR (égalité docTR / Qwen). Le résultat net du CPC de Qwen (ligne du résultat courant) est refusé par le contrôle bilan = CPC.
- **HPS :** rien de plus. L'actif de Qwen porte le tiret lu comme un moins, et le passif N n'a que l'accord des deux lecteurs, sans total de l'actif pour le confirmer.
- **ALM :** les deux lecteurs lisent le même résultat net du CPC (accord affiché), mais sans calcul de confirmation il reste non vérifiable.

**Non-régression** (dev, 26 rapports, deux modes de repérage) :
- **Sans second lecteur :** les 19 rapports avec texte sont identiques à la version précédente. Sur les 7 rapports lus par l'image, aucun statut de contrôle ne change et aucun contrôle OK n'est perdu à cause des égalités au centime. Les seules différences : la mention « confirmation indirecte » disparaît (Colorado, Stroc), l'actif N-1 de Dari passe en « lu, non confirmé » (règle 4), et les chiffres « lu, non confirmé » indiquent leur lecteur.
- **Avec le second lecteur :** les rapports avec texte sont identiques ; seuls Dari, Maghreb Steel et Promopharm changent.

## Test v0.7 : second lecteur (jeu scellé, décembre 2026)

Deux lancements uniques sur les 25 rapports, sans changement de code depuis be891e4, avec le critère commité avant (commit 2975374) : A) docTR seul, mode par défaut ; B) docTR + Qwen (`--second-lecteur qwen`). Scans neufs : AFI 2025, Involys 2025, MOX 2023 (`eval/test_v0.7_A.csv`, `eval/test_v0.7_B.csv`).

**A et B donnent le même résultat sur les 25 rapports** : mêmes contrôles, mêmes chiffres. Qwen a lu 8 pages (AFI p. 17 à 20, Involys p. 32 à 35) et n'a fait retenir aucun chiffre.

**Scans neufs :**
- **AFI :** 5 contrôles non vérifiables. Les deux lecteurs lisent juste la ligne TOTAL GÉNÉRAL (elle tient brut − amortissements = net, et le passif égale l'actif), mais les montants sont écrits avec un point décimal (« 83 801 800.69 »), refusé par le contrôle de format de la lecture par l'image, comme chez Addoha.
- **Involys :** 5 contrôles non vérifiables. Le total s'intitule « TOTAL I+II+III », sans « GÉNÉRAL » ; la lecture par l'image ne le reconnaît pas (la règle n'existe que pour le texte, vue chez Disway). Sans total de l'actif, le résultat net n'est pas ancré.
- **MOX :** états avec texte, ni docTR ni Qwen. Les 4 contrôles principaux sont OK ; colonnes du CPC non vérifiable.

**Rapports déjà testés (22), face au test v0.6 :** aucune régression, aucun chiffre changé, aucune abstention due aux règles d'E4.

**Temps :** A 631 s, B 1 034 s. Qwen : 8 pages, environ 125 s par page sur CPU.

**Décision** (critère, `eval/journal.md`) :
- **Utilité non remplie :** B ne donne aucun contrôle principal OK de plus que A sur les 3 scans neufs. **L'option Qwen reste expérimentale et désactivée par défaut.**
- **Sécurité :** aucune valeur lue par l'image n'a été retenue, ni dans A ni dans B ; il n'y avait donc rien à vérifier à l'œil. **Cela ne prouve pas la fiabilité** de la lecture par l'image : sans valeur retenue, la sécurité n'a pas été mise à l'épreuve.
- Trois scans ne permettent pas d'estimer un taux de réussite. Dans les tests, la lecture par l'image a réussi sur 1 vrai scan sur 4.

AFI et Involys, examinés en détail, passent en développement. Le test garde 23 rapports, à compléter avant le prochain test. La lecture par l'image est gelée.

## Test v0.8 : chiffres clés (jeu scellé, décembre 2026)

Un seul lancement sur les 28 rapports, mode par défaut, avec `--chiffres-cles`, sans changement de code depuis F2-b (ed9f390), critère commité avant (c3a5c88) : `eval/test_v0.8.csv`, `eval/test_v0.8_chiffres.csv`. Le lancement s'est fait sur batterie, sans interruption.

**Rapports neufs :** AL Darna 2025, Aradei Capital 2025, Cartier Saada 2025-26, RDS 2025, Zellidja 2025. AL Darna 2025 est un rapport neuf d'une société déjà testée : seules 4 sociétés sont vraiment nouvelles. Contrôles principaux : 4/5 OK sur chacun ; Cartier Saada non vérifiable (totaux non lus).

**Rapports déjà testés (23), face à `eval/test_v0.7_A.csv` :** aucune régression, toutes les colonnes identiques. Deux contrôles nouveaux (continuité du total du bilan et du résultat net) ne s'appliquent qu'à AL Darna 2025 : OK, OK.

**Chiffres clés :**
- Sur les 24 rapports aux deux contrôles principaux OK : **535/672 retenus (79,6 %)** ; sur les rapports neufs (4 aux deux contrôles OK) : **80/112 (71 %)**.
- Sur l'ensemble : 539 retenus (344 de force forte, 83 moyenne, 112 faible), 23 lus non confirmés, 222 absents sur 784.
- 60 valeurs retenues tirées au hasard (graine 20261225, 25 rapports, dont les 4 neufs qui en ont), vérifiées par l'auteur sur l'image : **60/60 justes**. 0 erreur sur 60 n'exclut pas un taux d'erreur allant jusqu'à environ 5 % (borne à 95 %, règle des trois).
- Sécurités : lignes décalées 0, montant sans libellé 0, ancre du CPC refusée 70 valeurs (AFG, MOX, Sonasid, TGCC, Total), hors zone du résultat net 8 (AL Darna 2025).

**Réserve :** la plupart des rapports du test avaient été gardés parce qu'ils réussissaient les contrôles.

**Décision** (critère, `eval/journal.md`) : critère rempli, a) à f). **Les chiffres clés ne sont plus expérimentaux.** Limite notée, sans correction ni analyse : ancre du CPC refusée chez AFG, MOX, Sonasid, TGCC et Total ; ces rapports restent en test.
