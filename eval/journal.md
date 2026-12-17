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
