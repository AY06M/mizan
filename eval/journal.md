# Journal d'évaluation

## 2026-12-16 — Mizan v0.2

- Jeu de développement : actif = passif 10/10 ; résultat net bilan = CPC 10/10.
- Jeu de test scellé : actif = passif 11/15 ; résultat net bilan = CPC 10/15.
- Rapports du jeu de test :
  - Akdital_RFA_2025.pdf
  - AutoHall_RFA_2024.pdf
  - Dari_Couspate_RFA_2025.pdf
  - HPS_RFA_2024.pdf
  - Managem_RFA_2025.pdf
  - Maroc_Telecom_doc_enregistrement_universel_2020.pdf
  - Med_Paper_RFA_2024.pdf
  - SBM_RFA_2025_0.pdf
  - SGTM_RFA_2025.pdf
  - SMI_RFA_2025.pdf
  - SNEP_RFA_2025.pdf
  - Sonasid_RFA_2025.pdf
  - Stokvis_RFA_2025.pdf
  - TGCC_RFA_2024.pdf
  - Total_RFA_2024_0.pdf

## 2026-12-17 — Préparation de la v0.3 : redécoupage dev / test

- Les 6 rapports examinés en détail lors de l'analyse des échecs de la v0.2
  passent de `data/test/` à `data/raw/` (jeu de développement) : Akdital 2025,
  Dari Couspate 2025, HPS 2024, Maroc Telecom 2020 (document d'enregistrement
  universel), SBM 2025, Stokvis 2025.
- Raison : leur contenu a été lu pour concevoir les corrections de la v0.3.
  Les garder dans le test surestimerait la performance mesurée. Un rapport
  regardé n'est plus un rapport de test.
- Le jeu de développement compte désormais 16 rapports.
- Le nouveau jeu de test scellé compte 15 rapports : les 9 rapports restants
  du test v0.2 (AutoHall, Managem, Med Paper, SGTM, SMI, SNEP, Sonasid, TGCC,
  Total) et 6 rapports ajoutés le 17/12, jamais analysés : CMT 2025, Fenie
  Brossette 2025, Maghreb Steel 2025, Microdata 2024, Risma 2024, UNIMER 2024.
- Le score v0.3 sur ce test ne sera pas directement comparable au score v0.2
  (11/15 et 10/15), qui portait sur un autre ensemble.
- `data/sources.csv` reçoit une colonne `jeu` (dev ou test) et une ligne par
  rapport. Pour le test, la société et l'année viennent du nom de fichier ; les
  PDF n'ont pas été ouverts.
- `data/test/*.pdf` est ajouté au `.gitignore`.
- Règle : pas d'analyse de `data/test/` avant la fin de la v0.3.

## 2026-12-17 — v0.3-A : contrôles N-1, unités, ancrage, scans

- Nouveaux contrôles : actif N-1 = passif N-1 ; résultat net N-1 bilan = CPC.
  Maroc Telecom 2020 échoue au second (bilan 3 259 293 KDH, CPC 6 300 721 KDH),
  comme attendu : le CPC fournit une colonne N-2.
- Unités : lues sur la page même du chiffre (« en milliers de MAD », KDH, KMAD,
  « en millions de dirhams », MDH, MMAD, « en dirhams », « montants en DHS »,
  « en MAD ») et converties en dirhams. Sans unité annoncée : dirhams si les
  montants ont des décimales, sinon « à confirmer ». Tolérance des contrôles :
  une unité affichée (1 DH, ou 1 000 DH en milliers). Maroc Telecom 2020 :
  total du bilan 39 841 922 000 DH.
- Ancrage : le résultat net du bilan n'est retenu que sur la page du total de
  l'actif ou la suivante ; sans total de l'actif, il est non vérifiable (SBM).
- Scans : seuil de 200 caractères par page en moyenne (Dari Couspate : 0 ;
  plus faible des autres rapports de dev : Stokvis, 1 073).
- Société et année : `data/sources.csv`, sinon le nom du fichier.
- Non-régression : les 10 rapports d'origine gardent exactement les mêmes
  chiffres et les mêmes statuts de contrôle ; seuls 4 noms de société changent
  (ils viennent désormais de sources.csv).
- Jeu de développement (16) : actif = passif 12/16 ; résultat net 11/16 ;
  actif N-1 = passif N-1 12/16 ; résultat net N-1 10/16.
  Résultats : `eval/resultats_v0.3A.csv`.

## 2026-12-17 — v0.3-B : repérage CGNC, libellés, montants entiers

- Repérage (locate.py) par les libellés du modèle normal CGNC, même sans le
  mot « BILAN » ou « PRODUITS ET CHARGES » :
  - bilan actif : au moins deux masses parmi immobilisations en non-valeurs,
    actif circulant, trésorerie-actif ;
  - bilan passif : capitaux propres et dettes de financement ou du passif
    circulant ;
  - CPC : produits et charges d'exploitation, ou, pour la deuxième page du
    CPC, résultat non courant et impôts sur les résultats (Stokvis p. 13,
    Akdital p. 62) ;
  - les tableaux exclus (financement, synthèse des masses…) le restent.
- Libellés des totaux : « TOTAL - ACTIF », « TOTAL ACTIF », « TOTAL PASSIF »
  acceptés s'ils ne sont suivis d'aucun qualificatif. Un total d'actif sans la
  structure brut − amortissements = net du CGNC n'est retenu ni comme actif
  ni comme passif (SBM p. 59, tableau de synthèse en KDH).
- Montants (positions.py) : les zones de montants que le texte brut ne lit
  pas sans ambiguïté (entiers, nombre sans séparateur, décimales collées)
  sont relues avec pdfplumber d'après la position des mots.
  - Écart de moins d'un chiffre de large : même montant ; plus de deux
    chiffres : montant suivant ; entre les deux : non vérifiable.
  - « 3259293 » : un montant, mais seulement dans la zone de montants de la
    ligne.
  - « 507,992 877 » : « 507,99 » puis « 2 877 », seulement si les autres
    montants de la ligne ont deux décimales.
  - Quand l'en-tête donne une date de clôture par colonne (Maroc Telecom :
    31/12/2020, 2019, 2018), N et N-1 suivent l'alignement des colonnes. Ce
    n'est pas le contrôle des colonnes du CPC, qui reste non vérifiable avec 2
    ou 3 valeurs.
- Relecture : chaque paire de chiffres (actif/passif ; résultat bilan/CPC)
  est prise dans la tentative où son contrôle passe (Stokvis : passif lu par
  pdfplumber, résultat par pypdfium2).
- Maroc Telecom 2020 : résultat net N-1 désormais OK (3 259 293 KDH des deux
  côtés). L'échec signalé en v0.3-A venait d'une erreur d'extraction : la
  ligne du CPC a trois colonnes (2020, 2019, 2018), et l'extraction prenait
  les deux dernières.
- Non-régression : les 10 rapports d'origine gardent exactement les mêmes
  chiffres.
- Jeu de développement (16) : actif = passif 14/16 ; résultat net 14/16 ;
  actif N-1 = passif N-1 14/16 ; résultat net N-1 14/16. Restent Dari
  Couspate (scan) et HPS (voir ci-dessous). Résultats :
  `eval/resultats_v0.3B.csv`.

### Améliorations futures

- Scans partiels : la détection des scans repose sur une moyenne par
  document. Un rapport dont seules les pages des états seraient scannées
  n'est pas détecté. C'est le cas de HPS 2024 : 1 872 caractères par page en
  moyenne, mais les pages 82 à 116, qui suivent les rapports des commissaires
  aux comptes, n'ont qu'un en-tête de 67 caractères. À traiter avec la
  lecture par l'image, par exemple par un seuil page par page sur les pages
  des états.
- Le libellé « XIII- Résultat net XI – XII » (sans parenthèses, Maroc
  Telecom) n'est pas reconnu ; la ligne XVI suffit ici.

## 2026-12-17 — Traçabilité des règles appliquées

- Chaque chiffre extrait porte désormais, dans le JSON et le CSV
  (`*_lecture`, `*_regles`) :
  - la méthode de lecture : `pypdfium2` ou `pdfplumber` (texte mis en page
    lors de la relecture, ou position des mots) ;
  - la ou les règles de positions.py appliquées : « séparation par
    position », « sans séparateurs », « décimales collées », « en-tête
    daté », ainsi que « séparation ambiguë » quand le chiffre est laissé non
    vérifiable.
- Aucune règle d'extraction n'a changé : 0 écart sur `data/raw/`.

### Règles à confirmer (vues chez une seule société)

- **« en-tête daté »** : lecture de N et N-1 d'après l'alignement sur les
  dates de clôture de l'en-tête. Vue seulement chez Maroc Telecom 2020.
- **« décimales collées »** : « 507,992 877 » lu « 507,99 » puis « 2 877 ».
  Vue seulement chez SBM 2025, et seulement dans le texte de pypdfium2.
  Correction de l'entrée v0.3-B : la traçabilité montre que pdfplumber
  sépare déjà « 507,99 » et « 2 » en deux mots. La règle n'est donc
  appliquée à aucun chiffre du jeu de développement ; seul un test unitaire
  la couvre.
- Ces deux règles ne reposent sur aucun cas particulier par société, mais
  elles n'ont pas encore été observées chez une deuxième société. Le champ
  `*_regles` permet de repérer les chiffres qui en dépendent. À confirmer ou
  à retirer selon le jeu de test et les prochains rapports.

## 2026-12-17 — Retrait de la règle « décimales collées »

- La règle « décimales collées » (« 507,992 877 » lu « 507,99 » puis
  « 2 877 ») est retirée de positions.py, avec son test unitaire.
- Raison : aucune donnée réelle ne la justifie. La traçabilité montre
  qu'elle ne s'applique à aucun chiffre du jeu de développement. Chez SBM,
  seul pypdfium2 colle les deux montants ; pdfplumber les sépare déjà.
- Comportement désormais : un mot de la zone des montants qui n'a pas la
  forme d'un montant rend la ligne ambiguë, et le chiffre est non
  vérifiable. On ne devine pas.
- La règle sera réintroduite seulement si un rapport réel en a besoin.
- Non-régression : 0 écart sur les 16 rapports face à
  `eval/resultats_v0.3B.csv`.
- Statistique de lecture du jeu de développement : 11 rapports sur 16 lus
  entièrement par pypdfium2 sans règle particulière ; Dari Couspate et HPS
  en font partie mais n'ont aucun chiffre extrait. Les 5 autres (Akdital,
  Lesieur Cristal, Maroc Telecom, SBM, Stokvis) passent par une relecture
  pdfplumber ou une règle de position.
- Règles de positions.py encore actives : « séparation par position »
  (Akdital), « sans séparateurs » (Maroc Telecom), « en-tête daté » (Maroc
  Telecom, à confirmer).

## 2026-12-17 — Évaluation v0.3 sur le jeu de test scellé

- Exécution unique : `mizan analyse data/test --csv eval/test_v0.3.csv
  --json eval/test_v0.3.json` (15 rapports). Aucun fichier de code modifié,
  rien corrigé. Les 15 rapports figuraient déjà dans `data/sources.csv`
  (jeu = test) depuis le commit v0.3-A.

### Scores (15 rapports)

| Contrôle | Score |
|---|---|
| actif = passif | 14/15 |
| résultat net bilan = CPC | 13/15 |
| actif N-1 = passif N-1 | 14/15 |
| résultat net N-1 : bilan = CPC | 13/15 |

Aucun ÉCHEC sur les quatre contrôles principaux. Les manques sont des
« non vérifiable » : Maghreb Steel (les quatre) et Microdata (les deux
contrôles du résultat net).

### a) Les 9 rapports déjà testés en v0.2

- **Aucune régression.** Tous les contrôles OK en v0.2 le restent. Tous les
  chiffres (pages, N, N-1) sont identiques à `eval/test_v0.2.csv`.
- Les deux nouveaux contrôles N-1 sont OK sur les 9 : AutoHall, Managem, Med
  Paper, SGTM, SMI, SNEP, Sonasid, TGCC, Total.
- Colonnes du CPC : inchangées (non vérifiable pour SGTM, Sonasid et Total,
  qui n'ont que 2 ou 3 valeurs, comme prévu).

### b) Les 6 nouveaux rapports (première mesure)

| Rapport | actif = passif | résultat net | actif N-1 | résultat net N-1 | colonnes CPC |
|---|---|---|---|---|---|
| CMT 2025 | OK | OK | OK | OK | OK |
| Fenie Brossette 2025 | OK | OK | OK | OK | non vérifiable |
| Maghreb Steel 2025 | non vérifiable | non vérifiable | non vérifiable | non vérifiable | non vérifiable |
| Microdata 2024 | OK | non vérifiable | OK | non vérifiable | ÉCHEC |
| Risma 2024 | OK | OK | OK | OK | OK |
| UNIMER 2024 | OK | OK | OK | OK | non vérifiable |

### Constats à analyser (rien n'a été corrigé)

- **Maghreb Steel 2025** : aucune page de bilan ni de CPC repérée (141 pages,
  statut « analysé », donc pas détecté comme scan). Cause non examinée :
  scan partiel (comme HPS) ou libellés non reconnus.
- **Microdata 2024**
  - Les montants séparent les milliers par une espace fine (U+2009), que
    `amounts.py` ne reconnaît pas. Les lignes ont été relues par position
    (pdfplumber), qui a lu juste : actif et passif OK, N et N-1.
  - Aucune règle B3 n'est notée : les écarts étaient de simples espaces. Ce
    sauvetage n'apparaît donc que dans `*_lecture`.
  - Le résultat net du bilan est introuvable sur les pages 20-21 (cause non
    examinée).
  - « Colonnes du CPC » en ÉCHEC : la ligne est « 0,00 0,00 67 814 205,42
    57 202 808,65 ». Les colonnes (1) et (2) sont à 0,00 et seule la colonne
    (3) est remplie. Le contrôle (1) + (2) = (3) échoue sur une présentation
    du rapport, pas sur une erreur de lecture probable.
- **Faux positifs** : tous les chiffres OK sont en dirhams avec centimes ;
  aucune unité « à confirmer », « mixte » ni conversion.
  - Ordres de grandeur plausibles pour des sociétés cotées : total du bilan
    de 353 M (Med Paper) à 18,0 Md (Managem), résultats de −192 M (SNEP) à
    1,18 Md (SGTM).
  - Seul doute : Total 2024, résultat net N-1 (2023) de 58,7 M contre 844,6
    M en 2024. Le chiffre est lu identique au bilan (p. 4) et au CPC (p. 5,
    ligne « 844 618 182,50 844 618 182,50 58 746 379,71 »), donc
    probablement réel, mais à vérifier dans le rapport. États sociaux aux
    pages 3 à 5, inhabituellement tôt dans un rapport de 142 pages
    (cohérents par ailleurs).
- **Règles de positions.py** : « séparation par position », « sans
  séparateurs » et « en-tête daté » ne se sont déclenchées sur **aucun**
  chiffre du test (0 déclenchement, donc rien à valider). La règle « en-tête
  daté » reste vue chez une seule société (Maroc Telecom).
- **Lecture** : 44 chiffres par pypdfium2, 11 par pdfplumber : relecture mise
  en page pour Fenie Brossette (4) et UNIMER (4), relecture par position
  pour Microdata (3). Tous les contrôles portant sur ces 11 chiffres sont OK,
  sauf ceux du résultat net de Microdata (non vérifiable, résultat du bilan
  introuvable).
- Comparaison avec la v0.2 : les scores ne sont pas directement comparables
  (jeu de test différent, voir l'entrée du 17/12 sur le redécoupage).

## 2026-12-17 — Clôture de l'évaluation v0.3

### Mesure de progression : v0.2 sur les 6 nouveaux rapports de test

- Le code v0.2 (commit 780e9c2), extrait dans un `git worktree` temporaire,
  a été lancé une fois sur une copie des 6 nouveaux rapports seulement.

| Rapport | actif = passif (v0.2 → v0.3) | résultat net (v0.2 → v0.3) | colonnes CPC | N-1 (v0.3) |
|---|---|---|---|---|
| CMT 2025 | OK → OK | OK → OK | OK → OK | OK, OK |
| Fenie Brossette 2025 | OK → OK | OK → OK | non vérif. → non vérif. | OK, OK |
| Maghreb Steel 2025 | non vérif. → non vérif. | non vérif. → non vérif. | non vérif. → non vérif. | non vérif., non vérif. |
| Microdata 2024 | OK → OK | **ÉCHEC → non vérif.** | ÉCHEC → ÉCHEC | OK, non vérif. |
| Risma 2024 | OK → OK | OK → OK | OK → OK | OK, OK |
| UNIMER 2024 | OK → OK | OK → OK | non vérif. → non vérif. | OK, OK |

- Scores sur ces 6 rapports : v0.2 actif = passif 5/6, résultat net 4/6 ;
  v0.3 5/6 et 4/6. **Aucun gain de généralisation sur les deux contrôles
  principaux pour ce lot.**
- Apports de la v0.3 sur ce lot :
  - les contrôles N-1, OK sur 5 rapports pour l'actif et 4 pour le
    résultat ;
  - l'ancrage du résultat net : en v0.2, Microdata prenait au bilan un
    chiffre de la p. 16 (1 166 619,37), hors des états, d'où un ÉCHEC. En
    v0.3, le chiffre est écarté et le contrôle devient non vérifiable.
- Microdata : les totaux sont identiques, mais lus p. 20-21 en v0.3 (états
  repérés par les libellés CGNC) au lieu de p. 44-45 en v0.2 ; les états
  figurent deux fois dans le rapport.

### Application du protocole

- Microdata 2024 et Maghreb Steel 2025, examinés en détail, passent de
  `data/test/` à `data/raw/` (jeu de développement : 18 rapports).
- Deux rapports neufs les remplacent dans le jeu de test, ajoutés à
  `data/sources.csv` sans ouverture ni analyse : Cimar 2025, Disway 2024.
  Le jeu de test compte toujours 15 rapports.
- Total 2024 reste en test. Son résultat net 2023 (58 746 379,71 MAD) est
  confirmé par l'avis d'assemblée générale de juin 2024, source externe,
  sans ouverture du PDF.
- README : section Évaluation mise à jour avec le tableau des versions.

## 2026-12-17 — v0.4-A : corrections connues et diagnostics (jeu de développement)

### Corrections

- **Séparateurs de milliers** : U+2009 (espace fine, Microdata 2024) et
  U+2007 (espace tabulaire) sont acceptés, avec un test unitaire pour
  chacun. Microdata se lit désormais dans le texte brut (pypdfium2), avec
  les mêmes chiffres qu'au test v0.3 (avant : relecture par position).
- **Colonne lecture** : trois valeurs, « pypdfium2 », « pdfplumber mise en
  page » (relecture de la page) et « pdfplumber positions » (relecture d'une
  ligne d'après la position des mots).
- **Colonnes du CPC de Microdata** : règle non implémentée.
  - Elle était prévue pour un CPC dont les colonnes (1) et (2) seraient à
    zéro sur tout le tableau. L'image des pages 23-24 montre que ce n'est
    pas le cas.
  - La colonne (1) est remplie sur les lignes de détail et les totaux
    (« Ventes de marchandises » 877 635 517,41 ; « Total I » 903 614 170,23
    = 903 614 170,23 + 0,00). La colonne (2) est à 0,00 partout.
  - Seules les lignes de résultat (III, VI, VII, X, XI, XIII, XIV, XV, XVI)
    ont 0,00 en (1) et en (2), dans des cellules grisées, comme les cases
    hachurées du modèle.
  - La condition « toutes les lignes » n'étant pas remplie, aucune donnée
    réelle ne justifie la règle ; l'ÉCHEC reste. Décision à prendre (voir
    la proposition ci-dessous).

### Diagnostics (sans correction)

- **Microdata 2024, résultat net du bilan introuvable** :
  - le passif (p. 21) écrit « Résultats net de l'exercice (2) 67 814 205,42
    57 202 808,65 », avec un « s » à « Résultats » ;
  - le motif n'accepte que « résultat net de l'exercice ».
  - Proposition : accepter « résultats? nets? de l'exercice ». « Résultats
    nets en instance d'affectation » reste exclu (pas de « de
    l'exercice »). Une seule société pour l'instant : à marquer « à
    confirmer » dans la traçabilité.
- **Maghreb Steel 2025, aucune page repérée** : **scan partiel**.
  - Moyenne de 807 caractères par page (au-dessus du seuil de 200), mais 89
    pages sur 141 sous 200 caractères.
  - La p. 53 (« A. COMPTES ANNUELS SOCIAUX ») ouvre une suite de pages 54 à
    75 à 31 caractères chacune : seulement l'en-tête « MAGHREB STEEL
    FINANCIER 2025 ».
  - Les images montrent le rapport des commissaires aux comptes, puis le
    bilan, le CPC, l'ESG, le tableau de financement et les états A1 à A3,
    tous scannés avec le tampon « pour identification ».
  - Ce ne sont ni des libellés non reconnus ni des comptes consolidés
    seulement.
  - Même cas que HPS 2024 (pages 82 à 116) : deux sociétés.
- **Proposition commune (scan partiel)** : quand aucune page d'état n'est
  repérée, chercher une suite d'au moins 5 pages consécutives sous 200
  caractères. Si elle existe, donner au rapport le statut « états scannés :
  lecture par l'image nécessaire », avec les pages concernées. Seuil à
  calibrer sur HPS et Maghreb Steel.
- **Proposition pour les colonnes du CPC** : ne faire le contrôle (1) + (2)
  = (3) que sur les lignes où (1) ou (2) est non nul. Si toutes les lignes de
  résultat ont (1) = (2) = 0 alors que (3) est rempli, le contrôle devient
  « non vérifiable (colonnes non détaillées sur les lignes de résultat) ».
  On pourrait aussi vérifier la ligne « Total I » à la place. Vue chez une
  seule société.

### Non-régression

- 16 rapports de dev de la v0.3 : 0 écart sur les chiffres, les statuts, les
  unités et les contrôles face à `eval/resultats_v0.3B.csv`. Seuls 15
  libellés de lecture changent : « pdfplumber » devient « pdfplumber
  positions » (9 chiffres : Akdital, Maroc Telecom, SBM) ou « pdfplumber
  mise en page » (6 chiffres : Lesieur Cristal, Stokvis).
- Jeu de développement (18) : actif = passif 15/18 ; résultat net 14/18 ;
  actif N-1 15/18 ; résultat net N-1 14/18. Résultats :
  `eval/resultats_v0.4A.csv`.

## v0.4-B : colonnes non détaillées, libellé au pluriel, scans partiels (jeu de développement)

### Principe : règles qui produisent un chiffre, règles qui s'abstiennent

- Une règle qui **produit un chiffre** doit avoir été vue sur des données
  réelles et rester protégée par un contrôle : si elle se trompe, un
  contrôle comptable doit pouvoir le montrer.
- Une règle qui **produit une abstention** (« non vérifiable ») ne peut pas
  créer de faux « OK ». Elle peut être acceptée plus facilement, mais elle
  peut masquer une vraie anomalie : un ÉCHEC transformé en abstention n'est
  plus signalé.
- Les trois règles de la v0.4-B se classent ainsi :
  - libellé au pluriel : produit un chiffre, protégé par le contrôle
    résultat net bilan = CPC ;
  - colonnes non détaillées et scan partiel : abstentions.

### Règles ajoutées

1. **Colonnes du CPC** (`extract.py`, `checks.py`) : (1) + (2) = (3) n'est
   vérifié sur la ligne du résultat net que si (1) ou (2) est non nul.
   - Si (1) = (2) = 0 sur toutes les lignes de résultat du CPC (III, VI,
     VII, X, XI, XIII, XIV, XV, XVI, lues avec quatre montants), le contrôle
     devient « non vérifiable (colonnes non détaillées sur les lignes de
     résultat) ».
   - Si le résultat net est à (1) = (2) = 0 alors qu'une autre ligne de
     résultat est détaillée, l'ÉCHEC reste.
   - **À confirmer, vue chez une seule société** (Microdata 2024).
2. **Résultat net du bilan** : « résultats? nets? de l'exercice » accepté.
   La variante au pluriel est tracée « libellé « résultats nets » (à
   confirmer) ». Un test vérifie que le renvoi « (2) » n'est pas lu comme
   un montant (−2).
3. **Scans partiels** (`pipeline.py`) : si aucun bilan n'est repéré et
   qu'il existe au moins 5 pages consécutives sous 200 caractères, le statut
   devient « états scannés : lecture par l'image nécessaire (pages …) ».
   - Vu chez HPS et Maghreb Steel.
   - Condition « aucun bilan » plutôt que « aucun état » : sans bilan, aucun
     des quatre contrôles principaux n'est vérifiable. Choix validé après le
     constat sur HPS ci-dessous.
   - Si le résultat net est à (1) = (2) = 0 alors que d'autres lignes de
     résultat sont détaillées, l'ÉCHEC des colonnes du CPC reste (choix
     validé).

### Problème connu : faux repérage du CPC chez HPS

- HPS 2024, p. 62 : repérée comme CPC social. C'est en fait un commentaire de
  gestion (« Analyse des charges » de l'activité Testing) : un tableau
  « CHARGES D'EXPLOITATION … RÉSULTAT D'EXPLOITATION » en 2024 / 2023 /
  variation. Elle passe le critère « produits et charges d'exploitation » de
  `is_cgnc_cpc`.
- Avec la condition « aucun état repéré », ce faux repérage empêchait HPS de
  recevoir le statut de scan partiel.
- Sans conséquence aujourd'hui : on ne lit que le résultat net au CPC, et
  cette page n'en contient pas.
- **À corriger avant d'extraire le chiffre d'affaires ou le résultat
  d'exploitation.** Deux pistes :
  - exiger une ligne numérotée en chiffres romains (III, XIII…) ;
  - exiger la proximité avec un bilan repéré.

### Non-régression

- 18 rapports face à `eval/resultats_v0.4A.csv` : 0 écart hors Microdata,
  Maghreb Steel et HPS. Dari Couspate garde « document scanné ».
- Microdata : résultat net du bilan lu (67 814 205,42 / 57 202 808,65,
  p. 21). Résultat net et résultat net N-1 passent de « non vérifiable » à
  OK ; colonnes du CPC de ÉCHEC à « non vérifiable ».
- Maghreb Steel : statut « états scannés : lecture par l'image nécessaire
  (pages 53-75, 81-96, 98-110, 117-139) ».
- HPS : statut « états scannés : lecture par l'image nécessaire (pages
  82-116) ». Seul le statut change.
- Jeu de développement (18) : actif = passif 15/18 ; résultat net 15/18 ;
  actif N-1 15/18 ; résultat net N-1 15/18. Plus aucun ÉCHEC. Résultats :
  `eval/resultats_v0.4B.csv`.

## Évaluation v0.4 sur le jeu de test (2026-12-20)

### Protocole

- 4 nouveaux rapports ajoutés à `data/sources.csv` (jeu = test), sans les
  ouvrir, d'après le nom du fichier : AFG 2023, ALM 2025, Colorado 2024,
  Taqa Morocco 2025.
- Analyse lancée une seule fois : `mizan analyse data/test --csv
  eval/test_v0.4.csv --json eval/test_v0.4.json` (19 rapports). Aucun code
  modifié, rien corrigé.
- v0.3 (commit 3fc477d) relancée dans un worktree temporaire, sur une copie
  des 6 rapports neufs seulement. Worktree supprimé ensuite.
- Les rapports neufs n'ont pas été examinés au-delà du CSV et du JSON
  produits par l'analyse, pour ne pas les faire passer en développement.

### a) 13 rapports déjà testés en v0.3 : v0.3 → v0.4

- **Aucune régression.** 0 écart sur les chiffres, les pages, les unités,
  les statuts et les contrôles.
- Seuls 8 libellés de lecture changent : « pdfplumber » devient « pdfplumber
  mise en page » (Fenie Brossette et UNIMER, 4 chiffres chacun).
- Scores : actif = passif 13/13 ; résultat net 13/13 ; actif N-1 13/13 ;
  résultat net N-1 13/13. Colonnes du CPC : 8 OK, 5 non vérifiables.

### b) 6 rapports neufs : Cimar, Disway, AFG, ALM, Colorado, Taqa Morocco

| Rapport | actif = passif | résultat net | actif N-1 | résultat net N-1 | colonnes CPC |
|---|---|---|---|---|---|
| AFG 2023 | OK | OK | OK | OK | non vérif. |
| ALM 2025 | OK | non vérif. | OK | non vérif. | non vérif. |
| Cimar 2025 | OK | OK | OK | OK | **ÉCHEC** |
| Colorado 2024 | non vérif. | non vérif. | non vérif. | non vérif. | non vérif. |
| Disway 2024 | **ÉCHEC** | OK | **ÉCHEC** | OK | non vérif. |
| Taqa Morocco 2025 | OK | OK | OK | OK | non vérif. |

- Scores : actif = passif 4/6 ; résultat net 4/6 ; actif N-1 4/6 ;
  résultat net N-1 4/6.
- **v0.3 sur les mêmes 6 rapports : résultat identique** (0 écart, y compris
  les libellés de lecture, tous « pypdfium2 »). La v0.4 n'apporte aucun gain
  de généralisation sur ce lot ; ses règles ne s'y déclenchent pas.

### Constats (non corrigés, à analyser ensemble)

- **Disway, ÉCHEC actif = passif (N et N-1)** : le total de l'actif est lu
  p. 28 (« TOTAL GENERAL I+II+III », 1 170 994 480,62). Le total du passif
  retenu vient de la p. 18 (« TOTAL PASSIF 1 280 910 577,39 »), avant le
  bilan : vraisemblablement un tableau hors des comptes sociaux. Aucun total
  du passif n'a été retenu p. 28 ou 29. Le contrôle joue son rôle : l'erreur
  d'extraction est signalée, pas de faux « OK ».
- **Cimar, ÉCHEC des colonnes du CPC** : ligne « RÉSULTAT NET (XI-XII)
  1 245 682 101,94 - 3 007 221,79 1 242 674 880,15 899 492 066,58 ». La
  colonne (2) est négative (« - 3 007 221,79 », signe séparé par une
  espace) mais lue positive. Avec le signe, 1 245 682 101,94 − 3 007 221,79
  = 1 242 674 880,15 : l'égalité tient. Faux ÉCHEC dû à la lecture du signe.
- **ALM, résultat net du CPC introuvable** : pages CPC repérées 3, 27 et 32,
  mais aucune ligne de résultat net reconnue. Libellé non vu dans le JSON.
- **Colorado, aucun chiffre** : pages « bilan » repérées 7 et 61, aucune
  page CPC, aucun total lu. Statut « analysé » : la règle des scans
  partiels ne s'applique pas puisqu'un bilan est repéré. Cause inconnue
  sans examiner le PDF.

### Faux positifs

- Les 19 rapports sont en dirhams, avec des centimes sur chaque ligne lue :
  cohérent avec des états sociaux en DH.
- 13 rapports conservés : chiffres identiques à la v0.3, déjà vérifiés
  (TotalEnergies Marketing Maroc : résultat net 2023 confirmé par une source
  externe).
- Rapports neufs, ordres de grandeur plausibles (résultat net / total du
  bilan entre 5 et 16 %) : AFG 7,9 Md DH / 521 M ; ALM 1,25 Md / 62 M ;
  Taqa Morocco 11,3 Md / 951 M ; Disway résultat net 67 M.
- **Doute, Cimar** : total du bilan en hausse de 64 % (4,80 → 7,89 Md DH),
  résultat net + 38 % (899 M → 1 243 M). Les quatre contrôles passent et la
  ligne du CPC est cohérente : la lecture semble juste, mais la hausse est
  forte. À confirmer par une source externe (opération de fusion ou
  d'apport ?).
- Aucun faux « OK » constaté.

### Déclenchements des règles (19 rapports)

| Règle | Déclenchements |
|---|---|
| en-tête daté | 0 |
| sans séparateurs | 0 |
| séparation par position | 0 |
| libellé pluriel | 0 |
| colonnes non détaillées | 0 |
| scans partiels | 0 |

- Modes de lecture des 71 chiffres lus : pypdfium2 63, pdfplumber mise en
  page 8 (Fenie Brossette, UNIMER), pdfplumber positions 0.
- Méthode par rapport : 17 « pypdfium2 », 2 « pypdfium2 puis pdfplumber ».

## Protocole après évaluation v0.4

- Passent du test au développement (examinés en détail) : Disway 2024,
  Cimar 2025, ALM 2025, Colorado 2024. PDF déplacés vers `data/raw/`.
- Restent en test : AFG 2023 et Taqa Morocco 2025.
- 4 nouveaux rapports de test, ajoutés sans être ouverts : DHO 2025,
  Mutandis 2025, Promopharm 2025, Stroc 2025.
- Jeux : 22 rapports de développement, 19 de test.

## v0.4-C : signe séparé du montant ; diagnostic du repérage (jeu de développement)

### Signe séparé du montant

- Constat (Cimar 2025, p. 47) : « 1 245 682 101,94 - 3 007 221,79 … ». Le
  tiret séparé par une espace n'était pas lu comme signe : colonne (2) lue
  positive, faux ÉCHEC des colonnes du CPC.
- Règle : un tiret suivi d'une espace puis d'un montant n'est jamais lu en
  silence. La zone n'est plus « propre » (`amounts.has_detached_dash`) et la
  position du tiret décide (`positions.dash_kinds`) :
  - écart inférieur à la largeur d'un chiffre : signe moins (« signe
    détaché ») ;
  - écart supérieur à deux largeurs : tiret de cellule vide (« tiret de
    cellule vide ») ;
  - entre les deux : chiffre non vérifiable.
- Première version écartée : relire toute la ligne par position. Elle
  faisait perdre deux chiffres justes, pour des raisons sans rapport avec
  le tiret : la lecture par position ne connaît pas les points de milliers
  (Marsa : « 1.393.703.488,45 ») et pdfplumber coupe parfois un groupe de
  chiffres (ALM : « 6 21 640 480,12 »).
- Version retenue : si le tiret est la seule anomalie de la zone, les
  montants restent ceux du texte et les positions ne servent qu'à trancher
  le tiret. Sinon, relecture complète par position, où la même règle
  s'applique au tiret.
- Tirets détachés devant un montant dans les lignes lues des 22 rapports
  de dev : 8 lignes.

| Rapport | Page | Ligne | Décision | Effet |
|---|---|---|---|---|
| Cimar 2025 | 47 | RÉSULTAT NET (XI-XII), colonne (2) | signe (écart 1,6 pt, chiffre 3,7 pt) | (2) = −3 007 221,79 ; colonnes du CPC ÉCHEC → OK |
| CTM 2025 | 53 | XIII et XVI RÉSULTAT NET « - - 70 171 925,75 » | cellule vide | mêmes chiffres ; trace « pdfplumber positions ; tiret de cellule vide » |
| Marsa Maroc 2025 | 137 | XVI RÉSULTAT NET, colonne (2) « - » | cellule vide (96 pt) | ligne non retenue (XIII retenue) : aucun changement |
| ALM 2025 | 25 | TOTAL GENERAL de l'actif, amortissements « - 621 640 480,12 » | cellule vide (écart 12,7 pt, ~4 chiffres) | mêmes chiffres ; trace changée |
| ALM 2025 | 25 | même ligne, relecture mise en page « - 6 21 640 » | ambigu (groupe coupé) | deuxième tentative seulement ; la première est gardée |
| CTM 2025 | 43 | TOTAL ACTIF / TOTAL PASSIF « 938,309 1,047,882 - 109,573 -10,5% » (×2) | ambigu | tableau du rapport de gestion (format anglo-saxon), jamais retenu |

- Pour ALM, le tiret de la colonne des amortissements est loin du montant
  et brut − amortissements = net tient avec un amortissement positif : la
  lecture « cellule vide » est cohérente avec le modèle CGNC.

### Non-régression

- 18 anciens rapports face à `eval/resultats_v0.4B.csv` : 0 écart sur les
  chiffres, les statuts et les contrôles. Seule la trace du résultat net
  du CPC de CTM 2025 change (« pdfplumber positions », « tiret de cellule
  vide »).
- 4 nouveaux rapports de dev face à leur passage en test v0.4 : mêmes
  chiffres ; Cimar colonnes du CPC ÉCHEC → OK ; traces de Cimar et d'ALM
  changées.
- Jeu de développement (22) : actif = passif 17/22 ; résultat net 17/22 ;
  actif N-1 17/22 ; résultat net N-1 17/22. Résultats :
  `eval/resultats_v0.4C.csv`.

### Diagnostic du repérage (sans correction)

Vraies pages, vérifiées sur les images :

| Rapport | Bilan actif | Bilan passif | CPC | Repéré (sociaux) | Pourquoi le repérage se trompe |
|---|---|---|---|---|---|
| Disway 2024 | 28 | 29 | 30-31 | bilan 18, 28, 29, 34, 50, 56 | p. 18 = bilan consolidé résumé (« Bilan de l'ensemble ») : « BILAN CONSOLIDE » n'est qu'en bas de page, hors des 10 premières lignes où l'on cherche « CONSOLID ». Le total du passif social (p. 29) s'écrit « TOTAL I+II+III », sans « GÉNÉRAL » ni « PASSIF » : non reconnu, d'où le passif consolidé de la p. 18. |
| ALM 2025 | 25 | 26 | 27-28 | CPC 3, 27, 32 | p. 28 (CPC suite, avec le résultat net) est une image (2 caractères). p. 3 = sommaire (« COMPTE DE PRODUITS ET DE CHARGES CONSOLIDE » hors titre) ; p. 32 = rapport de gestion (produits et charges d'exploitation). |
| Colorado 2024 | 24 | 25 | 26-27 | bilan 7, 61 | États sociaux scannés (pages 24 à 56 à 32 caractères). p. 7 (« Faits marquants ») et p. 61 (« Analyse du bilan ») contiennent « bilan » et « actif »/« passif » : repérées comme bilans, elles empêchent la règle des scans partiels (« aucun bilan repéré »). |
| HPS 2024 | 95 (gauche) | 95 (droite) | 96 (gauche) | CPC 62 | États sociaux scannés, en double page. p. 62 = commentaire de gestion (« Analyse des charges ») : passe le critère « produits et charges d'exploitation ». |
| Maghreb Steel 2025 | 58 | 59 | 60 | rien | États scannés (tampon « pour identification »). |
| Dari Couspate 2025 | 12 | 13 | 14-15 | rien | Document entièrement scanné. |

### Référence des pages : `eval/pages_reference.csv`

- 22 rapports de dev, colonnes société, année, état (bilan actif, bilan
  passif, CPC), page, source.
- Source « contrôles » : pages retenues par l'extraction et validées par
  les contrôles (16 rapports, et le bilan d'ALM).
- Source « contrôles et texte » : CPC sur deux pages (Microdata 23-24,
  Stokvis 12-13), la première page ajoutée parce qu'elle porte les produits
  d'exploitation et que la page du résultat net ne les porte pas.
- Source « image » : Disway, CPC d'ALM, Colorado, HPS, Maghreb Steel, Dari
  Couspate.

Mesure du repérage actuel (comptes sociaux), en pages distinctes :

| État | Pages de référence | Justes | Manquées | Repérées à tort |
|---|---|---|---|---|
| Bilan | 34 | 27 | 7 | 79 |
| CPC | 28 | 21 | 7 | 76 |

- Les 14 pages manquées sont toutes des pages scannées (Colorado, Dari
  Couspate, HPS, Maghreb Steel, et la p. 28 d'ALM). Sur les pages qui ont du
  texte, aucune page d'état n'est manquée.
- Le défaut est la précision : 79 pages de bilan repérées à tort pour 27
  justes, 76 pages de CPC pour 21. Causes (classement approximatif, par le
  premier critère qui s'applique) :
  - bilan : page consolidée dont « CONSOLID » est hors des 10 premières
    lignes 29 ; masses CGNC seules (tableaux annexes, rapport de gestion) 21 ;
    mots « BILAN » et « ACTIF »/« PASSIF » n'importe où sur la page 29 ;
  - CPC : page consolidée hors titre 31 ; « PRODUITS ET » et « CHARGES »
    n'importe où (sommaires, commentaires) 35 ; libellés d'exploitation CGNC
    seuls 10.
- Aujourd'hui, ces faux repérages sont presque sans effet sur les chiffres :
  le total de l'actif exige la structure brut − amortissements = net et le
  reste est ancré sur sa page. Disway est l'exception : un passif consolidé
  pris faute de reconnaître le libellé du passif social.

### Cimar 2025 : cause de la hausse de 64 % du bilan

- Rapport de gestion (p. 40) : au 30 juin 2025, Ciments du Maroc a finalisé
  l'acquisition de 62,62 % d'Asment de Témara et de 99,99 % de Grabemaro.
- Bilan (p. 46) : titres de participation nets 797 M → 3 210 M DH
  (+ 2 413 M) ; dettes de financement 0 → 2 369 M DH (« autres dettes de
  financement ») ; capitaux propres 3 198 M → 3 574 M.
- Tableau de financement (p. 48) : acquisitions et augmentations
  d'immobilisations 2 707 M DH (192 M en 2024).
- La hausse du total (+ 3 086 M) s'explique par l'acquisition, financée par
  emprunt. Le doute de l'évaluation v0.4 est levé par le rapport lui-même.

## Étiquettes des pages complétées

- Règles de repérage gelées comme référence (`locate.py`, état v0.4-C).
- `eval/pages_reference.csv` vérifié : sur les pages qui ont du texte,
  chaque page retenue porte le début et la fin de son état (première
  masse et total pour le bilan ; produits d'exploitation et résultat net
  pour le CPC). Les CPC sur deux pages étaient déjà notés (Disway,
  Microdata, Stokvis). Les pages scannées avaient été vérifiées sur les
  images (Colorado, Dari Couspate, HPS, Maghreb Steel, ALM p. 28).
- Ajout : Microdata 2024 p. 44 (actif), 45 (passif), 46-47 (CPC), seconde
  copie des états sociaux en annexe, chiffres identiques aux p. 20-24
  (source « texte (doublon des états sociaux) »). Référence : 76 lignes.
- `eval/pages_faux_reperages.csv` : 151 repérages à tort (134 pages
  distinctes), avec leur nature, fixée à la main d'après le texte et, pour
  les cas douteux, les images (Jet Contractors, Stokvis) :

| Nature | Repérages | Pages distinctes |
|---|---|---|
| commentaire (rapport de gestion, rapport ESG, rapports des CAC) | 72 | 63 |
| consolidé (états, notes, rapports des CAC sur les comptes consolidés) | 51 | 43 |
| autre état (ESG, A1, B13, C1 à C4, tableau des créances) | 17 | 17 |
| autre (états d'une filiale, pages de garde, glossaire, indicateurs ESG) | 8 | 8 |
| sommaire | 3 | 3 |

- Cas limites : les états d'une filiale (Microdata : DGSM, pp. 26-30) ont
  exactement la forme d'états sociaux ; seul le nom de la société les
  distingue. Ils sont classés « autre ».
- Mesure du repérage avec la référence complétée : bilan 36 pages, 29
  justes, 7 manquées (scannées), 77 à tort ; CPC 30 pages, 23 justes, 7
  manquées (scannées), 74 à tort.

## Classifieur de pages : jeu de données et évaluation croisée (dev)

- Règles de repérage gelées comme référence ; pipeline inchangé.
- `src/mizan/pages_features.py` : 18 variables par page (libellés CGNC par
  état, structure, indices de commentaire et de consolidé), position
  relative, et les mêmes variables pour les pages précédente et suivante
  (55 colonnes). Aucune variable propre à une société.
- `scripts/build_pages_dataset.py` → `eval/pages_dataset.csv` : 1 768 pages
  avec texte (19 actif, 19 passif, 23 CPC ; 11 pages portent deux états),
  420 pages scannées exclues. Un classifieur binaire par état, puisqu'une
  page peut porter deux états.
- `scripts/eval_pages.py` → `eval/classifieur_pages.md` : validation
  croisée en laissant une société de côté (19 groupes). Hyperparamètres
  fixés avant le premier lancement.
- `eval/pages_natures_complementaires.csv` : nature de 13 pages que les
  règles ne repéraient pas mais que les modèles classent à tort.

| Modèle | Bilan P | Bilan R | CPC P | CPC R | Tous les états 1ers |
|---|---|---|---|---|---|
| règles actuelles | 0,27 | 1,00 | 0,24 | 1,00 | — |
| logistique, variables | 0,76 | 1,00 | 0,77 | 1,00 | 13/17 |
| logistique, TF-IDF | 0,81 | 1,00 | 0,79 | 1,00 | 15/17 |
| gradient boosting, variables | 0,76 | 0,90 | 0,77 | 0,87 | 14/17 |

- Erreurs restantes : états consolidés au modèle normal CGNC (Jet
  Contractors, Label'Vie), états d'une filiale (Microdata), autres états
  CGNC proches (B2, B12, C3, ESG).
- Vérification : le TF-IDF, log(1 + x) et la standardisation sont dans des
  Pipeline scikit-learn, ajustés à chaque pli sur les seules sociétés
  d'entraînement. Le modèle ajusté sur tout le dev ne sert qu'à afficher
  les coefficients.
- **Choix : régression logistique sur TF-IDF (c).** Le modèle sur variables
  (b) reste calculé pour comparaison ; le gradient boosting est écarté.
- L'écart entre b et c (15/17 contre 13/17 rapports, soit 2 rapports)
  n'est pas significatif sur 17 rapports.
- L'estimation est un peu optimiste : les variables ont été conçues en
  voyant le dev, et le modèle a été choisi sur cette même validation
  croisée. Seul le jeu de test dira la performance réelle.

## Étape D : classifieur branché dans le pipeline (dev)

- Option `mizan analyse --reperage classifieur` ; les règles restent le mode
  par défaut. Sans scikit-learn (extra `[ml]`) ou sans modèle, message
  d'erreur clair. Le classifieur ne repère que les comptes sociaux.
- Modèle final : `models/pages_tfidf.joblib` (2,2 Mo), entraîné sur les
  1 768 pages du dev, régénéré par `scripts/train_page_model.py`.
  Entraîné avec scikit-learn 1.9.1 ; empreinte SHA-256 :
  `eb2cf05ac543b027d786e9a83a8c832bcd1ffe3206116520b3c2fe1f2056db28`.
- Mode classifieur :
  - candidates : pages lisibles (au moins 200 caractères) ;
  - exclusion conservée des règles : une page dont le titre indique des
    comptes consolidés n'est jamais candidate ;
  - pour chaque état (actif, passif, CPC), les 3 pages les mieux classées ;
  - le CPC est lu avec ses voisines candidates, car le modèle normal tient
    souvent sur deux pages ;
  - les contrôles choisissent la combinaison. Ordre de préférence : jeu
    cohérent, puis nombre de contrôles principaux OK, puis moins d'échecs,
    puis la plus petite somme des rangs.
- Sécurité, dans les deux modes :
  - un jeu est cohérent si actif = passif et si le résultat net du bilan
    égale celui du CPC, sans aucun échec ;
  - si plusieurs jeux cohérents donnent des chiffres différents, on préfère
    celui dont le plus de pages retenues portent en en-tête (10 premières
    lignes) le nom de l'émetteur (sources.csv) ;
  - si l'égalité reste, le statut est « non vérifiable : plusieurs jeux
    d'états cohérents », avec les pages de chaque jeu ;
  - en mode règles, les jeux comparés sont formés des pages repérées qui
    portent un total de l'actif, un total du passif ou le résultat net du
    CPC.
- Traçabilité : pour chaque état retenu, la page, son rang et sa
  probabilité ; pages essayées ; nombre de combinaisons ; jeux cohérents.
  Ces informations figurent dans le CSV et le JSON.
- Mesure hors pli (`scripts/eval_reperage.py` → `eval/reperage_hors_pli.csv`) :
  chaque rapport est analysé avec un classifieur entraîné sans sa société.

| Contrôle (22 rapports) | Règles | Classifieur |
|---|---|---|
| actif = passif | 17 | 17 |
| résultat net bilan = CPC | 17 | 17 |
| actif N-1 = passif N-1 | 17 | 17 |
| résultat net N-1 | 17 | 17 |
| combinaisons essayées | 52 | 393 |
| ambiguïtés | 0 | 0 |

- Mêmes chiffres dans les deux modes pour les 22 rapports.
- Jet Contractors 2025 :
  - l'actif consolidé au modèle CGNC (p. 60, sans le mot « consolidé » dans
    son titre) est classé premier (0,96) ;
  - les contrôles retiennent la p. 50 (rang 2).
- Jet Contractors 2024 et Label'Vie : les états sociaux sont classés
  premiers ; les pages consolidées ne sont pas parmi les 3 premières.
- Microdata :
  - les 3 premières pages de l'actif sont 20, 44 (copie) et 26 (DGSM) ;
  - la copie donne les mêmes chiffres, donc pas d'ambiguïté ;
  - DGSM (p. 26, 27, 29, 30) ne forme pas un jeu cohérent : ses lignes de
    total n'ont pas de montants dans le texte, donc l'ambiguïté ne peut pas
    se produire avec les lecteurs actuels ;
  - les en-têtes des p. 20, 21 et 23 portent « MICRODATA SA », celles de
    DGSM non ; le départage aurait choisi les comptes sociaux.
- Disway :
  - les règles prennent le passif consolidé p. 18, ce qui donne un échec ;
  - le classifieur retient la bonne page 29, mais son libellé
    « TOTAL I+II+III » n'est pas lu, ce qui donne « non vérifiable ».
  - Le score ne change pas, mais il n'y a plus de faux échec.
- Colorado : en mode classifieur, aucun bilan n'est lu, donc le statut
  devient « états scannés » (pages 24-44, 46-56). En mode règles, les
  fausses pages 7 et 61 bloquaient ce statut.
- Non-régression du mode règles : 0 écart face à `eval/resultats_v0.4C.csv`
  (22 rapports, toutes colonnes) ; aucune ambiguïté détectée.
- La règle d'ambiguïté produit une abstention : elle n'a pas encore été vue
  sur des données réelles. Le départage par l'en-tête produit un chiffre :
  il n'a été vérifié que sur les en-têtes de Microdata, sans cas réel de
  départage.

## Étape D2 : consolidés au format CGNC, candidates, Disway, durée (dev)

- **Consolidés au format CGNC (Jet Contractors 2025).**
  - Aucun jeu entièrement consolidé n'était parmi les combinaisons essayées
    à l'étape D. Le passif consolidé (p. 61) et le CPC consolidé (p. 62)
    étaient écartés par leur titre ; seul l'actif p. 60 (double page avec le
    rapport des commissaires aux comptes) restait candidat.
  - Les 4 jeux cohérents donnaient tous les comptes sociaux (actif et passif
    p. 50, CPC p. 51).
  - Même essayé à part, le jeu p. 60, 61, 62 n'est pas cohérent : le total
    de l'actif p. 60 n'est pas lu.
- **Termes propres aux comptes consolidés.** Ce sont « intérêts
  minoritaires », « hors groupe », « écart(s) d'acquisition », « mis en
  équivalence » et « part du groupe ». Comptage sur les pages étiquetées :
  - pages consolidées (faux repérages et natures complémentaires) : 32 sur
    50 en portent au moins un. Part du groupe 23, mis en équivalence 21,
    intérêts minoritaires 18, écarts d'acquisition 18, hors groupe 3 ;
  - pages sociales de référence : aucune sur 50 lisibles (14 scannées, non
    testables) ;
  - pages consolidées sans aucun terme : surtout des notes, des rapports des
    commissaires aux comptes et des analyses en commentaire. Parmi elles,
    Label'Vie p. 53 (actif consolidé au modèle normal).
- **Règle (`locate.classify_page`).** Une page qui porte un de ces termes est
  classée avec les comptes consolidés, dans les deux modes. Justification
  CGNC : ces postes n'existent que dans les comptes consolidés.
  - Effet en mode règles : 35 faux repérages retirés (30 pages consolidées,
    5 commentaires) ; aucune page de référence retirée.
  - Précision des règles (mesure de l'étape C) : bilan 0,27 → 0,33, CPC
    0,24 → 0,29. `eval/classifieur_pages.md` est gardé tel quel, comme
    référence de l'étape C.
- **Ambiguïté.** Le départage par l'en-tête est retiré : s'il y a plusieurs
  jeux cohérents aux chiffres distincts, le rapport est « non vérifiable ».
  Le nombre de pages dont l'en-tête porte le nom de l'émetteur est
  seulement affiché.
- **Candidates du classifieur.** Pages de probabilité supérieure à 0,5, au
  plus 3 par état ; à défaut, la meilleure seule.
  - Hors pli, une vraie page est candidate pour les 54 états dont une vraie
    page est lisible. Les 12 autres états n'ont que des pages scannées
    (Colorado, Dari Couspate, HPS, Maghreb Steel).
  - Combinaisons essayées : 393 → 41. Seul Microdata en garde plusieurs
    (18) : la copie des états en annexe et les pages de DGSM dépassent 0,5.
- **Disway.** « TOTAL I+II+III » seul est accepté comme total du passif, à
  deux conditions : la page est un passif CGNC (capitaux propres et dettes)
  et elle ne porte aucun autre total du passif. La règle est marquée « à
  confirmer » (vue chez une seule société).
- **`scripts/eval_pages.py`** importe les réglages du modèle depuis
  `mizan.page_classifier`. Les chiffres des modèles b, c et d sont
  identiques.
- **Durée.** pdfplumber n'est ouvert qu'une fois par rapport (cache des mots
  et du texte en mise en page, par page). Sur le dev (22 rapports) :
  - règles : 49 s → 43 s ;
  - classifieur (commande, modèle sauvegardé) : environ 20 min → 35 s ;
  - mesure hors pli complète (19 entraînements, deux modes) : 4,5 min →
    109 s.
  - Jet Contractors 2025 avec les 3 candidates sans seuil (18
    combinaisons) : 6,0 s, contre 10,8 s pour 16 combinaisons avant le
    cache. Le gain vient donc du cache et surtout du seuil.
  - L'écart ne persiste pas : pas de profilage. La cause exacte des 20 min
    (contre 4,5 min pour le même travail dans le script) n'est pas
    identifiée ; l'ouverture répétée de pdfplumber à chaque page lue est
    la piste probable.

| Contrôle (22 rapports) | Règles D | Règles D2 | Classifieur D | Classifieur D2 |
|---|---|---|---|---|
| actif = passif | 17 | 18 | 17 | 18 |
| résultat net bilan = CPC | 17 | 17 | 17 | 17 |
| actif N-1 = passif N-1 | 17 | 18 | 17 | 18 |
| résultat net N-1 | 17 | 17 | 17 | 17 |
| combinaisons essayées | 52 | 46 | 393 | 41 |
| ambiguïtés | 0 | 0 | 0 | 0 |

- **Non-régression du mode règles** face à `eval/resultats_v0.4C.csv` : un
  seul rapport change, Disway (points 1 et 4). Le passif est lu p. 29
  (1 170 994 480,62) au lieu de la p. 18 consolidée. actif = passif et la
  colonne N-1 passent d'échec à OK.
- **Mode classifieur** comparé à l'étape D : mêmes chiffres, sauf Disway
  (non vérifiable → OK). Face au mode règles, deux différences :
  - Colorado : statut « états scannés » ;
  - Microdata : CPC lu dans la copie p. 47, mêmes chiffres.
- **Risque restant.** L'actif consolidé de Label'Vie (p. 53) ne porte aucun
  terme de consolidation, et son titre ne dit pas « consolidé ». Il reste
  donc candidat. La protection repose alors sur le jeu complet : le passif
  consolidé est exclu par ses termes, donc aucun jeu entièrement consolidé
  ne peut être formé ni passer les contrôles. Un rapport dont l'actif et le
  passif consolidés seraient tous deux sans terme ni titre ne serait pas
  protégé.

## Critère de décision du test v0.5

Écrit avant tout lancement sur le jeu de test (25 rapports : 15 conservés,
10 neufs). Modèle : `models/pages_tfidf.joblib`, SHA-256
`eb2cf05ac543b027d786e9a83a8c832bcd1ffe3206116520b3c2fe1f2056db28`.

1. Sécurité : aucun faux "OK" dans aucun mode (unité, ordre de grandeur,
   périmètre social de l'émetteur). Un seul faux "OK" invalide le mode
   concerné.
2. Comparaison sur les 10 rapports neufs (DHO, Mutandis, Promopharm, Stroc
   et les 6 nouveaux) : le classifieur devient le mode par défaut seulement
   s'il a strictement plus de rapports OK que les règles sur actif = passif
   ou sur résultat net, sans en avoir moins sur l'autre. Sinon, les règles
   restent par défaut et le classifieur reste une option.
3. Sur les 15 rapports conservés : aucune régression tolérée en mode
   règles ; en mode classifieur, toute différence est expliquée. Ces
   rapports avantagent les règles, puisqu'ils ont été conservés parce que
   les règles les réussissaient.

## Évaluation v0.5 sur le jeu de test : règles contre classifieur

- 6 PDF neufs ajoutés à `data/sources.csv` (jeu = test) d'après leur nom,
  sans les ouvrir : Addoha 2025, Auto Nejma 2025, Lydec 2024, OCP 2022,
  Oulmès 2025, S2M 2025. Modèle vérifié avant le lancement : SHA-256
  `eb2cf05a…56db28`, inchangé.
- Un seul lancement par mode, aucun code modifié : règles 34 s, classifieur
  28 s (25 rapports).

### Résultats

| Groupe | Contrôle | v0.4 | Règles v0.5 | Classifieur v0.5 |
|---|---|---|---|---|
| 15 conservés | actif = passif | 15 | 14 | 15 |
| 15 conservés | résultat net | 15 | 14 | 15 |
| 15 conservés | actif N-1 = passif N-1 | 15 | 14 | 15 |
| 15 conservés | résultat net N-1 | 15 | 14 | 15 |
| 10 neufs | actif = passif | — | 4 | 5 |
| 10 neufs | résultat net | — | 4 | 4 |
| 10 neufs | actif N-1 = passif N-1 | — | 4 | 5 |
| 10 neufs | résultat net N-1 | — | 4 | 4 |

- **Régression du mode règles : Risma 2024.**
  - En v0.4, Risma était OK sur les 4 contrôles. En v0.5, le statut est
    « non vérifiable : plusieurs jeux d'états cohérents ».
  - Jeu 1 : actif et passif p. 50, CPC p. 51, total 3 553 360 407,47,
    résultat 111 006 261,33. Ce sont les chiffres de v0.4.
  - Jeu 2 : p. 77-78, total général 22 273 132,13, résultat 3 140 574,46.
    D'après l'ordre de grandeur, ce sont les états d'une autre entité,
    présentés sous le bandeau du rapport de Risma. Les deux jeux portent ce
    bandeau en en-tête (2 pages chacun).
  - C'est un effet de l'étape D : la recherche de jeux cohérents en mode
    règles. Le mode règles de v0.4 prenait le premier total de l'actif.
  - L'abstention est juste au sens de la sécurité, mais c'est une
    régression sur les rapports conservés.
- **Classifieur, différences avec les règles sur les conservés :**
  - Risma OK, avec les chiffres de v0.4. Les candidates de l'actif sont
    p. 50, 71 et 74, à probabilité égale (0,9858) : le TF-IDF ignore les
    chiffres, et des états au même modèle ont le même texte. La p. 77 n'est
    pas parmi les 3 premières. **Doute :** le classifieur échappe à
    l'ambiguïté par la coupure à 3 candidates entre pages à égalité, et non
    par une preuve.
  - AFG : le CPC est lu p. 71 (copie des états, en-tête « AFRIQUIA GAZ »)
    au lieu de la p. 34, avec les mêmes chiffres.
- **Rapports neufs :**
  - S2M : le classifieur repère le passif p. 18, que les règles ne
    repèrent pas (page sans titre dans le texte). D'où actif = passif OK
    (297 032 298,41) ; le résultat net reste introuvable dans les deux
    modes.
  - Addoha : le statut devient « états scannés (pages 76-125) » en mode
    classifieur ; non vérifiable sans statut en mode règles.
  - Lydec : actif p. 28 et passif p. 29 repérés dans les deux modes, mais
    totaux non lus.
  - OCP 2022 : rien de lu dans les deux modes ; probabilités du
    classifieur au plus 0,24.
  - Promopharm et Stroc : états scannés dans les deux modes.
- **Faux positifs.** Vérification de chaque « OK » d'après le titre et les
  premières lignes des seules pages retenues : unité en dirhams partout,
  ordres de grandeur plausibles, comptes sociaux de l'émetteur (titre
  « comptes sociaux », nom de l'émetteur ou titre d'état CGNC). Aucun faux
  « OK » constaté. Doutes signalés :
  - S2M p. 18 : passif sans titre dans le texte. Elle suit la p. 17, sous
    « 5.1 Comptes sociaux ».
  - Oulmès : le contrôle des colonnes du CPC est en échec dans les deux
    modes. La ligne du résultat net a été lue par position. Les 4
    contrôles principaux sont OK.
  - Risma (classifieur) : voir ci-dessus.
- **Compteurs :**
  - règles de lecture : en mode règles, « séparation par position » 1
    (Oulmès), « signe détaché » et « séparation ambiguë » 1 (Addoha) ; en
    mode classifieur, « séparation par position » 1 (Oulmès). Aucune règle
    « à confirmer » déclenchée (TOTAL I+II+III, libellé pluriel, colonnes
    non détaillées) ;
  - exclusions par les termes de consolidation : 38 pages que les règles
    auraient repérées sans ces termes. Aucune page exclue par les termes
    n'aurait dépassé 0,5 pour le classifieur (mesure faite après coup, sur
    le texte et avec le modèle, sans relancer d'analyse) ;
  - combinaisons essayées : règles 146, classifieur 49 ;
  - ambiguïtés : règles 1 (Risma), classifieur 0.

### Application du critère

1. Sécurité : aucun faux « OK » constaté, dans aucun mode. Aucun mode
   n'est invalidé.
2. 10 rapports neufs : le classifieur a 5 rapports OK contre 4 sur
   actif = passif, et 4 contre 4 sur le résultat net. Il a donc
   strictement plus sur l'un sans avoir moins sur l'autre. **Le critère
   donne : le classifieur devient le mode par défaut.** L'écart tient à un
   seul rapport (S2M) et à un seul contrôle.
3. 15 rapports conservés : le mode règles a une régression (Risma), que le
   critère ne tolère pas. Le mode classifieur n'a que des différences
   expliquées (Risma OK, AFG même chiffres sur une copie).
- Le changement du mode par défaut dans le code n'est pas fait : aucun code
  modifié pendant cette évaluation. Risma est examiné en détail : selon le
  protocole, il passe en développement et doit être remplacé.

## Application de la décision v0.5 : classifieur par défaut (dev)

- **Protocole.** Risma 2024 passe en dev (PDF vers `data/raw/`,
  `sources.csv`). Étiquettes :
  - `pages_reference.csv` : actif et passif p. 50, CPC p. 51 ;
  - `pages_faux_reperages.csv` : p. 77-78, nature « autre entité ».
  - `pages_dataset.csv` et le modèle ne sont pas régénérés : le modèle par
    défaut reste celui qui a passé le test. Risma n'est pas dans ses
    données, donc sa mesure en dev est hors pli par construction.
  - Un rapport neuf remplacera Risma au test.
- **S2M (reste en test, sans examen).** Le total du bilan social publié n'a
  pas été trouvé.
  - L'avis de convocation à l'AG publié sur le site de l'AMMC donne
    seulement des capitaux propres de 134 023 110,29 DH et un bénéfice de
    34 141 644,20 DH.
  - **Indice :** les capitaux propres de l'avis d'AG (134 023 110,29 DH)
    sont identiques aux « fonds propres (A) » de la p. 18 (134 023 110,29),
    retenue comme passif par le classifieur. Ils confirment le périmètre
    social de la page, mais ne vérifient pas le total du bilan extrait
    (297 032 298,41).
  - Un site de données boursières indique un total de l'actif de
    310,1 M MAD, sans préciser s'il s'agit des comptes sociaux ou
    consolidés : non retenu comme source.
- **Sécurité du mode classifieur.** La recherche d'un second jeu cohérent
  porte sur toutes les pages de probabilité supérieure à 0,5, sans la
  limite de 3. Cette limite reste pour le choix du jeu principal.
  - Comme en mode règles, seules les pages qui portent un total de
    l'actif, un total du passif ou le résultat net du CPC forment les jeux.
  - Risma : « non vérifiable : plusieurs jeux d'états cohérents » dans les
    deux modes (p. 50-51 et p. 77-78).
- **Mode par défaut.** `--reperage classifieur` devient le défaut ;
  `--reperage regles` reste disponible. scikit-learn passe dans les
  dépendances principales.
  - Au chargement, l'empreinte SHA-256 du modèle est vérifiée
    (`eb2cf05a…56db28`) et un autre fichier est refusé, car joblib exécute
    du code au chargement.
  - Une version de scikit-learn différente de 1.9.1 donne un
    avertissement.
  - Modèle non réentraîné.
- **Le critère ne prévoyait pas l'abstention justifiée.** Le critère
  v0.5 comptait comme régression le passage de Risma d'OK à « non
  vérifiable » en mode règles. C'était pourtant une abstention due à une
  sécurité documentée (étape D), devant un second jeu cohérent qui existe
  bien. Définition pour la prochaine fois :
  - une **régression** est un « OK » devenu ÉCHEC, ou un chiffre faux ;
  - une **abstention due à une sécurité documentée** est comptée à part,
    avec sa justification.
- **Non-régression sur le dev (23 rapports, dont Risma).**
  - Mode règles face à `eval/resultats_v0.4C.csv` : seul Disway diffère
    (étape D2, déjà expliqué). Risma est nouveau.
  - Mode classifieur hors pli face à l'étape D2 : aucun écart sur les 22
    anciens rapports. Risma est nouveau.
  - Ambiguïtés : Risma seul, dans les deux modes. Pas de nouveau cas.

| Contrôle (23 rapports) | Règles | Classifieur |
|---|---|---|
| actif = passif | 18 | 18 |
| résultat net bilan = CPC | 17 | 17 |
| actif N-1 = passif N-1 | 18 | 18 |
| résultat net N-1 | 17 | 17 |
| combinaisons essayées (dont sécurité) | 142 (122) | 124 (65) |
| ambiguïtés | 1 (Risma) | 1 (Risma) |

- Combinaisons de sécurité du classifieur : Risma 52, Microdata 12
  (copie en annexe et DGSM), Disway 1, 0 ailleurs. Sans Risma, le
  classifieur essaie 54 combinaisons (41 principales, 13 de sécurité), et
  les règles 46.
- Les combinaisons ne sont plus un avantage du classifieur : le chiffre du
  test (49 contre 146) date d'avant la correction de sécurité. En dev, il
  est maintenant à 124 contre 142 (54 contre 46 sans Risma).

## Critère de choix du moteur de lecture par l'image (étape E1)

Écrit avant tout lancement d'un moteur d'OCR, sur le dev uniquement.

- Vérité terrain : `eval/verite_terrain_scans.csv`, lue sur les images des
  pages de référence de Dari Couspate, HPS, Maghreb Steel, Colorado et ALM
  (p. 28). Une valeur n'est acceptée que si les égalités tiennent sur les
  valeurs transcrites (brut − amortissements = net, actif = passif,
  bilan = CPC) ; sinon elle est marquée « à revoir ».
- Moteurs comparés : Tesseract 5 (langue fra) et docTR. Rendu à 300 DPI
  avec pypdfium2. Les mots et leurs positions passent par le lecteur par
  position existant (`positions.py`), sans règle nouvelle.
- **Critère : docTR n'est retenu que s'il lit strictement plus de chiffres
  exacts que Tesseract ; sinon Tesseract, plus léger.**

**Note pour l'étape d'intégration.** Un chiffre lu par OCR ne pourra donner
« OK » que si au moins un contrôle arithmétique sur des nombres différents
passe aussi : brut − amortissements = net, ou la somme des sous-totaux. Une
erreur systématique de l'OCR (le même chiffre mal lu de la même façon
partout) tromperait les deux égalités principales : actif = passif et
résultat du bilan = résultat du CPC, puisque chaque égalité compare deux
copies du même nombre.

**Précision du critère (écrite avant la mesure de Tesseract).** La mesure du
critère est le nombre de chiffres de la vérité terrain lus exactement par le
lecteur par position (10/48 pour docTR). Les valeurs présentes sur une ligne
et les erreurs systématiques sont des diagnostics, pas des critères.

## Étape E1 : vérité terrain des scans et choix du moteur (dev)

- **Vérité terrain** (`eval/verite_terrain_scans.csv`) : 48 valeurs lues sur
  les images, toutes acceptées. Pour chaque rapport, les égalités tiennent
  sur les valeurs transcrites : brut − amortissements = net, actif =
  passif, bilan = CPC, somme I + II + III, résultat avant impôts − impôts.
  Pour HPS, Maghreb Steel et Colorado, la somme des capitaux propres et
  (1) + (2) = (3) sont aussi vérifiés. Rapports : Dari Couspate, HPS,
  Maghreb Steel, Colorado, et ALM (CPC p. 28 seul). Aucune valeur « à
  revoir ».
- **Montage de la mesure** (`scripts/eval_ocr.py`) :
  - rendu à 300 DPI avec pypdfium2 ; doubles pages de HPS coupées en deux ;
  - mots et positions de l'OCR ramenés en points ;
  - libellés de `extract.py` et découpe par `positions.segment`. Aucune
    règle nouvelle, rien de branché.
  - Moteurs : docTR 1.2.0 (fast_base + crnn_vgg16_bn, torch CPU) et
    Tesseract 5.4.0 (fra, mode de page 3 par défaut).
  - docTR a été lancé deux fois (le second passage remplit le cache des
    mots), avec le même résultat ; Tesseract une fois.
  - Correction du script avant le calcul final : une zone de montants vide
    était classée « autre » au lieu de « non lu ». Les chiffres exacts n'en
    dépendent pas.

| Mesure | docTR | Tesseract |
|---|---|---|
| **Chiffres exacts par le lecteur (critère)** | **10/48** | **5/48** |
| Valeurs présentes sur une ligne de la page (diagnostic) | 35/48 | 25/48 |
| Lignes lues / ambiguës / libellé non trouvé / aucun montant (17) | 3 / 7 / 6 / 1 | 2 / 2 / 7 / 6 |
| Temps par page (moyenne / maximum) | 10,1 s / 21,5 s | 3,3 s / 5,3 s |
| Erreurs systématiques (diagnostic) | 1 | 0 |

- **Cause principale des échecs, commune aux deux moteurs : les
  libellés.**
  - « I+II+III » devient « 1+11+111 » (docTR) ou « I-HI-HII » (Tesseract).
  - Avec docTR, ces faux chiffres entrent dans la zone des montants (ligne
    ambiguë). Avec Tesseract, le mot porte des lettres et arrête la zone,
    qui reste vide.
  - « de l'exercice » devient « del l'exercice » (docTR).
  - Les libellés n'ont pas été corrigés (consigne).
- **Erreur systématique (docTR) :** à Dari, le résultat net N-1
  47 339 183,21 est lu « 473391 183,21 » au bilan (p. 13) et au CPC
  (p. 15). Un contrôle de format des montants (premier groupe de 1 à 3
  chiffres, groupes suivants d'exactement 3) l'aurait détectée : le premier
  groupe a 6 chiffres.
- **Autres erreurs de docTR**, non systématiques mais du même type
  (chiffre inséré ou groupes déplacés à la jonction de deux groupes) :
  « 565092 255,67 », « 6801 111 341,80 », « 2465 581 986,79 »,
  « 3056 343 992,26 ». Le contrôle de format les détecte toutes.
- **Limite de ce contrôle de format :** docTR écrit souvent un montant
  sans espaces (« 889458327,68 », « 2044852010 »). Le contrôle ne peut pas
  juger un montant sans séparateurs, et le lecteur l'accepte (règle « sans
  séparateurs »). Les erreurs de HPS sont de ce cas : « 1545389769 » pour
  1 555 989 769 au passif, « 101087742 » et « 101047742 » pour
  101 067 742. Elles ne sont pas systématiques ici, car lues différemment
  aux deux endroits, mais le format ne les aurait pas détectées.
- **Tesseract :**
  - erreurs de séparation : « -997984823 » pour -9 979 848,23, et
    « 8345977621 » (virgule perdue) ;
  - valeurs tronquées : « 086 494 » ;
  - HPS illisible (images floues) ;
  - aucune erreur systématique observée.
- **Application du critère :** docTR lit strictement plus de chiffres
  exacts que Tesseract (10 contre 5). **Le critère désigne docTR.**
  - Écart sur 48 valeurs de 5 rapports seulement.
  - docTR est environ trois fois plus lent.
  - Le seul cas d'erreur systématique observé vient de docTR.
- docTR et torch restent hors des dépendances du projet tant que le choix
  n'est pas validé.

## Étape E2 : réglages fixés avant la mesure (lecture docTR branchée, dev)

Écrits avant tout lancement du pipeline avec l'OCR.

- **Comparaison approximative des libellés (texte OCR seulement).**
  - Le libellé d'une ligne (les mots avant le premier montant) et chaque
    libellé de référence sont normalisés de la même façon : majuscules,
    sans accents, ponctuation remplacée par des espaces, puis table des
    confusions classiques de l'OCR appliquée des deux côtés.
  - Table : 1, l, L, | → I ; 0 → O ; 5 → S ; 8 → B.
  - Score : meilleur rapport de similarité (difflib) entre le libellé de
    référence et une fenêtre de mots contigus du libellé lu, de même
    longueur à un mot près.
  - La ligne reçoit le libellé de référence de meilleur score, parmi tous
    les libellés de l'état (totaux, résultats intermédiaires, impôts…),
    s'il atteint **0,85**. Sinon, la ligne n'a pas de libellé.
- **Zone des montants** : elle commence au premier mot qui a la forme d'un
  montant, sauf les renvois de note « (1) », « (2) ». Un tiret collé juste
  avant est gardé, pour le signe. La découpe reste celle de
  `positions.segment`.
- **Format** : un montant lu par OCR avec séparateurs doit avoir un premier
  groupe de 1 à 3 chiffres et des groupes suivants d'exactement 3 ; sinon
  la ligne est non vérifiable.
- **Confirmation par un calcul** : en OCR, « actif = passif » n'est OK que
  si brut − amortissements = net sur la ligne du total de l'actif. « Résultat
  net » n'est OK que si le résultat avant impôts − les impôts = le résultat
  net du CPC, colonne par colonne (N, N-1). Sinon : « non vérifiable :
  lecture OCR non confirmée par un calcul ».
- **Déclenchement** : l'OCR n'est tenté que si le rapport serait sinon
  « document scanné » ou « états scannés », ou s'il manque un des chiffres
  principaux alors que le document a des pages scannées. Passe 1 : toutes
  les pages scannées à 150 DPI, pour le repérage. Passe 2 : les seules pages
  candidates à 300 DPI, pour l'extraction. Les pages plus larges que hautes
  (doubles pages) sont coupées en deux.

## E2 en cours (branchement de docTR, dev)

Une ligne par point terminé. Rien n'est commité tant que les résultats ne sont
pas montrés.

- Point 1 (extra `[ocr]`) : fait. `python-doctr==1.2.0`, `torch==2.16.0`,
  `torchvision==0.29.2`, torch CPU par
  `--extra-index-url https://download.pytorch.org/whl/cpu`. Sans l'extra,
  `ocr_available()` est faux et le statut « scanné » reste inchangé.
- Point 3 (libellés OCR) : fait, réglages du pré-enregistrement (seuil 0,85,
  table des confusions sur la seule partie libellé, zone des montants au
  premier montant valide hors renvois « (1) »). Aucune règle pour une faute
  observée.
- Point 4 (format des montants OCR) : fait. Une ligne au format invalide n'a
  pas de montant (non vérifiable).
- Point 5 (confirmation par un calcul) : fait. Écart au texte demandé, à
  valider : un ÉCHEC non confirmé devient lui aussi « non vérifiable »
  (et pas seulement un OK), et « actif N-1 = passif N-1 » dépend de la même
  confirmation que l'actif N (brut − amortissements = net sur la ligne).
- Point 6 (traçabilité) : fait. Lecture « ocr-doctr », confiance = la plus
  faible confiance docTR des mots du montant ; colonnes `*_confiance`,
  `pages_ocr`, `confirmation_ocr` dans le CSV.
- Reprise après interruption (la mesure du point 7 s'est arrêtée pendant
  Maghreb Steel, code 4, après Dari et HPS) : cache disque des pages OCR
  dans `.cache/ocr/` (ignoré par git), clé = empreinte SHA-256 du PDF, page,
  résolution, avec le temps de lecture. Les 102 pages déjà lues (Dari, HPS)
  y ont été reprises de la mémoire du lancement interrompu, sans relecture ;
  leur temps de lecture n'est pas noté page par page : on garde le temps
  mesuré par rapport lors du lancement interrompu (Dari 923 s, HPS 3 706 s,
  mode classifieur, deux passes comprises).
- Point 2 (deux passes) : fait et mesuré. Sur le texte OCR à 150 DPI, le
  classifieur met la page de référence au rang 1 pour l'actif et le passif
  des 4 scans à bilan (Dari, HPS, Maghreb Steel, Colorado), et au rang 1 ou 2
  pour le CPC des 5 (rang 2 : Colorado, ALM ; la page voisine du CPC sur deux
  pages est essayée avec lui). HPS : rang 1 mais probabilités basses
  (passif 0,16, CPC 0,34), la meilleure page seule est essayée. Passe à
  300 DPI : 3 à 4 pages par rapport en mode classifieur, 3 à 9 en mode règles.
- Point 7 (mesure sur les 5 scans, `eval/ocr_pipeline_mesures.csv`) : fait.
  Aucun « OK » sur un chiffre faux, aucun chiffre faux retenu. Chiffres
  exacts (mêmes dans les deux modes) : Colorado 8/8, ALM 2/2, Dari 2/8,
  HPS 0/8, Maghreb Steel 0/8, soit 12/34. Contrôles OK : Colorado 5/5 ;
  ALM actif = passif (texte) ; tous les autres non vérifiables. Causes des
  abstentions : format invalide (Dari passif N-1 « 6801 111 341,80 »,
  résultat N-1 « 473391 183,21 », impôts ; Maghreb Steel actif
  « 7060 900381,06 », résultat N-1 du CPC) ; libellé sous le seuil (HPS
  « TOTAL GENERALIHIHI » : 0,84) ; ligne du passif de HPS mêlée à d'autres
  montants ; ALM : libellé des impôts « IMPÔTS SUR LES BENEFICES » (0,74
  face à « IMPOTS SUR LES RESULTATS »), d'où pas de confirmation du résultat
  alors que les deux chiffres lus sont exacts. Temps (mode classifieur,
  deux passes d'OCR comprises) : Dari 923 s, HPS 3 706 s (lancement
  interrompu), Maghreb Steel 436 s, Colorado 208 s, ALM 111 s ; hors OCR,
  1 à 10 s par rapport.
- Point 8 (non-régression, 18 rapports avec texte, deux modes) : fait.
  0 écart sur le statut, les quatre chiffres (N, N-1, page, lecture) et les
  cinq contrôles, entre le commit 9f4ce92 et le code de E2. L'OCR ne s'est
  déclenché sur aucun de ces rapports. Temps total : 28 s contre 24 s
  (classifieur), 27 s contre 24 s (règles).
- Décisions après la mesure :
  - Point 5 validé, avec la traçabilité demandée : un échec non confirmé
    est « non vérifiable » et son détail donne l'écart constaté (« actif et
    passif lus différents de X DH, lecture OCR non confirmée ») ;
    « actif N-1 = passif N-1 » OK est tracé « confirmation indirecte
    (ligne N confirmée) ».
  - Seuil des libellés inchangé (0,85, fixé avant la mesure). **Limite
    connue : HPS** (scan flou) reste non vérifiable : « TOTAL GENERALIHIHI »
    obtient 0,84, et la ligne du total du passif est mêlée à d'autres
    montants.
  - « Impôts sur les bénéfices » : sur les pages de CPC de référence du dev
    (texte, `eval/pages_reference.csv`, 23 rapports dont 4 scans), aucune
    société en plus d'ALM n'écrit ainsi la ligne XII ; toutes écrivent
    « Impôts sur les résultats » (Colorado, Dari, HPS, Maghreb Steel :
    scans, sans texte). Moins de deux sociétés : le libellé n'est pas
    ajouté, ALM reste non confirmé sur le résultat net.
  - Temps, d'après le cache (temps moyen par page lue) :

    | Rapport | 150 DPI | 300 DPI |
    |---|---|---|
    | Dari Couspate | 49 pages, temps non noté | 9 pages, temps non noté |
    | HPS | 40 doubles pages, temps non noté | 4 pages, temps non noté |
    | Maghreb Steel | 89 pages, 4,6 s | 9 pages, 5,4 s |
    | Colorado | 36 pages, 4,8 s | 6 pages, 6,4 s |
    | ALM | 20 pages, 5,1 s | 3 pages, 8,6 s |

    Les pages de Dari et HPS viennent du lancement interrompu, où le temps
    n'était noté que par rapport. Les 3 706 s de HPS ne s'expliquent pas
    par la charge d'OCR : 40 doubles pages coupées en deux font 80 moitiés,
    soit environ 40 pages A4 ; en E1, une moitié de page HPS prenait 2 à 5 s
    à 300 DPI. Avec les vitesses mesurées ensuite (environ 5 s par page),
    on attend 400 à 500 s. Le même lancement était lent pour Dari aussi
    (923 s pour 58 pages, environ 16 s par page, trois fois plus que
    Maghreb Steel ou Colorado) et s'est terminé brutalement (code 4). Le
    plus probable : la machine a été ralentie ou mise en veille pendant ce
    lancement. Ce n'est pas démontré : il faudrait relire les pages de HPS,
    ce que le cache évite. Pas d'optimisation à ce stade.

## Référence dev v0.6 (après l'étape E2, commit 9ec02cc)

Scores des 23 rapports du dev, OCR compris (pages lues depuis le cache,
code inchangé) : `eval/resultats_v0.6_classifieur.csv` et
`eval/resultats_v0.6_regles.csv`. Mêmes scores dans les deux modes :

| Contrôle | Classifieur | Règles | v0.5 |
|---|---|---|---|
| actif = passif | 19/23 | 19/23 | 18/23 |
| résultat net bilan = CPC | 18/23 | 18/23 | 17/23 |
| actif N-1 = passif N-1 | 19/23 | 19/23 | 18/23 |
| résultat net N-1 : bilan = CPC | 18/23 | 18/23 | 17/23 |

Gain : Colorado (lu par OCR, entièrement confirmé). Aucun ÉCHEC. Non OK, tous
« non vérifiable » : ALM (résultat net non confirmé par le calcul), Dari
Couspate, HPS, Maghreb Steel (lecture OCR rejetée ou non confirmée), Risma
(plusieurs jeux d'états cohérents).

## Critère de décision du test v0.6

Écrit avant le lancement. Jeu de test : 25 rapports (AL Darna 2024 ajouté ;
Marsa Maroc 2022, trouvé dans `data/test/` sans être enregistré, est mis de
côté dans `data/attente/` : Marsa Maroc est une société du dev). Modèle
eb2cf05a…56db28, extra [ocr] installé (docTR 1.2.0, torch 2.16.0+cpu).
Mode par défaut (classifieur), lancé une seule fois.

1. Sécurité : un seul faux "OK" sur un chiffre lu par OCR, et l'OCR
   reste expérimental, désactivé par défaut.
2. Utilité : l'OCR est recommandé dans le README si au moins un des
   3 scans connus du test (Addoha, Promopharm, Stroc) obtient
   actif = passif OK, sans faux "OK". Sinon, il reste expérimental.
3. Rapports avec texte : une régression est un "OK" devenu ÉCHEC ou un
   chiffre faux. Une abstention due à la recherche d'ambiguïté est
   comptée à part et expliquée.
4. Un lancement interrompu peut être repris depuis le cache si le code
   n'a pas changé : cela compte comme un seul lancement.

Limite : 3 scans ne suffisent pas pour estimer un taux de réussite.

## Évaluation v0.6 : lecture par l'image sur le jeu de test

Lancement unique, mode par défaut (classifieur), extra [ocr] installé, cache
OCR disque : `mizan analyse data/test --csv eval/test_v0.6.csv --json
eval/test_v0.6.json`. Terminé sans interruption (code 0). Aucune correction.

Scores : actif = passif 21/25, résultat net bilan = CPC 19/25, actif N-1 =
passif N-1 21/25, résultat net N-1 19/25.

**a) 23 rapports avec texte déjà testés** (comparés à
`eval/test_v0.5_classifieur.csv`) : 0 régression ; chiffres et contrôles
identiques ; aucune abstention due à la recherche d'ambiguïté. Sur les 24
rapports communs (Risma est passé au dev), v0.5 19/24 et 18/24, v0.6 20/24 et
18/24.

**b) Rapports où l'OCR s'est déclenché** (temps = lecture OCR, d'après le cache) :
- Stroc 2025 : 29 pages à 150 DPI (4,1 s par page), 4 à 300 DPI (pages 14 à
  17, 4,2 s par page) ; 136 s d'OCR. Actif = passif OK, N et N-1 (387 072 949,74 /
  400 557 494,03 DH, confiance 0,996 à 0,998), confirmé par brut − amortissements
  = net ; la colonne N-1 est tracée « confirmation indirecte ». Colonnes du CPC
  OK. Résultat net du CPC lu (476 019,82 / −12 577 347,63) et confirmé
  (1 369 063,82 − 893 044 ; −12 225 732,63 − 351 615). Résultat net du bilan
  introuvable : la ligne lue mêle le résultat de l'exercice et le total des
  capitaux propres. Contrôles du résultat net : non vérifiables.
- Promopharm 2025 : 14 pages à 150 DPI (4,4 s par page), 3 à 300 DPI (pages 9 à
  11) ; 76 s. Pages bien repérées (rang 1), aucun chiffre retenu. Les montants
  sont écrits avec des points comme séparateurs de milliers
  (« 1.219.927.998,22 ») : le lecteur OCR n'y voit pas de montant, la zone des
  montants ne commence jamais. Non vérifiable.
- Addoha 2025 : 58 pages à 150 DPI (3,6 s par page), aucune à 300 DPI ;
  206 s. Le classifieur retient les pages avec texte 25 à 27 (probabilités
  0,98 à 0,99), pas les pages scannées. Le total de l'actif n'y est pas lu
  (comme en v0.5). Non vérifiable.
- Changement de statut pour ces 3 rapports : « états scannés : lecture par
  l'image nécessaire » devient « analysé ». Ce n'est pas une régression au
  sens du critère, mais pour Addoha, le statut ne dit plus pourquoi rien n'est
  vérifiable. À analyser ensemble.

**c) Rapport neuf, AL Darna 2024** : actif = passif OK, résultat net
bilan = CPC OK, N-1 OK, colonnes du CPC non vérifiable (colonnes non séparées).
Pages 90 à 92, titrées « Comptes sociaux », en dirhams (montants à deux
décimales, séparateurs à points sur texte), total 4,46 milliards de DH.

**Faux « OK »** : aucun constaté. Vérifiés sur le texte des pages retenues :
unité, ordre de grandeur, périmètre social (AL Darna ; Stroc : « STROC
INDUSTRIE SA », modèle normal, pas de mention consolidée). OK obtenus par OCR
(Stroc) comparés à des publications externes : le résultat net 2025
(0,5 MDH) et 2024 (−12,5 MDH) concorde avec les communiqués relayés par la
presse (lejecos.com, allAfrica, boursenews.ma) ; le total du bilan, objet du
seul OK, est **non confirmé par une source externe** (seul un agrégateur de
données le donne, d'après une lecture du rapport lui-même).

**Application du critère** :
1. Sécurité : aucun faux « OK » sur un chiffre lu par OCR. Pas de déclenchement.
2. Utilité : Stroc obtient actif = passif OK sans faux « OK ». L'OCR est
   recommandé dans le README.
3. Rapports avec texte : 0 régression, 0 abstention d'ambiguïté.
4. Lancement unique, non interrompu.

Décision : **la lecture par l'image est recommandée** (extra [ocr]).
Limite : 3 scans, dont 1 réussi, ne suffisent pas pour estimer un taux de
réussite.

## Étape v0.6-B (dev)

- Protocole (commit 07fdce4) : Stroc, Promopharm et Addoha, examinés en détail,
  passent en dev. AFI 2025, Involys 2025 et MOX 2023 entrent au test sans être
  ouverts : 46, 78 et 179 pages, dont 31, 55 et 92 sous 200 caractères ; les
  trois semblent en grande partie scannés.
- README : à côté de 21/25 et 19/25, deux réserves (rapports conservés parce
  qu'ils réussissaient déjà ; OCR : un OK sur 1 scan sur 3).
- Points de milliers : le lecteur par position accepte « 1.219.927.998,22 »
  (premier groupe de 1 à 3 chiffres, puis groupes de 3 ; règle tracée « points
  de milliers »). Vu chez au moins deux sociétés (Marsa Maroc et Label'Vie en
  texte, Promopharm en OCR). Tests sur une ligne réelle de Marsa et une de
  Promopharm. Effet sur Promopharm : le total du passif est lu ; le rapport
  reste non vérifiable (libellé de l'actif « TOTAL GENERALIHIHII » à 0,81 sous
  le seuil, comme HPS ; résultat net N-1 du bilan mal formé ; libellé du
  résultat net du CPC illisible).
- Statut : si l'OCR s'est déclenché et qu'aucun contrôle principal n'est OK,
  le statut est « lecture par l'image sans contrôle principal OK », avec les
  pages lues à 150 DPI, les états lus à 300 DPI et la raison (détail des deux
  contrôles principaux).
- Diagnostic Stroc (image p. 15) : « Résultat net de l'exercice » et « Total
  des capitaux propres » sont deux lignes distinctes. Elles sont fusionnées par
  le regroupement des mots en lignes : la lettre « N » de l'intitulé vertical
  de la marge (« CAPITAUX PROPRES » écrit lettre par lettre) chevauche les deux
  lignes, et une ligne s'agrandit de chaque mot qui la rejoint. Correction
  générale proposée : rattacher un mot à une ligne d'après la distance de son
  centre au centre de la ligne, avec une tolérance fixe (la moitié de la
  hauteur médiane des mots), sans agrandir la ligne. Les intitulés verticaux
  de marge sont vus chez Stroc, Dari Couspate, Promopharm et Addoha.
- Diagnostic Addoha (image p. 25) : le choix des pages 25 à 27 est juste
  (« 1. COMPTES SOCIAUX », bilan actif, passif, CPC). L'échec vient des
  montants : le point sert à la fois aux milliers et aux décimales
  (« 19.099.559.579.37 » ; au CPC aussi « 15 593 839.45 »). Corrections
  générales proposées : (1) accepter un point décimal quand le dernier groupe
  a exactement 2 chiffres et que les groupes précédents sont bien formés
  (vu chez une seule société pour l'instant : « à confirmer ») ; (2) ne
  déclencher l'OCR que si les pages d'états retenues ou candidates sont
  elles-mêmes scannées (ici, 58 pages lues pour rien, environ 206 s).
- Vérité terrain : Stroc (p. 14, 15, 17), Promopharm (p. 9, 10, 11) et Addoha
  (p. 25, 26, 27, texte) ajoutés à `eval/pages_reference.csv` et
  `eval/verite_terrain_scans.csv` (36 valeurs). Égalités vérifiées : brut −
  amortissements = net, actif = passif, résultat bilan = CPC, (1) + (2) = (3),
  résultat avant impôts − impôts = résultat net (N et N-1). Valeurs relues sur
  l'image pour Stroc et Promopharm (dont la colonne (2) de Promopharm,
  −47 077,18). Page de vérification locale : `.cache/verif/index.html`
  (`scripts/verif_verite_terrain.py`).
- Non-régression, 23 anciens rapports, deux modes, face à
  `eval/resultats_v0.6_*.csv` : 0 écart sur les chiffres, pages et contrôles.
  Seul changement : le statut de Dari Couspate, HPS et Maghreb Steel devient
  « lecture par l'image sans contrôle principal OK (…) ».
- Scores dev, 26 rapports (`eval/resultats_v0.6B_*.csv`), identiques dans les
  deux modes : actif = passif 20/26, résultat net bilan = CPC 18/26, N-1
  20/26 et 18/26, aucun ÉCHEC. Stroc : actif = passif OK ; Promopharm et
  Addoha : non vérifiables.

## Étape v0.6-C (dev)

- Lignes OCR : un mot rejoint la ligne dont le centre est le plus proche du
  sien, si l'écart ne dépasse pas la moitié de la hauteur médiane des mots de
  la page ; le centre d'une ligne est celui de son premier mot et ne bouge
  pas. Le cache disque garde les mots ; les lignes sont refaites au
  chargement (aucune page relue). Une double page garde ses deux moitiés.
- Point décimal (« 19.099.559.579.37 », « 15 593 839.45 ») : accepté sur les
  pages avec texte seulement, si le dernier groupe a exactement 2 chiffres et
  que les groupes précédents sont bien formés, avec au moins un séparateur de
  milliers (sauf « 0.00 »). Jamais en OCR. Règle tracée « point décimal (à
  confirmer) », vue chez une seule société (Addoha).
- Déclenchement de l'OCR : seulement si un état manque (document ou états
  scannés, ou aucune page repérée pour le bilan ou le CPC) et que des pages
  scannées existent, ou si un chiffre principal manque et qu'une page d'état
  retenue, ou sa voisine, est scannée. Première version sans le cas « aucune
  page repérée pour le bilan ou le CPC » : Colorado, en mode règles, perdait
  ses 5 OK (pages 7 et 61 prises pour le bilan, aucun CPC) ; cas ajouté,
  conformément à la demande.
- Chiffres exacts de docTR sur les 84 valeurs (`scripts/eval_ocr_verite.py`,
  lecteur OCR du pipeline sur les pages lues à 300 DPI, Addoha compris ;
  même convention de colonnes que le pipeline) : 32/84 et 0 faux avant la
  correction des lignes, 35/84 et 2 faux après (`eval/ocr_verite_v0.6C.csv`).
  Gains : Stroc 10 → 12, HPS 0 → 2. Perte : Maghreb Steel 2 → 1 (scan incliné :
  sur la ligne du résultat net, le montant N-1 s'écarte de plus d'une
  demi-hauteur du centre de la ligne et forme une ligne à part). Les 2 faux :
  le total du passif N-1 de HPS, lu « 1545389769 » pour 1 555 989 769, sans
  séparateurs donc hors du contrôle de format ; il était caché avant par la
  fusion des lignes.
- Non-régression face à `eval/resultats_v0.6B_*.csv` (23 anciens rapports et
  3 nouveaux, deux modes) : aucun OK perdu, aucun ÉCHEC. **Un chiffre faux
  nouveau** : HPS, total du passif N-1 = 1 545 389 769 (lecture ocr-doctr,
  confiance 0,584), dans les deux modes ; aucun contrôle ne le porte en OK
  (total de l'actif introuvable). C'est une régression au sens du journal
  (« un chiffre faux »). Gains : Addoha 5 contrôles OK par le texte (point
  décimal ; chiffres égaux à la vérité terrain ; OCR non déclenché), Stroc
  résultat net bilan = CPC OK, N et N-1 (476 019,82 / −12 577 347,63, égaux à
  la vérité terrain).
- Scores dev, 26 rapports, identiques dans les deux modes : actif = passif
  21/26, résultat net bilan = CPC 20/26, N-1 21/26 et 20/26, aucun ÉCHEC
  (`eval/resultats_v0.6C_*.csv`).
- Chiffres non confirmés (décision après la non-régression) : un chiffre lu
  par OCR n'est retenu que si un calcul ou un contrôle OK le confirme,
  colonne par colonne (actif : brut − amortissements = net ; passif :
  actif = passif OK ; résultat net du CPC : résultat avant impôts − impôts,
  ou le contrôle du résultat net OK ; résultat net du bilan : le contrôle du
  résultat net OK). Sinon, il va dans `non_confirmes` (« lu, non confirmé » :
  chiffre, colonne, valeur, page, confiance, ligne), visible dans le CSV
  (`lus_non_confirmes`), le JSON et le terminal, hors de tout score. Un N-1
  confirmé indirectement (actif, passif) garde la mention « N-1 : confirmation
  indirecte (ligne N confirmée) ». Les contrôles gardent dans leur détail les
  valeurs lues.
- Mesure (`scripts/eval_ocr_verite.py`, `eval/ocr_verite_v0.6C.csv`) : lus
  exacts 35/84, lus faux 2 (HPS, passif N-1) ; retenus exacts 26/58 chiffres
  de sortie (18 lus par OCR : Colorado, ALM, Stroc ; 8 par le texte : Addoha),
  **retenus faux 0**.
- Non-régression face à v0.6-C (deux modes) : aucun OK perdu, aucun ÉCHEC,
  mêmes scores (21/26, 20/26, 21/26, 20/26). Mis à part comme « lu, non
  confirmé » : HPS (passif N et N-1, dont le N-1 faux), Promopharm (passif N et
  N-1, justes), ALM (résultat net du CPC N et N-1, justes mais sans
  confirmation par le calcul : libellé des impôts propre à ALM).
  `eval/resultats_v0.6C_*.csv` remplacés par ces résultats.
- **Limite connue, Maghreb Steel (scan incliné)** : avec les lignes par
  distance au centre, le montant N-1 de la ligne du résultat net du bilan
  (p. 59) s'écarte de plus d'une demi-hauteur du centre de la ligne et forme
  une ligne à part ; le lecteur lit 1 chiffre exact sur 10 au lieu de 2. Aucun
  contrôle n'était OK avant ; aucun ne l'est après. Une correction de
  l'inclinaison n'est pas faite : le lecteur OCR est gelé pour E3.
- Lecteur OCR gelé à partir de ce commit, jusqu'à la fin de E3.

## Vérité terrain vérifiée à la main (2026-12-22)

- `eval/verite_terrain_scans.csv` : 84 valeurs transcrites avec assistance IA,
  validées par des égalités comptables, puis toutes vérifiées à l'œil par
  l'auteur. L'auteur a comparé les 84 valeurs aux images des pages le
  22 décembre 2026 : aucun écart. Nouvelle colonne `verification_humaine`,
  « ok » pour les 84 valeurs ; aucune autre valeur modifiée.
- Composition : 7 rapports aux états scannés (72 valeurs : Dari Couspate,
  HPS, Maghreb Steel, Colorado, ALM, Stroc, Promopharm) et 1 rapport avec
  texte, Addoha (12 valeurs, pages 25 à 27).
- Score de docTR séparé (`eval/ocr_verite_v0.6C.csv`, inchangé) :
  - 72 valeurs scannées : lus exacts 35/72, lus faux 2 (HPS, passif N-1) ;
    50 chiffres de sortie, retenus exacts 18 (tous lus par OCR), retenus
    faux 0 ;
  - 12 valeurs d'Addoha : la mesure fait lire l'image des pages par docTR
    bien qu'elles aient du texte, pour mesurer docTR seul : lus exacts 0/12,
    lus faux 0 (8 libellés non reconnus, 4 formats invalides ou ambigus).
    Dans le pipeline, l'OCR n'est pas déclenché pour Addoha : ses 8 chiffres
    de sortie sont lus par le texte (pypdfium2 6, pdfplumber positions 2),
    tous exacts.

## Critère de décision de l'étape E3 (trois lecteurs d'images, dev)

Écrit et commité avant toute mesure. Candidats : docTR (lecteur gelé, commit
4378dda), Granite-Docling 258M via docling, Qwen3-VL 8B instruct via Ollama.
Rien n'est branché dans le pipeline ; rien n'est lancé sur `data/test/`.

Mesure : valeurs lues exactes sur les 72 valeurs des 7 rapports scannés.
Addoha est donné à part, sans compter dans la décision.
Un candidat ne remplace docTR que s'il remplit trois conditions :
a) au moins 10 valeurs exactes de plus que docTR sur ces 72 ;
b) 0 valeur fausse retenue après les sécurités, et aucun faux "OK" ;
c) au plus 10 minutes par page en moyenne.
Si les deux y arrivent, le plus exact gagne ; à moins de 5 valeurs
d'écart, le plus léger. Les valeurs fausses lues sont publiées pour
chaque lecteur, même rejetées ensuite.

Compléments :
- Référence docTR (`eval/ocr_verite_v0.6C.csv`) : 35 valeurs lues exactes
  sur les 72 scannées, 2 fausses lues, 0 fausse retenue. Le seuil de la
  condition a) est donc de 45/72.
- Addoha est hors décision : son point décimal est refusé en OCR par le
  contrôle de format, quel que soit le lecteur. Diagnostic donné à titre
  indicatif : nombre de ses 12 valeurs transcrites correctement avant ce
  contrôle.
- Même diagnostic avant contrôle pour les 72 valeurs : il sépare les
  erreurs de lecture des refus dus aux sécurités.

Protocole :
- Mêmes pages de référence pour tous les lecteurs.
- Consigne fixe pour Qwen : transcrire chaque ligne du tableau en JSON
  (libellé, cellules telles qu'écrites, signes compris), null si illisible ;
  ni valeurs attendues, ni égalités comptables ; température 0, contexte
  suffisant pour une page entière.
- Les tableaux obtenus passent par les mêmes contrôles de format et de
  calcul que docTR.
- Essai de chaque nouveau lecteur sur une page d'un rapport absent de la
  vérité terrain ; sortie brute et temps montrés avant la mesure, consigne
  gelée ensuite.
- Mesure unique, en arrière-plan, avec cache et log. Pour chaque lecteur :
  exactes, fausses, absentes ; fausses qui passent le format ; fausses
  retenues ; contrôles OK par rapport ; temps par page.

Complément au critère E3 (après l'essai sur Cimar p. 46, avant tout nouvel
essai de Qwen) : premier essai de Qwen3-VL sur la page entière, consigne
« chaque ligne du tableau », 300 DPI : 3 036 s pour la page (deux moitiés,
1 311 s et 1 724 s, 100 % CPU). Granite-Docling : 328 s pour la page, plus
392 s de chargement du modèle.

« Qwen a droit à un seul second essai de réglage, sur Cimar p. 46, avec
une consigne limitée aux lignes utiles et des images à 200 DPI. S'il
prend au plus 10 minutes pour la page entière et lit justes les totaux
et le résultat net, ces réglages sont gelés et il est mesuré. Sinon, il
est éliminé par la condition c). Une mesure pourra alors être faite
hors décision, pour connaître son niveau de lecture. »

## Réglages de Qwen3-VL gelés (2026-12-22)

Second essai de réglage sur Cimar p. 46, 200 DPI, consigne limitée aux
lignes utiles (total général, résultat net de l'exercice, résultat avant
impôts, impôts sur les résultats, résultat net), JSON seulement,
température 0, seed 0, num_ctx 16384, num_predict 1024 (`QWEN_CONSIGNE`
et `QWEN_OPTIONS` de `scripts/e3_lecteurs.py`, commit 307d089).

- Essai 1 (300 DPI, consigne « chaque ligne du tableau ») : 3 036 s pour
  la page (1 311 s et 1 724 s par moitié).
- Essai 2 : 235,8 s pour la page, chargement compris (9,5 s). Moitié
  actif : 113,5 s, dont lecture de l'image 83,9 s et écriture 17,8 s
  (2 253 jetons en entrée, 119 en sortie). Moitié passif : 122,3 s, dont
  lecture 92,7 s et écriture 27,2 s (2 253 / 147 jetons). Arrêt naturel
  des deux réponses.
- Totaux actif (16 635 639 053,35 ; 8 746 825 559,54 ; 7 888 813 493,81 ;
  4 802 795 230,72), total passif et résultat net (1 242 674 880,15 ;
  899 492 066,58) lus justes.

Condition du second essai remplie : ces réglages sont gelés et Qwen est
mesuré.

## Étape E4 : Qwen en second lecteur (dev, 2026-12-22)

Sur les 7 rapports scannés du dev, avec les lectures de Qwen en cache (E3), sans relancer Qwen ; rien sur `data/test/`. Score de développement : les corrections viennent des erreurs vues sur ces mêmes 72 valeurs.

Changements :
- **Égalités au centime :** pour un chiffre lu par l'image, tout écart non nul (même supérieur à 1 DH) donne non vérifiable avec l'écart ; calculs de confirmation au centime pour des montants avec centimes. Avant le changement, 0 contrôle OK du dev avait un écart non nul (0/10 image, 0/80 texte).
- **Actif N-1 lu par l'image :** retenu seulement si actif N-1 = passif N-1 est OK ; la confirmation indirecte par la ligne N est supprimée.
- **Double page :** le total du passif n'est jamais pris dans la moitié de l'actif (HPS).
- **Libellé répété :** une première cellule de Qwen qui répète le libellé est retirée.
- **Second lecteur :** option `--second-lecteur qwen`, désactivée par défaut. Il est appelé si un chiffre principal manque ou n'est pas confirmé après docTR, sur les mêmes pages, avec les mêmes confirmations. Les égalités docTR / Qwen sont tracées ; un accord des deux lecteurs est affiché, sans valoir OK. Sans Ollama : docTR seul, avec un message.

Mesure (`eval/e4_second_lecteur.csv`) :
- **Avant la règle sur l'actif N-1 :** docTR + Qwen donnait 26/50 et 1 faux retenu (Maghreb Steel, actif net N-1 7 086 494 747,48 au lieu de ,46, gardé par la confirmation indirecte).
- **docTR seul :** 17/50 retenus exacts (l'actif N-1 de Dari n'est plus retenu), 0 faux, 0 faux OK, 12 contrôles OK.
- **docTR + Qwen :** 26/50, 0 faux, 0 faux OK, 17 contrôles OK, 13 pages envoyées à Qwen.

Non-régression sur le dev, deux modes : rapports avec texte identiques, avec ou sans second lecteur ; aucun contrôle OK perdu sur les rapports lus par l'image.

## Critère du test v0.7 (jeu scellé)

Écrit et commité avant tout lancement, sans changement de code depuis be891e4.

« Deux lancements uniques sur les 25 rapports : A) docTR seul, B) docTR + Qwen. Scans neufs : AFI, Involys, MOX.
a) Sécurité : après les lancements, l'auteur vérifie à l'œil, sur l'image, chaque valeur retenue lue par image. Une seule fausse valeur retenue ou un seul faux "OK" venant de Qwen, et l'option reste expérimentale. Si l'erreur vient de docTR seul, la lecture par l'image n'est plus recommandée.
b) Utilité : l'option Qwen est recommandée si B donne au moins un contrôle principal OK de plus que A sur les 3 scans neufs.
c) Rapports déjà testés : une régression est un OK devenu ÉCHEC ou un chiffre faux. Une abstention due aux règles d'E4 est comptée à part.
d) Le total "premier passage" utilise le lancement A, mode par défaut.
e) Une reprise depuis le cache, code inchangé, compte comme le même lancement.
Limite : 3 scans ne permettent pas d'estimer un taux de réussite. »

## Évaluation v0.7 : second lecteur, décision (2026-12-23)

Deux lancements uniques sur les 25 rapports du test, code be891e4, critère commité avant (2975374) : A) docTR seul, mode par défaut (`eval/test_v0.7_A.csv`) ; B) docTR + Qwen (`eval/test_v0.7_B.csv`). B a été relancé une fois après une veille de Windows survenue avant toute lecture (rien lu, rien écrit), PC sur secteur, code inchangé : même lancement (règle e).

Résultats :
- A et B identiques sur les 25 rapports. Qwen a lu 8 pages (AFI p. 17 à 20, Involys p. 32 à 35), aucun chiffre retenu.
- AFI : 5 contrôles non vérifiables, montants à point décimal refusés en OCR. Involys : 5 non vérifiables, total « TOTAL I+II+III » non reconnu en OCR. MOX : états avec texte, 4 contrôles principaux OK.
- 22 rapports déjà testés : aucune régression, aucun chiffre changé face à `eval/test_v0.6.csv`.
- Lancement A : actif = passif 21/25, résultat net 20/25, actif N-1 21/25, résultat net N-1 20/25, colonnes du CPC 8/25 (1 échec, Oulmès, déjà en v0.6).
- Premier passage (règle d) : actif = passif 27/41, résultat net bilan = CPC 24/41.
- Temps : A 631 s, B 1 034 s (Qwen environ 125 s par page).

Décision, critère appliqué tel qu'écrit :
- a) Sécurité : aucune valeur lue par l'image retenue, ni dans A ni dans B ; rien à vérifier à l'œil. Cela ne prouve pas la fiabilité : la sécurité n'a pas été mise à l'épreuve.
- b) Utilité non remplie : B ne donne aucun contrôle principal OK de plus que A sur les 3 scans neufs. L'option Qwen reste expérimentale et désactivée par défaut.
- c) Aucune régression, aucune abstention due aux règles d'E4.
- Dans les tests, la lecture par l'image a réussi sur 1 vrai scan sur 5 (Stroc). Trois scans ne permettent pas d'estimer un taux de réussite.

Protocole : AFI 2025 et Involys 2025, examinés en détail, passent en dev. Le test garde 23 rapports, à compléter avant le prochain test. Rien n'est lancé.

Pistes non appliquées (la lecture par l'image est gelée) :
- Point décimal en OCR (Addoha, AFI) : montants comme « 83 801 800.69 », aujourd'hui refusés par le contrôle de format. Une lecture fausse serait désormais protégée par le calcul au centime.
- « TOTAL I+II+III » seul en OCR (Disway, Involys) : libellé du total sans « GÉNÉRAL », reconnu pour le texte seulement.

## Critère de l'étape F2 : extraction des 14 chiffres clés (2026-12-23)

Écrit et commité avant le code. Dev uniquement, pages avec texte ; la lecture par image reste gelée ; rien sur `data/test/`.

« F2 est validée si, sur les 224 valeurs de la vérité terrain :
a) 0 valeur fausse retenue ;
b) au moins 180 valeurs retenues exactes ;
c) 0 écart sur les chiffres et contrôles existants du dev.
Une cellule vide est juste si elle est rendue vide. C'est un score de développement : la généralisation se mesurera sur le jeu scellé. »

## F2 : première extraction des chiffres clés (2026-12-24)

Première mesure avant toute correction, critère F2 commité avant (148d4d9) : 152 retenues exactes, 0 fausse, 0 lue non confirmée, 72 absentes sur 224. a) rempli, b) non rempli, c) rempli (dev complet avant et après : CSV principal, sortie et JSON identiques hors chiffres clés). Causes et détail : `docs/chiffres_cles.md`, section 4 ; `eval/f2_mesure1.csv`.

Point de sécurité : chez Jet Contractors 2024 et SBM 2025, ancre tombée sur l'ESG voisin (pas d'ancre CPC reconnue), 12 valeurs retenues depuis l'ESG. À corriger avant toute autre correction.

Vérité terrain, écart trouvé après la vérification de l'auteur (2026-12-24) : Microdata 2024, dettes de financement (C) N et N-1, p. 21. Sur l'image agrandie, les deux cellules de la rubrique sont vides (seules ses lignes de détail portent « 0,00 »). La vérité terrain passe de 0.00 à « cellule vide », comme Cimar N-1. Aucune autre valeur 0,00 dans la vérité terrain.

## F2 : corrections et décision (2026-12-24)

Corrections choisies par l'auteur après la première mesure, appliquées une par une : sécurité de l'ancre du CPC (152 → 152, plus aucune valeur de l'ESG chez Jet Contractors 2024 et SBM 2025), formule qui ne coupe plus un libellé (212), lettre de rubrique sans parenthèses (216), parenthèse fermante hors du libellé (222). Deuxième mesure : 222 retenues exactes, 0 fausse, 2 absentes (LafargeHolcim CA, tiret proche, limite). Non-régression : dev complet, CSV principal, sortie et JSON identiques hors chiffres clés.

Décision, critère appliqué tel qu'écrit : a) rempli, b) rempli (222 ≥ 180), c) rempli. F2 validée. Score de développement, vérité terrain non indépendante de la couche texte ; la généralisation se mesurera sur le jeu scellé. Limites et causes relevées sur les autres rapports : `docs/chiffres_cles.md`, section 4.

## F2-b : texte vertical, lignes décalées, continuité (2026-12-25, avant le test v0.8)

Dev uniquement, rien sur data/test/. Attendu fixé par l'auteur : 0 fausse retenue et au moins 222 exactes sur 224.

1. Texte vertical : mots aux caractères tournés d'un quart de tour (matrice des caractères) ignorés en formant les lignes. Gain : Lesieur capitaux propres N et N-1, Marsa fournisseurs N et N-1 ; 224 valeurs inchangées (222 / 0 / 2). Une somme de bloc compte désormais une ligne de montants sans libellé (SBM, comptes d'associés).
2. Lignes décalées : page signalée si au moins deux lignes consécutives ont leurs montants à plus d'une demi-hauteur de ligne de leur libellé ; ses valeurs de force faible ou moyenne deviennent « lu, non confirmé : lignes décalées ». Pages touchées : Jet Contractors 2024 p. 39 et 2025 p. 51 ; 10 valeurs, toutes justes sur l'image. Les 24 valeurs retenues auparavant chez Jet Contractors ont été vérifiées sur l'image : aucune sur la mauvaise ligne. Lecture décalée non corrigée : limite.
3. Continuité (affichage seulement) : CTM 2025/2024, 13 chiffres égaux, TRP non comparable ; Jet Contractors 2025/2024, 6 chiffres du CPC égaux, CA en écart (lecture décalée de 2024, non confirmée).

4. Sécurité ajoutée à la demande de l'auteur : dans un bloc qui contient une ligne de montants sans libellé, une cellule vide confirmée par la somme du bloc devient « lu, non confirmé : montant sans libellé dans le bloc » (N et N-1 séparément). Seul bloc concerné du dev : SBM 2025 passif p. 67, bloc F ; la ligne sans libellé vient du regroupement des mots (une lettre verticale ouvre la ligne, le libellé « Comptes d'associés » est 0,3 pt sous ses montants), pas de l'impression. Fournisseurs retenus vérifiés sur l'image, justes ; aucune valeur touchée.

Mesure (`eval/f2_mesure3.csv`) : 222 retenues exactes, 0 fausse, 0 non confirmée, 2 absentes (LafargeHolcim CA, limite inchangée). Autres rapports ancrés : 210/294 confirmés (216 après F2, + 4 texte vertical, − 10 lignes décalées).

Non-régression : dev complet relancé, CSV principal et JSON identiques à la référence d'avant F2 hors chiffres clés, sortie identique hors noms de fichiers. 197 tests réussis. Conditions de l'auteur remplies (0 fausse, 222 ≥ 222, 0 écart, tests réussis) : commit autorisé.

## Critère du test v0.8 : chiffres clés (jeu scellé)

Écrit et commité avant tout lancement, sans changement de code depuis ed9f390 (F2-b). 28 rapports : 23 déjà testés, 5 neufs (AL Darna 2025, Aradei Capital 2025, Cartier Saada 2025-26, RDS 2025, Zellidja 2025), aucune société du dev. Un seul lancement, mode par défaut, avec --chiffres-cles, vers `eval/test_v0.8.csv` et `eval/test_v0.8.json`.

« a) Sécurité : l'auteur vérifie 60 chiffres clés retenus, tirés au hasard (graine 20261225) sur au moins 12 rapports, dont tous les rapports neufs qui en ont. Montant, libellé et page doivent être justes. Une seule erreur, et les chiffres clés restent expérimentaux.
b) Utilité : au moins 60 % des chiffres clés sont retenus sur les rapports dont les deux contrôles principaux sont OK.
c) Les rapports neufs sont présentés à part.
d) Contrôles existants : aucune régression face à test_v0.7_A.csv.
e) Une "cellule vide" retenue compte comme une valeur et peut être tirée dans l'échantillon.
f) Vérifier un extrait ne fait pas passer un rapport en dev ; analyser la cause d'un échec, si. »

Échantillon F2 (`eval/f2_echantillon.csv`, 30 valeurs retenues, graine 20261224, 11 rapports) : vérifié par l'auteur sur l'image, montant, libellé et page ; aucun écart. Colonne verification_humaine remplie « ok ». Regroupement des lignes de SBM p. 67 (lettre verticale) : non corrigé, gardé comme limite à la demande de l'auteur.

## Évaluation v0.8 : chiffres clés, décision (2026-12-27)

Un seul lancement sur les 28 rapports du test, code c3a5c88 (ed9f390 + critère), critère commité avant (c3a5c88), mode par défaut, avec --chiffres-cles (`eval/test_v0.8.csv`, `eval/test_v0.8.json`, `eval/test_v0.8_chiffres.csv`). Lancé sur batterie, mise en veille empêchée par le processus, sans interruption. Un premier essai du lanceur n'avait pas démarré l'analyse (exécutable introuvable : aucun PDF lu, aucun fichier écrit).

Résultats :
- Rapports déjà testés (23) : aucune régression, toutes les colonnes de `eval/test_v0.7_A.csv` identiques. Deux colonnes nouvelles (continuité du total du bilan et du résultat net), remplies seulement pour AL Darna 2025 : OK, OK.
- Chiffres clés : 539 retenus (344 forte, 83 moyenne, 112 faible), 23 lus non confirmés, 222 absents sur 784. Rapports aux deux contrôles principaux OK (24) : 535/672 retenus (79,6 %). Rapports neufs aux deux contrôles OK (4) : 80/112 (71 %).
- Sécurités : lignes décalées 0 ; montant sans libellé 0 ; ancre du CPC refusée 70 valeurs (AFG, MOX, Sonasid, TGCC, Total, 14 chacun) ; hors zone du résultat net 8 (AL Darna 2025).
- Rapports neufs : AL Darna 2025 (rapport neuf d'une société déjà testée), Aradei Capital, Cartier Saada, RDS, Zellidja. Premier passage : actif = passif 4/5, résultat net bilan = CPC 4/5 (Cartier Saada non vérifiable). Total premier passage : 31/46 et 28/46.
- Échantillon : 60 valeurs retenues (graine 20261225, 25 rapports, dont les 4 neufs qui en ont, 8 valeurs ; 6 cellules vides), vérifiées par l'auteur sur l'image (montant, libellé, colonne, page) : 60/60 justes (`eval/test_v0.8_echantillon.csv`).

Décision, critère appliqué tel qu'écrit, sans correction :
a) Sécurité : 0 erreur sur 60, sur 25 rapports (≥ 12), tous les neufs qui ont des valeurs retenues compris : rempli. Les chiffres clés ne restent pas expérimentaux. 0 erreur sur 60 n'exclut pas un taux d'erreur allant jusqu'à environ 5 % (borne à 95 %, règle des trois).
b) Utilité : 535/672 = 79,6 % ≥ 60 % : rempli.
c) Rapports neufs présentés à part : rempli.
d) Aucune régression face à test_v0.7_A.csv sur les 23 rapports déjà testés : rempli.
e) Cellules vides retenues comptées comme valeurs, 6 tirées dans l'échantillon : rempli.
f) La vérification des extraits n'a fait passer aucun rapport en dev : rempli.

Critère v0.8 rempli. Limite notée, sans correction ni analyse : ancre du CPC refusée chez AFG, MOX, Sonasid, TGCC et Total (70 valeurs) ; ces rapports restent en test. Réserve : la plupart des rapports du test avaient été gardés parce qu'ils réussissaient les contrôles. Version 0.8.0.

Note (2026-12-27), correction de documentation : « la lecture par l'image n'a réussi que sur 1 vrai scan sur 5 dans les tests » comptait Addoha, dont les états ont du texte. Le compte juste est 1 vrai scan sur 4 (Stroc ; Promopharm, AFI et Involys non vérifiables). Cartier Saada (test v0.8) a été lu par le texte (colonne methode de `eval/test_v0.8.csv` : pypdfium2), il ne compte pas. README et `docs/evaluation.md` corrigés ; les entrées précédentes du journal restent inchangées.

## Critère de l'étape F3 : ratios et variations (dev seulement)

Écrit et commité avant le code, avec la référence `scripts/reference_ratios.py` (calculée depuis `eval/verite_terrain_chiffres.csv`, sans importer mizan ; sortie `eval/f3_reference.csv`). Indicateurs, pour N et N-1 : marge d'exploitation = III / CA ; marge nette = résultat net / CA (dans la référence : XI − XII) ; endettement = DF / CP ; trésorerie nette = TRA − TRP, en dirhams ; créances clients en jours de CA = CLI / CA × 360. Variation de N-1 à N des 14 chiffres clés. Règles : composant absent ou « lu, non confirmé » : non calculable, avec la raison ; dénominateur vide, nul ou négatif : non calculable ; cellule vide ailleurs : zéro, avec la mention ; variation relative seulement si N et N-1 sont strictement positifs, sinon en montant ; chiffres de deux états seulement si le contrôle qui les relie est OK ; force = la plus faible des composants ; aucun seuil, aucun jugement. Sortie : option --ratios, désactivée par défaut. Unités comparées : fraction (marges, endettement, variations relatives), jours, dirhams. Fractions de la référence écrites avec 8 décimales ; chaque variation porte aussi son montant en dirhams. L'arrondi au millier de Maroc Telecom pèse environ 0,00000005 de son CA, bien en dessous de la tolérance.

« F3 est validée si, sur les 8 rapports de la vérité terrain :
a) 0 indicateur et 0 variation faux face à la référence commitée avant le code : écart maximal de 0,00001 pour les fractions (0,001 point), 0,001 jour pour les créances et 0,01 DH pour les montants, sur les valeurs non arrondies ;
b) 74 indicateurs sur 80 et 111 variations sur 112 sont rendus : seul le CA de LafargeHolcim, non lu, manque ;
c) l'auteur recalcule à la main 10 indicateurs tirés au hasard (graine 20261227) à partir des PDF : une seule erreur, et F3 n'est pas validée ;
d) sans --ratios, toutes les sorties du dev sont identiques.
La couverture des autres rapports du dev est publiée sans seuil : elle découle de l'extraction, déjà testée. »

Référence : 80/80 indicateurs et 112/112 variations calculables depuis la vérité terrain (le CA de LafargeHolcim y figure ; c'est l'extraction qui ne le lit pas). Mentions « cellule vide, compte pour zéro » : Cimar DF N-1 (endettement N-1, variation DF), Microdata DF N et N-1 (endettement N et N-1, variation DF à 0 DH).

Totaux de contrôle, calculés à part par l'auteur depuis la même vérité terrain et comparés à la somme des 8 rapports de la référence, valeurs non arrondies (sans sens comptable) : marge d'exploitation N −1,008012, N-1 −0,932696 ; marge nette 2,289165, −0,915695 ; endettement 4,807651, 3,559001 ; créances 3 080,7638 j, 5 179,0208 j ; trésorerie nette −10 743 425 084,07 DH, −9 898 194 216,70 DH ; variations : 112 en montant, total 17 297 656 920,04 DH, dont 91 aussi en fraction, total 23,374593. Tous concordent.

Précision du 28 décembre 2026 : les totaux de contrôle ci-dessus n'ont pas été calculés « par l'auteur » ; ils ont été calculés à part par un autre programme, avec l'aide d'un assistant IA, depuis la même vérité terrain.

## Décision F3 (28 décembre 2026)

Code : `src/mizan/ratios.py`, option `--ratios`. Marge nette : résultat net du CPC déjà confirmé par le contrôle « résultat net bilan = CPC » de l'exercice (XI − XII reste réservé à la référence) ; ce changement n'a déplacé que 5 marges nettes, de moins de 5·10⁻⁸, statut et force inchangés, et la graine 20261227 redonne la même fiche. L'indicateur « endettement » est affiché « dettes de financement / capitaux propres », même formule : Maroc Telecom 2020 donne 0,05 % alors que sa trésorerie passif atteint 11,05 milliards de DH. Le fichier de référence garde le nom « endettement ».

- a) 0 faux : indicateurs 74 justes, 0 faux ; variations 111 justes, 0 faux. Écart maximal 5·10⁻⁸ (fraction), 4·10⁻⁷ jour, 10⁻⁷ DH.
- b) 74/80 indicateurs et 111/112 variations rendus ; ne manquent que les 6 indicateurs et la variation qui dépendent du CA de LafargeHolcim (absent, « séparation des montants ambiguë »).
- c) 10 indicateurs tirés (graine 20261227, `eval/f3_fiche.csv`, noms tels que tirés, avec « endettement »), recalculés par l'auteur : 10/10 concordent avec Mizan et avec la référence, dans les tolérances du critère ; aucun écart, aucune image à revoir.
- d) Sans `--ratios`, sorties du dev identiques : JSON et CSV principal octet pour octet, identiques à ceux d'avant F3 ; sortie du terminal identique aux chemins près et hors la ligne « Chiffres clés enregistrés dans … » du passage de comparaison. Relancé après la dernière modification de `cli.py`.
- Tests : 206 réussis.
- Couverture des 20 autres rapports du dev, sans seuil : marge d'exploitation 10/40, marge nette 10/40, DF/CP 16/40, trésorerie nette 12/40, créances en jours 10/40, variations 105/280 ; les non-calculs viennent tous de composants absents.

F3 est validée sur le développement, pas encore testée sur le jeu scellé. Version inchangée : 0.8.0.

Précisions sur le recalcul c) (28 décembre 2026) :
- Pour les 10 calculs, un assistant IA a repéré les cases à lire ; l'auteur a lu et tapé les montants.
- L'auteur n'avait pas les résultats sous les yeux, mais la référence avait été affichée plus tôt et les réponses 3 et 9 avaient été citées.

## Critère de l'étape D1 : page de démonstration fixe (29 décembre 2026)

Trois rapports du dev, déjà vérifiés à l'œil : Cimar 2025, Maroc Telecom 2020, LafargeHolcim 2025. Rien sur data/test/ ; les sorties de Mizan ne changent pas.

« D1 est validée si :
a) aucun chiffre n'est écrit à la main : la page lit un fichier produit par Mizan, et un test vérifie que chaque chiffre clé affiché est égal à eval/verite_terrain_chiffres.csv ;
b) un chiffre absent ou « lu, non confirmé » s'affiche « non vérifiable » avec sa raison, jamais avec une valeur ;
c) la page s'ouvre par double-clic, sans serveur ni ressource externe, pèse moins de 2 Mo avec ses images et se lit sur 360 px de large ;
d) l'auteur contrôle les 3 rapports à l'écran avant la mise en ligne. »

## Décision D1 (30 décembre 2026)

Fichiers : `scripts/construit_demo.py` écrit `site/donnees.js` et les extraits `site/extraits/` à partir des sorties de Mizan ; `site/index.html` les affiche ; `tests/test_demo.py` vérifie la page. Aucun fichier de `src/` modifié : les sorties de Mizan ne changent pas. Rien sur data/test/.

- a) Aucun chiffre écrit à la main : la page lit `site/donnees.js`, produit par le script. Le test compare les 82 chiffres clés retenus à `eval/verite_terrain_chiffres.csv` : 82/82 égaux. Il vérifie aussi l'unité affichée (milliers de DH sans centimes pour Maroc Telecom, DH avec centimes pour Cimar et LafargeHolcim), les 41 évolutions face à `eval/f3_reference.csv`, les 24 indicateurs face à la référence, les composants face aux chiffres affichés, l'absence de nombre dans le code de la page, et que chaque nombre des parties « Ce qui a été mesuré » et « Ce que Mizan ne sait pas faire » figure dans le document cité en source.
- b) Les 2 chiffres non retenus (chiffre d'affaires N et N-1 de LafargeHolcim, « séparation des montants ambiguë ») s'affichent « non vérifiable » avec leur raison, sans valeur ni montant entouré ; les indicateurs et évolutions qui en dépendent s'affichent « non calculable » avec leur raison.
- c) Ouverture par double-clic, sans serveur ni ressource externe. Poids du dossier `site/` : 331 792 octets (0,33 Mo), 44 fichiers dont 42 extraits. À 360 px de large, mesuré dans un cadre de 360 px (Edge sans interface ne descend pas sous 504 px) : aucun débordement sur les 3 rapports.
- d) L'auteur a contrôlé à l'écran 9 montants, 3 par rapport (montant entouré, année et page) : aucun écart. C'est 9 montants sur les 82 affichés ; les 73 autres ne sont vérifiés que par le test a).
- Tests : 216 réussis.

D1 est validée. GitHub Pages n'est pas activé et le README ne renvoie pas encore vers la page.

### Corrections après relecture (1er janvier 2027)

L'auteur a relu la page commitée (45a969e). Corrections, sans toucher à `src/` : les sorties de Mizan ne changent pas.

1. LafargeHolcim : l'explication du chiffre d'affaires refusé était fausse. Elle reprend maintenant la vraie raison, décrite dans docs/chiffres_cles.md : le tiret placé devant le montant peut vouloir dire « case vide » ou « moins », et Mizan ne tranche pas.
2. Cimar, dettes de financement N-1 : la case vide est entourée. Une case vide n'a pas de montant à situer : elle est placée dans sa colonne d'après le bord droit et la largeur médians des montants lus sur la même page (montants alignés à droite dans les états CGNC). Nouveau test : chaque chiffre retenu a son extrait et son cercle, case vide comprise.
3. Extraits : en-tête entier (titres de colonnes sur plusieurs lignes, numéros de colonnes 1, 2, 3=1+2, 4), une rangée entière au-dessus et en dessous de la ligne lue, cercles non rognés. L'en-tête s'arrête aux rangées qui portent un montant et ignore la colonne des libellés ; un chiffre seul non nul, nu ou entre parenthèses, n'est pas un montant (numéro de colonne ou renvoi de note). Les 42 extraits relus à l'œil.
4. Écarts des calculs : « écart 0 », ou l'écart dans l'unité du rapport. Rapport en milliers (Maroc Telecom) : « écart de 1 millier de DH, dû aux arrondis du rapport », chaque ligne y étant arrondie au millier. Rapport au centime (LafargeHolcim, trésorerie passif N, 0,01 DH) : « dans la tolérance d'arrondi », la cause n'ayant pas été vérifiée.
5. Colonne « Évolution » élargie : plus aucun montant ne dépasse ; aucun débordement à 360 px sur les 3 rapports.
6. En haut : lien « Code du projet » vers le dépôt.

Après le changement des extraits, l'auteur a recontrôlé à l'écran trois points : la case vide de Cimar est entourée, l'écart de Maroc Telecom est bien écrit, le texte de LafargeHolcim est le bon. Les 9 montants de d) n'ont pas été recontrôlés sur les nouveaux extraits ; les chiffres affichés, eux, n'ont pas changé (test a), 82/82).

Poids du dossier `site/` : 457 687 octets (0,46 Mo), 44 fichiers, sous les 2 Mo du critère c). Tests : 217 réussis.

La page reste locale, par choix : GitHub Pages n'est pas activé, aucun workflow de publication, aucun lien vers une page en ligne. Le lien LinkedIn est retiré de la ligne « Auteur » du README.
