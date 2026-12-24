# Chiffres clés : cadrage (étape F1)

Cadrage de l'extraction de 14 nouveaux chiffres, pour l'exercice N et l'exercice N-1. Il porte uniquement sur le jeu de développement, sur les rapports avec texte. L'extraction n'est pas encore écrite. La vérité terrain associée est dans [`eval/verite_terrain_chiffres.csv`](../eval/verite_terrain_chiffres.csv).

## 1. Où lire chaque chiffre

Les colonnes suivent le modèle normal du CGNC :
- **CPC** : (1) propres à l'exercice, (2) concernant les exercices précédents, (3) totaux de l'exercice = (1) + (2), (4) totaux de l'exercice précédent. N est la colonne (3), N-1 la colonne (4).
- **Bilan actif** : brut, amortissements et provisions, net de l'exercice, net de l'exercice précédent. N est le net de l'exercice, N-1 le net de l'exercice précédent.
- **Bilan passif** : exercice et exercice précédent.

| Chiffre | Libellé CGNC | Page | Colonne N / N-1 | Contrôle qui peut le confirmer |
|---|---|---|---|---|
| Chiffre d'affaires | Chiffre d'affaires (après « Ventes de marchandises (en l'état) » et « Ventes de biens et services produits ») | CPC, 1re page | (3) / (4) | CA = ventes de marchandises + ventes de biens et services produits. À défaut : I = somme des lignes des produits d'exploitation, CA compris. |
| Résultat d'exploitation | III Résultat d'exploitation (I − II) | CPC, 1re page | (3) / (4) | III = I − II ; VII = III + VI |
| Résultat financier | VI Résultat financier (IV − V) | CPC, 1re page | (3) / (4) | VI = IV − V ; VII = III + VI |
| Résultat courant | VII Résultat courant (III + VI) | CPC, fin de la 1re page, souvent répété en tête de la 2e | (3) / (4) | VII = III + VI ; XI = VII + X |
| Résultat non courant | X Résultat non courant (VIII − IX) | CPC, 2e page si le CPC est coupé | (3) / (4) | X = VIII − IX ; XI = VII + X |
| Résultat avant impôts | XI Résultat avant impôts (VII ± X) | CPC, 2e page | (3) / (4) | XI = VII + X ; XIII = XI − XII |
| Impôts | XII Impôts sur les résultats | CPC, 2e page | (3) / (4) | XIII = XI − XII seulement, avec XIII déjà confirmé par le résultat net du bilan |
| Capitaux propres | Total des capitaux propres (A) | bilan passif | exercice / précédent | A = somme de ses lignes (capital, primes, écarts de réévaluation, réserves, report à nouveau, résultats en instance, résultat net) ; TOTAL I = A + B + C + D + E |
| Dettes de financement | Dettes de financement (C) | bilan passif | exercice / précédent | C = emprunts obligataires + autres dettes de financement ; TOTAL I = A + B + C + D + E |
| Stocks | Stocks (F) | bilan actif | net N / net N-1 | F = somme des 5 lignes de stocks ; TOTAL II = F + G + H + I ; pour N, brut − provisions = net |
| Clients | Clients et comptes rattachés | bilan actif, dans les créances de l'actif circulant (G) | net N / net N-1 | Pour N, brut − provisions = net. G = somme de ses 7 lignes. |
| Fournisseurs | Fournisseurs et comptes rattachés | bilan passif, dans les dettes du passif circulant (F) | exercice / précédent | F = somme de ses 8 lignes, seulement |
| Trésorerie actif | TOTAL III, sous « Trésorerie-actif » | bilan actif | net N / net N-1 | III = chèques + banques + caisses ; TOTAL GÉNÉRAL = I + II + III ; pour N, brut − provisions = net |
| Trésorerie passif | TOTAL III, sous « Trésorerie-passif » | bilan passif | exercice / précédent | III = crédits d'escompte + crédits de trésorerie + banques (soldes créditeurs) ; TOTAL GÉNÉRAL = I + II + III |

Les égalités du CPC qui servent de contrôles sont celles du modèle : III = I − II, VI = IV − V, VII = III + VI, X = VIII − IX, XI = VII + X, XIII = XI − XII. Au bilan, ce sont les sommes des sous-totaux : TOTAL I, II et III, et le TOTAL GÉNÉRAL, déjà contrôlé par actif = passif.

### Protection par un calcul

Chaque chiffre visé entre dans au moins un calcul, mais la protection n'est pas la même pour tous.
- **Forte.** Les résultats III, VI, VII, X et XI entrent chacun dans deux égalités qui s'enchaînent jusqu'au résultat net, déjà confirmé par le bilan. Une erreur de lecture sur l'un d'eux en casse deux.
- **Moyenne.**
  - **Impôts (XII) :** une seule égalité, XIII = XI − XII.
  - **Capitaux propres et dettes de financement :** TOTAL I les confirme ensemble avec B, D et E, et la somme de leurs lignes les confirme chacun.
  - **Trésorerie actif et passif :** deux égalités.
  - **Stocks :** deux égalités, plus brut − provisions = net pour l'exercice N.
- **Faible.**
  - **Fournisseurs (N et N-1) et clients N-1 : aucun calcul ne les vise directement.** Seule la somme du bloc qui les contient les protège : 8 lignes pour les dettes du passif circulant, 7 pour les créances de l'actif circulant. Il faut lire toutes ces lignes ; si une seule manque ou est mal lue, le chiffre n'a plus de contrôle.
  - **Clients N :** a en plus brut − provisions = net.
  - **Chiffre d'affaires :** protégé seulement si les deux lignes de ventes sont imprimées, ce qui est le cas dans les 8 rapports de la vérité terrain. Sinon, il faut lire toutes les lignes des produits d'exploitation (I).
- **Comptes N-1 au bilan actif :** ils n'ont pas de colonne brut ; seules les sommes de sous-totaux les protègent.

**Règle : un chiffre sans calcul réussi est « lu, non confirmé ».** Cela vaut pour tous les chiffres, y compris les clients et les fournisseurs quand la somme de leur bloc échoue ou ne peut pas être faite. Leur faible protection ne leur donne aucune exception.

## 2. Libellés réels sur les pages de référence du dev

J'ai relevé les libellés sur les pages de référence des 19 rapports du dev qui ont du texte, soit 17 sociétés. Ces rapports sont :
- Akdital, Cimar, Cosumar, Label'Vie, LafargeHolcim, Lesieur Cristal, Marsa Maroc, SBM, Sothema, Stokvis et Addoha (2025) ;
- Microdata et Risma (2024), Maroc Telecom (2020) ;
- CTM et Jet Contractors (2024 et 2025) ;
- ALM 2025, pour le bilan seulement, car son CPC est scanné.

Les libellés sont comparés sans accents, sans casse et sans apostrophe typographique. Une variante ne compte que si les mots changent ; la notation de la formule (« (I-II) », « I II », « (I II) ») est comptée à part.

| Chiffre | Rapports | Variantes de mots | Détail |
|---|---|---|---|
| Chiffre d'affaires | 18 | 2 | « Chiffre d'affaires » : 10 ; « Chiffres d'affaires » : 8 (CTM ×2, Jet ×2, Lesieur, Marsa, Risma, Stokvis) |
| III Résultat d'exploitation | 18 | 2 | « d'exploitations » chez Addoha ; 5 notations de la formule |
| VI Résultat financier | 18 | 2 | « Résultat financiers » chez Maroc Telecom ; 3 notations |
| VII Résultat courant | 18 | 1 | Formules fausses : « (III + V) » chez Addoha, « III + V I) » chez Jet. Ligne répétée « Résultat courant (reports) » chez LafargeHolcim et Microdata. |
| X Résultat non courant | 17 | 1 | 5 notations, dont « (VIIIX) » chez Marsa |
| XI Résultat avant impôts | 17 | 2 | « Résultat avant impôt » chez Microdata ; formules « (VII+X) », « (VII + ou X) », « (VII ± X) », « (VII+/-X) » |
| XII Impôts | 17 | 3 | « Impôts sur les résultats » : 15 ; « Impôts sur les sociétés » chez LafargeHolcim ; « Impôt sur les sociétés » chez Maroc Telecom |
| Capitaux propres | 19 | 2 | « Total des capitaux propres (A) » : 16 ; « Capitaux propres (A) » : 3 (Jet ×2, Maroc Telecom) |
| Dettes de financement | 19 | 1 | « Dettes de financement (C) » partout |
| Stocks | 19 | 1 | « Stocks (F) » ; chez Cimar, Risma et Stokvis, le texte porte une flèche « Stocks→[F] » |
| Clients | 19 | 1 | « Clients et comptes rattachés » partout (sans accent chez Addoha et Lesieur) |
| Fournisseurs | 19 | 1 | « Fournisseurs et comptes rattachés » partout |
| Trésorerie actif | 19 | 1 | Montant sur « TOTAL III » ; titre « Trésorerie-actif » ou « Trésorerie actif » |
| Trésorerie passif | 19 | 1 | Montant sur « TOTAL III » ; titre « Trésorerie-passif » ou « Trésorerie passif » |

**Couverture :** Stokvis manque pour X, XI et XII, car le texte de sa 2e page de CPC est inutilisable (cas 4 ci-dessous). ALM manque pour le CPC.

Les libellés sans formule (« Résultat d'exploitation » seul, par exemple) viennent de l'ESG imprimé à côté du CPC, pas du CPC lui-même. Les libellés du bilan sont stables. Ceux du CPC varient surtout par la formule entre parenthèses, que la lecture ne doit pas exiger.

### Cas difficiles

1. **Numéros romains faux.**
   - Chez Addoha, « X » est imprimé sur le résultat avant impôts, « XI » sur les impôts et « XII » sur le résultat net.
   - Chez Cimar et Stokvis, le résultat net porte « XII » au lieu de « XIII ».
   - **Règle : les numéros romains n'identifient jamais une ligne.** On la reconnaît par son libellé et par l'ordre des lignes du modèle.
2. **Autres tableaux sur la même page.** L'ESG (état des soldes de gestion) et son TFR (tableau de formation des résultats) sont imprimés à côté du CPC chez Sothema, SBM et Jet Contractors. Ils ont leur propre numérotation : « VI = Résultat d'exploitation », « VIII = Résultat courant ».
   - Le passif partage une page avec le CPC chez Label'Vie et LafargeHolcim.
   - Le CPC partage une page avec le tableau de financement chez Cosumar.
   - Sur une double page, il faut lire la bonne moitié.
3. **CPC coupé en deux pages ou en deux moitiés** (Cimar, Microdata, Stokvis). VII est répété en tête de la suite, et LafargeHolcim imprime une ligne « Résultat courant (reports) ».
4. **Texte à lettres espacées.** Sur la p. 13 de Stokvis, la couche texte sépare chaque caractère (« R E S U L T A T »). Les lignes X à XIII y ont été lues à l'œil ; une extraction devra recoller les caractères ou passer par l'image.
5. **Colonnes.**
   - Chez Label'Vie et LafargeHolcim, les résultats III, VI, VII, X, XI et XIII ne sont imprimés que dans les colonnes (3) et (4). Microdata, au contraire, imprime 0,00 dans les colonnes (1) et (2).
   - Maroc Telecom publie trois exercices, sans les colonnes (1) et (2) : 2020, 2019 et 2018 au CPC et au passif, cinq colonnes à l'actif. Les montants sont en milliers de dirhams.
6. **Formats des montants.**
   - Points de milliers chez Label'Vie et Stokvis.
   - Chez Addoha, trois formats sur la même page : points de milliers avec point décimal (« 473.375.466.86 »), espaces de milliers avec point décimal (« 15 593 839.45 »), espaces avec virgule en bas de page.
   - Signe moins détaché chez Addoha (« - 84 123 850.92 »).
   - Chez LafargeHolcim, un tiret de cellule vide précède un montant négatif (« - -165 486 925,13 »). C'est l'écart entre le tiret et le chiffre qui tranche : collé au chiffre, c'est un signe ; sinon, une cellule vide.
7. **Rubrique vide.**
   - Chez Microdata, la ligne « Dettes de financement (C) » n'a pas de montant, mais ses deux lignes valent 0,00.
   - Chez Cimar, la cellule des dettes de financement N-1 est vide. La vérité terrain la note « cellule vide », pas 0 ; elle compte pour zéro dans les égalités.
8. **Libellé sur une autre ligne que les montants.**
   - « Titres et valeurs de placement (H) » chez LafargeHolcim.
   - « Écarts de conversion-actif (éléments circulants) » chez Stokvis et Maroc Telecom.
9. **Faux amis.**
   - « Augmentation / Diminution des dettes de financement », dans les écarts de conversion, contiennent « dettes de financement ».
   - « Fournisseurs débiteurs, avances et acomptes » est à l'actif ; « Clients créditeurs, avances et acomptes » est au passif.
   - « Capitaux propres assimilés (B) ».
   - Le libellé « TOTAL III » est le même à l'actif et au passif. Le titre de trésorerie porte parfois le même montant (Cimar, Label'Vie, Microdata, Maroc Telecom), parfois aucun.
   - Chez Label'Vie, « TOTAL I (A+B+C+D+E+F) » inclut les comptes de liaison (F), vides.
10. **Arrondis publiés.**
    - Chez Maroc Telecom, publié en milliers, 6 valeurs ne tiennent leurs égalités qu'à 1 millier près (CA, VII, XI et XII N ; stocks et clients N-1).
    - Chez LafargeHolcim, le TOTAL GÉNÉRAL du passif N diffère de I + II + III de 0,01 DH, sur la page même.
    - **Règle : la tolérance vaut une unité du dernier chiffre imprimé par terme arrondi, rien de plus.** Une égalité à n termes publiés en milliers tolère au plus n milliers ; publiée au centime, n centimes. Aucune autre marge.
11. **Signes.** Cimar imprime une vente de marchandises N-1 négative (− 15 400,00). Le CA reste égal à la somme des deux ventes.

## 3. Vérité terrain (8 rapports, 8 sociétés)

Fichier : `eval/verite_terrain_chiffres.csv`. Il contient 14 chiffres × 2 exercices × 8 rapports, soit 224 valeurs.

| Rapport | Pages | Mise en page |
|---|---|---|
| Cimar 2025 | 46 (actif et passif), 47 (CPC en deux moitiés) | double page ; « XII » sur le résultat net |
| Label'Vie 2025 | 67 (actif), 68 (passif et CPC) | points de milliers ; résultats en colonnes (3) et (4) seulement ; TOTAL I avec comptes de liaison |
| LafargeHolcim Maroc 2025 | 61 (actif), 62 (passif et CPC) | tirets de cellule vide ; « Impôts sur les sociétés » ; ligne VII (reports) ; libellé H sur une autre ligne |
| Maroc Telecom 2020 | 200, 201, 202 | trois exercices ; milliers de dirhams ; nombres entiers ; arrondis à 1 millier |
| Microdata 2024 | 20, 21, 23 et 24 (CPC sur deux pages) | rubrique C vide ; 0,00 dans les colonnes (1) et (2) |
| Stokvis 2025 | 10, 11, 12 et 13 (CPC sur deux pages) | points de milliers ; p. 13 à lettres espacées, lue à l'œil |
| Sothema 2025 | 55 (actif et passif), 56 (CPC et ESG) | double page ; ESG avec sa propre numérotation |
| Addoha 2025 | 25, 26, 27 | trois formats de montants ; signes détachés ; numéros romains décalés |

**Colonnes du CSV :**
- société, année, page, état ;
- code du chiffre, libellé CGNC et libellé tel qu'imprimé ;
- colonne et exercice ;
- valeur et unité ;
- égalités vérifiées, avec leur écart, et statut ;
- note, et `verification_humaine`.

**Origine des valeurs :** elles ont été relevées dans la couche texte par un script de travail, sauf les 6 lignes de Stokvis p. 13 (X à XIII), lues sur l'image. **Elles ne sont donc pas indépendantes de l'extracteur** : une erreur de la couche texte que l'image ne montre pas serait commune aux deux. Elles ont ensuite été vérifiées sur l'image par l'auteur.

**Méthode :**
- Chaque valeur a ensuite été comparée à l'image de sa ligne, rendue à 150 DPI, montant encadré : 224 sur 224 concordent.
- Les égalités sont calculées sur les valeurs relevées : toutes les valeurs visées en vérifient au moins une.
  - 218 en vérifient au moins une au centime près.
  - 6 ne les vérifient qu'à 1 millier près, à cause de l'arrondi publié par Maroc Telecom.
- Le contrôle actif = passif et l'égalité du résultat net du bilan et du CPC tiennent aussi, pour N et N-1, dans les 8 rapports.

**Vérification humaine :** l'auteur a comparé lui-même les 224 valeurs aux images le 23 décembre 2026, sans écart ; la colonne `verification_humaine` vaut « ok ». La page locale `.cache/verif/chiffres_cles.html` est produite par `python scripts/verif_chiffres_cles.py`.

## 4. Extraction (étape F2)

Code : [`src/mizan/chiffres_cles.py`](../src/mizan/chiffres_cles.py), appelé à la fin de l'analyse d'un rapport ; option `--chiffres-cles` de `mizan analyse`. Les chiffres principaux et leurs contrôles n'en dépendent pas.

- **Ancrage.** Un état n'est lu que si son total est lu dans le texte et confirmé par le contrôle principal (actif = passif, résultat net bilan = CPC) ; la colonne N-1 seulement si le contrôle N-1 est OK. Les montants N et N-1 de la ligne d'ancrage (TOTAL GÉNÉRAL, résultat net du CPC) donnent la position des colonnes ; un montant appartient à la colonne dont il chevauche la position.
- **Zone.** À gauche, après les montants d'un tableau voisin ; à droite, après la colonne N-1 ; en bas, la ligne d'ancrage. Si plusieurs lignes portent le même total, on garde le tableau qui a le plus de lignes chiffrées.
- **Lignes.** Libellé approché (sans accents, espaces ni ponctuation, préfixe court toléré) et ordre du modèle ; les totaux I, II, IV, V, VIII, IX et TOTAL I, II, III sont pris par leur rang, jamais par leur numéro.
- **Confirmation.** Un chiffre n'est retenu que si un calcul le confirme, avec une tolérance d'une unité du dernier chiffre imprimé par terme. Force : forte (deux calculs dont un du modèle), moyenne (un calcul du modèle, ou deux de détail), faible (un seul calcul de détail).
- **Règle à confirmer :** caractères espacés recollés (Stokvis seul).

### Première mesure (24 décembre 2026, avant toute correction)

Critère commité avant le code (`eval/journal.md`). Détail par valeur : [`eval/f2_mesure1.csv`](../eval/f2_mesure1.csv).

| | Valeurs |
|---|---|
| Retenues exactes | 152 |
| Retenues fausses | 0 |
| Lues, non confirmées | 0 |
| Absentes | 72 |

Critère : a) rempli, b) non rempli (152 < 180), c) rempli (CSV principal, sortie et JSON du dev identiques, hors chiffres clés).

Causes des 72 absences :
1. Libellé à formule coupé par « + », « - » ou « ( » : ligne d'ancrage non reconnue (Addoha bilan, Microdata bilan, Sothema passif et CPC, Stokvis CPC) : 64.
2. Lettre de rubrique sans parenthèses, « Stocks F » (Cimar, Stokvis) : 4.
3. Parenthèse fermante d'un total hors du libellé, « TOTAL II (F+G+H+I » (Label'Vie) : 2.
4. Tiret de cellule vide à 1,27 largeur de chiffre du montant, zone ambiguë refusée (LafargeHolcim, CA) : 2.

Sécurité, hors vérité terrain : chez Jet Contractors 2024 et SBM 2025, faute d'ancre sur le CPC (cause 1), l'ancre est tombée sur l'ESG voisin et 12 valeurs (III, VI, VII) ont été retenues depuis l'ESG.

### Corrections après la première mesure (24 décembre 2026)

Choisies par l'auteur, appliquées une par une, gain mesuré après chacune (sur 224 valeurs) :

| Étape | Retenues exactes | Fausses | Absentes |
|---|---|---|---|
| Première mesure | 152 | 0 | 72 |
| Sécurité : ancre du CPC refusée sans les totaux des produits et des charges d'exploitation | 152 | 0 | 72 |
| a) « + », « - », « ( » et les numéros d'une formule ne coupent plus un libellé | 212 | 0 | 12 |
| b) lettre de rubrique avec ou sans parenthèses | 216 | 0 | 8 |
| c) parenthèse fermante d'un total hors du libellé | 222 | 0 | 2 |

- **Sécurité.** Une ancre de CPC est refusée si sa zone (première partie comprise) n'a pas les rubriques « produits d'exploitation » et « charges d'exploitation » du modèle, chacune suivie de sa ligne TOTAL ou portant ses montants ; « autres produits d'exploitation » de l'ESG ne compte pas. Jet Contractors 2024 et SBM 2025 ne retiennent plus rien de l'ESG. Contrôle automatique : une valeur du CPC n'est retenue que si sa ligne est dans la zone du résultat net (ou dans sa première partie raccordée par le résultat courant) ; 0 valeur hors zone.
- **Vérité terrain.** Microdata 2024, dettes de financement N et N-1 : cellules vides sur l'image, passées de 0.00 à « cellule vide » (voir le journal).

### Deuxième mesure

Détail : [`eval/f2_mesure2.csv`](../eval/f2_mesure2.csv). 222 retenues exactes, 0 fausse, 0 lue non confirmée, 2 absentes (LafargeHolcim, chiffre d'affaires N et N-1, limite 1 ci-dessous). Les 14 chiffres sont à 16/16 sauf le CA (14/16) ; les 8 rapports à 28/28 sauf LafargeHolcim (26/28).

Critère F2 appliqué tel qu'écrit : a) 0 fausse, rempli ; b) 222 ≥ 180, rempli ; c) dev complet avant et après, CSV principal, sortie et JSON identiques hors chiffres clés, rempli. **F2 est validée.** C'est un score de développement : la vérité terrain a été relevée dans la même couche texte que celle que lit l'extracteur, les corrections ont été choisies en la regardant, et la généralisation se mesurera sur le jeu scellé.

**Autres rapports avec texte du dev, sans vérité terrain.** Sur les 11 rapports ancrés, 294 valeurs ont leur état ancré (CPC : 10 rapports × 7 chiffres × 2 exercices = 140 ; bilan : 11 × 7 × 2 = 154). Chiffres confirmés par un calcul : **94/294 à la première mesure** (dont 12 venus de l'ESG chez Jet Contractors 2024 et SBM 2025, écartés depuis), **216/294 après les corrections** (calcul vérifié sur `eval/f2_mesure1.csv` et `eval/f2_mesure2.csv`). Les 9 autres rapports avec d'autres problèmes n'en ont aucun : lus par l'image (Colorado, Stroc, Dari Couspate en partie) ou totaux principaux non lus ou non confirmés (AFI, HPS, Involys, Maghreb Steel, Promopharm, Risma). Valeurs retenues par un calcul, sur 20 (CPC) ou 22 (bilan) : III, VI, VII, X, XI et XII 16 chacun ; CA 10 (4 lues non confirmées) ; CP 14 (2 lues non confirmées) ; DF 16 ; stocks 18 ; clients 18 ; fournisseurs 14 (toutes de force faible) ; TRA 18 ; TRP 12. Aucun ordre de grandeur douteux. Échantillon de 30 valeurs retenues (graine 20261224, 11 rapports) à vérifier à l'œil : [`eval/f2_echantillon.csv`](../eval/f2_echantillon.csv), page locale produite par `python scripts/verif_echantillon_chiffres.py eval/f2_mesure2.csv`.

### Limites connues (non corrigées)

1. **Tiret de cellule vide proche du montant** (LafargeHolcim, CA et TOTAL I, TOTAL II du CPC) : écart de 1,27 largeur de chiffre, zone ambiguë, ligne refusée.
2. **Deux libellés sur une même ligne** (Marsa : « Ventes de biens et services produits Chiffres d'affaires ») : le CA n'est pas reconnu.
3. Relevées sur les autres rapports, non corrigées :
   - CPC coupé dont le résultat courant n'est pas répété en tête de la suite (Akdital) : la première partie manque, l'ancre est refusée par la sécurité ;
   - total I du CPC non reconnu (Disway) : ancre refusée par la sécurité ;
   - « TOTAL I+II+III » seul (Disway, passif) et « TOTAL ACTIF (I+II+III) », « TOTAL PASSIF (I+II+III) » (Jet Contractors) : ligne d'ancrage du bilan non reconnue ;
   - TOTAL III vide dans les deux colonnes (Marsa, CTM 2025) : la trésorerie passif n'est pas reconnue ;
   - titre vertical inversé collé au libellé, plus long que le préfixe toléré (Marsa, fournisseurs) ;
   - couche texte décalée par rapport à l'image (Jet Contractors 2025 p. 51) : les chiffres sont confirmés par les calculs, mais l'extrait ne peut pas être localisé sur l'image.
