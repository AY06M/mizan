# Classifieur de pages : évaluation croisée par société

Jeu de développement : 1768 pages avec texte, 19 sociétés (une société laissée de côté par tour ; CTM et Jet Contractors, deux années chacune, restent ensemble). Pages scannées exclues. Seuil de décision : 0,5.

## Précision et rappel par état

Les règles ne distinguent pas l'actif du passif : elles sont mesurées sur « bilan » (actif ou passif). Les modèles le sont aussi, une page étant « bilan » si elle est prédite actif ou passif.

| Modèle | Actif P | Actif R | Passif P | Passif R | Bilan P | Bilan R | CPC P | CPC R |
|---|---|---|---|---|---|---|---|---|
| a) règles actuelles | — | — | — | — | 0.27 | 1.00 | 0.24 | 1.00 |
| b) logistique, variables | 0.83 | 1.00 | 0.79 | 1.00 | 0.76 | 1.00 | 0.77 | 1.00 |
| c) logistique, texte (TF-IDF) | 0.68 | 1.00 | 0.83 | 1.00 | 0.81 | 1.00 | 0.79 | 1.00 |
| d) gradient boosting, variables | 0.77 | 0.89 | 0.85 | 0.89 | 0.76 | 0.90 | 0.77 | 0.87 |

Effectifs (vrais positifs, faux positifs, faux négatifs) :

- a) règles actuelles : bilan 29/77/0 ; cpc 23/72/0
- b) logistique, variables : actif 19/4/0 ; passif 19/5/0 ; cpc 23/7/0 ; bilan 29/9/0
- c) logistique, texte (TF-IDF) : actif 19/9/0 ; passif 19/4/0 ; cpc 23/6/0 ; bilan 29/7/0
- d) gradient boosting, variables : actif 17/5/2 ; passif 17/3/2 ; cpc 20/6/3 ; bilan 26/8/3

## Rang de la vraie page

Pour chaque rapport, les pages sont triées par score. Rang de la vraie page la mieux classée ; pour le CPC, la page qui porte le résultat net. Rapports dont la vraie page est scannée exclus du calcul pour cet état.

| Modèle | Actif 1re | Actif top 3 | Passif 1re | Passif top 3 | CPC 1re | CPC top 3 | Tous les états 1ers |
|---|---|---|---|---|---|---|---|
| b) logistique, variables | 16/18 | 18/18 | 18/18 | 18/18 | 14/17 | 17/17 | 13/17 |
| c) logistique, texte (TF-IDF) | 17/18 | 18/18 | 18/18 | 18/18 | 16/17 | 17/17 | 15/17 |
| d) gradient boosting, variables | 17/18 | 18/18 | 18/18 | 18/18 | 15/17 | 16/17 | 14/17 |

## Variables les plus influentes (régression logistique, variables)

Coefficients sur les variables transformées (log(1 + x), puis centrées réduites), modèle entraîné sur tout le jeu de développement.

- **bilan actif** : pour lib_actif (+1.34), suiv_n_romains (+0.76), suiv_part_lignes_montant (+0.76), suiv_lib_passif (+0.75), prec_long_moy_lignes (+0.64), n_montants (+0.40), suiv_lib_cpc (+0.37), part_lignes_montant (+0.37)
  ; contre suiv_cons_part_du_groupe (-0.91), suiv_lib_actif (-0.88), cons_goodwill (-0.77), prec_part_lignes_montant (-0.74), lib_cpc (-0.71)
- **bilan passif** : pour lib_passif (+2.09), suiv_lib_cpc (+0.84), part_lignes_montant (+0.84), suiv_n_romains (+0.62), long_moy_lignes (+0.59), prec_lib_actif (+0.56), n_romains (+0.44), n_montants (+0.27)
  ; contre cons_part_du_groupe (-0.67), prec_lib_passif (-0.65), cons_goodwill (-0.59), prec_lib_cpc (-0.48), cons_consolide (-0.44)
- **CPC** : pour n_romains (+1.80), lib_cpc (+1.32), suiv_lib_cpc (+1.20), n_montants (+0.74), prec_lib_passif (+0.58), prec_part_lignes_montant (+0.57), suiv_lib_actif (+0.45), suiv_part_lignes_montant (+0.35)
  ; contre lib_actif (-1.01), n_variation (-0.75), lib_passif (-0.73), position (-0.72), suiv_n_caracteres (-0.63)

## Erreurs restantes (page classée 1re à tort)

Nature d'après eval/pages_faux_reperages.csv et eval/pages_natures_complementaires.csv. Pour le CPC, la cible est la page du résultat net : une première page de CPC classée 1re compte comme erreur.

- **b) logistique, variables** : 5 erreur(s)
  - Jet Contractors 2025, bilan actif : vraie page au rang 2 ; 1re = p. 60 (consolidé (rapport des commissaires aux comptes et bilan consolidé (double page)))
  - Microdata 2024, bilan actif : vraie page au rang 2 ; 1re = p. 26 (autre (bilan actif d'une filiale (DGSM)))
  - Disway 2024, CPC : vraie page au rang 2 ; 1re = p. 30 (CPC)
  - Microdata 2024, CPC : vraie page au rang 2 ; 1re = p. 46 (CPC)
  - Stokvis 2025, CPC : vraie page au rang 2 ; 1re = p. 12 (CPC)
  - faux positifs au seuil 0,5, par nature : consolidé 8, autre état 5, autre 3
    - bilan actif : Jet Contractors 2025 p. 57, score 0.95, autre état (B12 passage du résultat comptable au résultat fiscal)
    - bilan actif : Jet Contractors 2025 p. 60, score 1.00, consolidé (rapport des commissaires aux comptes et bilan consolidé (double page))
    - bilan actif : Label'Vie 2025 p. 53, score 0.99, consolidé (bilan consolidé (actif) au modèle normal)
    - bilan actif : Microdata 2024 p. 26, score 1.00, autre (bilan actif d'une filiale (DGSM))
    - bilan passif : Jet Contractors 2024 p. 46, score 0.96, consolidé (bilan consolidé (actif) au modèle normal)
    - bilan passif : Jet Contractors 2025 p. 61, score 0.99, consolidé (bilan consolidé (passif) au modèle normal)
    - bilan passif : Label'Vie 2025 p. 54, score 0.93, consolidé (bilan consolidé (passif) au modèle normal)
    - bilan passif : Marsa Maroc 2025 p. 146, score 0.67, autre état (B12 passage du résultat comptable au résultat fiscal)
    - bilan passif : Microdata 2024 p. 27, score 0.55, autre (bilan passif d'une filiale (DGSM))
    - CPC : Jet Contractors 2024 p. 47, score 0.96, consolidé (CPC consolidé au modèle normal)
    - CPC : Jet Contractors 2025 p. 58, score 0.99, autre état (C3)
    - CPC : Jet Contractors 2025 p. 61, score 0.98, consolidé (bilan consolidé (passif) au modèle normal)
    - CPC : Jet Contractors 2025 p. 62, score 0.87, consolidé (CPC consolidé au modèle normal)
    - CPC : Microdata 2024 p. 29, score 0.91, autre (CPC d'une filiale (DGSM))
    - CPC : Cimar 2025 p. 52, score 0.59, autre état (B6 tableau des créances et B7 tableau des dettes)
    - CPC : Cimar 2025 p. 53, score 0.61, autre état (détail des postes du CPC)
- **c) logistique, texte (TF-IDF)** : 2 erreur(s)
  - Jet Contractors 2025, bilan actif : vraie page au rang 2 ; 1re = p. 60 (consolidé (rapport des commissaires aux comptes et bilan consolidé (double page)))
  - Microdata 2024, CPC : vraie page au rang 3 ; 1re = p. 46 (CPC)
  - faux positifs au seuil 0,5, par nature : consolidé 10, bilan passif 5, autre 4
    - bilan actif : CTM 2024 p. 60, score 0.52, bilan passif
    - bilan actif : Jet Contractors 2024 p. 46, score 0.95, consolidé (bilan consolidé (actif) au modèle normal)
    - bilan actif : Jet Contractors 2025 p. 60, score 0.96, consolidé (rapport des commissaires aux comptes et bilan consolidé (double page))
    - bilan actif : Label'Vie 2025 p. 53, score 0.98, consolidé (bilan consolidé (actif) au modèle normal)
    - bilan actif : Microdata 2024 p. 21, score 0.54, bilan passif
    - bilan actif : Microdata 2024 p. 26, score 0.98, autre (bilan actif d'une filiale (DGSM))
    - bilan actif : Microdata 2024 p. 45, score 0.53, bilan passif
    - bilan actif : Disway 2024 p. 29, score 0.51, bilan passif
    - bilan actif : ALM 2025 p. 26, score 0.50, bilan passif
    - bilan passif : Jet Contractors 2024 p. 46, score 0.95, consolidé (bilan consolidé (actif) au modèle normal)
    - bilan passif : Jet Contractors 2025 p. 61, score 0.87, consolidé (bilan consolidé (passif) au modèle normal)
    - bilan passif : Label'Vie 2025 p. 54, score 0.84, consolidé (bilan consolidé (passif) au modèle normal)
    - bilan passif : Microdata 2024 p. 27, score 0.97, autre (bilan passif d'une filiale (DGSM))
    - CPC : Jet Contractors 2024 p. 47, score 0.94, consolidé (CPC consolidé au modèle normal)
    - CPC : Jet Contractors 2025 p. 61, score 0.94, consolidé (bilan consolidé (passif) au modèle normal)
    - CPC : Jet Contractors 2025 p. 62, score 0.97, consolidé (CPC consolidé au modèle normal)
    - CPC : Label'Vie 2025 p. 54, score 0.85, consolidé (bilan consolidé (passif) au modèle normal)
    - CPC : Microdata 2024 p. 29, score 0.93, autre (CPC d'une filiale (DGSM))
    - CPC : Microdata 2024 p. 30, score 0.93, autre (CPC d'une filiale (DGSM), suite)
- **d) gradient boosting, variables** : 3 erreur(s)
  - Microdata 2024, bilan actif : vraie page au rang 2 ; 1re = p. 26 (autre (bilan actif d'une filiale (DGSM)))
  - Cimar 2025, CPC : vraie page au rang 6 ; 1re = p. 53 (autre état (détail des postes du CPC))
  - Disway 2024, CPC : vraie page au rang 3 ; 1re = p. 30 (CPC)
  - faux positifs au seuil 0,5, par nature : consolidé 7, autre état 4, autre 2, commentaire 1
    - bilan actif : Jet Contractors 2025 p. 60, score 1.00, consolidé (rapport des commissaires aux comptes et bilan consolidé (double page))
    - bilan actif : Jet Contractors 2025 p. 71, score 0.55, consolidé (B11 détail des postes du CPC consolidé)
    - bilan actif : Marsa Maroc 2025 p. 141, score 0.94, autre état (B2 tableau des immobilisations)
    - bilan actif : Microdata 2024 p. 26, score 1.00, autre (bilan actif d'une filiale (DGSM))
    - bilan actif : Cimar 2025 p. 51, score 0.70, autre état (B2 tableau des immobilisations)
    - bilan passif : Jet Contractors 2024 p. 25, score 0.98, commentaire (rapport de gestion : financement et résultat)
    - bilan passif : Jet Contractors 2024 p. 46, score 1.00, consolidé (bilan consolidé (actif) au modèle normal)
    - bilan passif : Jet Contractors 2025 p. 61, score 1.00, consolidé (bilan consolidé (passif) au modèle normal)
    - CPC : Jet Contractors 2024 p. 47, score 0.95, consolidé (CPC consolidé au modèle normal)
    - CPC : Jet Contractors 2025 p. 61, score 1.00, consolidé (bilan consolidé (passif) au modèle normal)
    - CPC : Jet Contractors 2025 p. 62, score 0.91, consolidé (CPC consolidé au modèle normal)
    - CPC : Microdata 2024 p. 30, score 0.69, autre (CPC d'une filiale (DGSM), suite)
    - CPC : Cimar 2025 p. 53, score 0.57, autre état (détail des postes du CPC)
    - CPC : Disway 2024 p. 32, score 0.63, autre état (ESG (TFR))

## Analyse

*Section écrite à la main ; les sections précédentes sont produites par `scripts/eval_pages.py`.*

- **Précision.** Les trois modèles font passer la précision de 0,24-0,27
  (règles) à 0,76-0,85, sans perdre de rappel pour les deux régressions
  logistiques (1,00 sur les trois états). Le gradient boosting perd 2 à 3
  vraies pages par état : il est moins sûr sur un jeu aussi petit.
- **Rang.** Le TF-IDF place toutes les pages d'états en tête pour 15
  rapports sur 17 ; les variables, 13 sur 17 (logistique) et 14 sur 17
  (boosting). Dans les trois cas, la vraie page est toujours dans les 3
  premières, sauf une fois pour le boosting (Cimar, CPC au rang 6).
- **Erreurs de rang qui n'en sont pas vraiment.** Disway, Stokvis,
  Microdata (CPC) : la page classée 1re est une autre page du même CPC (la
  première, ou la copie de Microdata en annexe). La cible « page du
  résultat net » les compte comme erreurs.
- **Erreurs restantes, toutes de même nature.** Des pages dont le contenu
  a exactement la forme d'un état social :
  - états consolidés présentés au modèle normal CGNC (Jet Contractors
    2024 et 2025, Label'Vie) : seul le titre dit « consolidé » ;
  - états d'une filiale (Microdata : DGSM) : seul le nom de la société
    les distingue ;
  - autres états CGNC très proches (B2, B12, C3, ESG, détail des postes du
    CPC).
  Les règles actuelles, elles, écartent bien les états consolidés dont le
  titre dit « consolidé » : la confusion est propre aux modèles.
- **Confusion actif/passif** : le TF-IDF donne un score actif de 0,50 à
  0,54 à cinq pages de passif ; au rang, le passif reste 1er partout.
- **Limites.** 19 sociétés, 19 à 23 pages positives par état : un rapport
  de plus ou de moins change les proportions de plusieurs points. Aucun
  réglage d'hyperparamètres n'a été fait ; aucun rapport de test n'a été
  utilisé. Les 420 pages scannées (dont tous les états de Colorado, Dari
  Couspate, HPS et Maghreb Steel) restent hors de portée d'un classifieur
  de texte.
