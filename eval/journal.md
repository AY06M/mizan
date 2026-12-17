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
