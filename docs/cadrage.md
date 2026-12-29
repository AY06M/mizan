# Cadrage du projet

Ce document reprend le cadrage de Mizan : le problème, ce qui existe déjà, l'angle choisi, les données, et ce qui est prévu. Ce qui est au présent existe dans le code (v0.8.0). Ce qui n'existe pas encore est dans les parties « Prévu ».

## Le problème

Les sociétés cotées publient chaque année un rapport financier annuel sur le site de l'AMMC. Ce sont des PDF de 27 à 248 pages dans les jeux de Mizan, qui mêlent le rapport de gestion, le rapport ESG, les états financiers sociaux et consolidés, et les rapports des commissaires aux comptes.

Les chiffres sont publics, mais enfermés dans ces PDF :
- un analyste ou un auditeur doit retrouver les bonnes pages et recopier les montants à la main ;
- les mises en page changent d'une société à l'autre, et parfois d'une année à l'autre ;
- les bases de données structurées sur les entreprises marocaines existent, mais elles sont payantes.

## L'idée

Les égalités comptables du CGNC servent de juge. Quand une extraction ne les respecte pas, le pipeline relit la page avec une autre méthode (positions des mots, puis image de la page). S'il ne peut toujours pas vérifier, il le dit au lieu de deviner. C'est un pipeline à règles fixes, pas un système qui décide seul de sa stratégie.

## Ce qui existe déjà

| Outil | Ce qu'il fait | Différence avec Mizan |
|---|---|---|
| [DataSnipper](https://www.g2.com/products/datasnipper) | Complément Excel utilisé par les Big Four pour extraire des données de PDF et les relier à leur source | Commercial, générique, centré sur Excel |
| [MindBridge](https://mindbridge.ai/products/ai-auditor) | Détection d'anomalies sur les écritures comptables d'une entreprise | Travaille sur la comptabilité interne, pas sur les rapports publiés |
| Deloitte Omnia | Plateforme d'audit de Deloitte | Outil interne |
| [Inforisk](https://lematin.ma/economie/data-ia-inforisk-tiers-de-confiance-de-la-decision-economique/350657) | Base commerciale de bilans d'entreprises marocaines | Données payantes, sans contrôles visibles |
| [Docling](https://research.ibm.com/blog/docling-generative-AI) (IBM, licence MIT) | Conversion de documents complexes en données exploitables | Brique de lecture envisagée, non utilisée à ce jour |
| Recherche ([Infinity-Parser2](https://arxiv.org/pdf/2607.07836), [documents budgétaires indiens](https://arxiv.org/abs/2511.10659)) | Extraction d'états financiers par LLM avec validation par les totaux | Approche dont Mizan s'inspire |

## L'angle de Mizan

1. **Les comptes marocains.** Format CGNC, rapports en français, plusieurs façons d'écrire les nombres, actif et passif parfois côte à côte, PDF parfois compressés ou scannés.
2. **Des contrôles comptables explicites**, qui rendent chaque extraction vérifiable.
3. **Une évaluation chiffrée et reproductible**, avec un jeu de test scellé et des échecs publiés (voir [evaluation.md](evaluation.md)).
4. **Prévu :** les règles locales, à savoir le rapport ESG exigé par l'AMMC (circulaire n° 03/19) et le quota de femmes administratrices.
5. **Prévu :** un jeu de données ouvert de chiffres extraits, publié avec le code.

## Les données

- **Source :** la [liste des états financiers des émetteurs](https://www.ammc.ma/fr/liste-etats-financiers-emetteurs) sur le site de l'AMMC. Ce sont des documents publics.
- **Périmètre :** les **comptes sociaux** (format CGNC) de **sociétés non financières**. Les banques, assurances et sociétés de financement sont exclues, car leur plan comptable est différent.
- **Les PDF ne sont pas redistribués** dans ce dépôt. Le fichier `data/sources.csv` donne, pour chaque rapport, la société, l'année, le nom du fichier, le type de comptes et le jeu (dev ou test). Sa colonne `url_ammc` est vide : les rapports se retrouvent à partir de la page de liste de l'AMMC.
- **Jeux :** 28 rapports de développement (`data/raw/`) et 28 rapports de test (`data/test/`, scellé).
- **Échantillon initial (10 rapports) :** CTM 2024 et 2025, Jet Contractors 2024 et 2025, Cosumar 2025, Label'Vie 2025, LafargeHolcim Maroc 2025, Lesieur Cristal 2025, Marsa Maroc 2025, Sothema 2025.

## Les contrôles comptables

Existants :

| Contrôle | Ce qu'il vérifie |
|---|---|
| Actif = passif | Le total général de l'actif net égale celui du passif |
| Résultat net | Le résultat du CPC égale celui inscrit au passif du bilan |
| Actif N-1 = passif N-1 | La colonne « exercice précédent » du bilan est équilibrée elle aussi |
| Résultat net N-1 | La colonne « exercice précédent » du CPC égale le résultat N-1 du bilan |
| Colonnes du CPC | Opérations de l'exercice + exercices précédents = total de l'exercice, sur la ligne du résultat net |
| Continuité entre années | La colonne « exercice précédent » du rapport N égale les chiffres du rapport N-1 (total du bilan, résultat net) |
| Confirmation des chiffres lus par OCR | Brut − amortissements = net sur la ligne du total de l'actif ; résultat avant impôts − impôts = résultat net au CPC |
| Confirmation des chiffres clés | Égalités du modèle (III = I − II, TOTAL GÉNÉRAL = I + II + III…) et sommes de blocs ; un chiffre clé n'est retenu que si un calcul tient (voir [chiffres_cles.md](chiffres_cles.md)) |

Prévus :
- brut − amortissements = net pour chaque ligne de l'actif ;
- sous-totaux : la somme des lignes égale chaque sous-total (I, II, III…).

Quand deux lectures d'un même chiffre sont possibles (texte rapide ou relecture par positions), les contrôles servent aussi à choisir entre elles, ce qui réduit un peu leur valeur de preuve. Le risque reste faible, car une égalité exacte au dirham près entre deux chiffres faux est très improbable. La méthode de lecture et la règle appliquée sont enregistrées pour chaque chiffre.

## Chiffres extraits

Existants : total de l'actif, total du passif, résultat net du bilan, résultat net du CPC, pour l'exercice et l'exercice précédent ; colonnes (1), (2), (3) du résultat net au CPC.

Chiffres clés (v0.8, option `--chiffres-cles`, rapports avec texte), pour l'exercice et l'exercice précédent :
- **Bilan :** capitaux propres, dettes de financement, stocks, clients et comptes rattachés, fournisseurs et comptes rattachés, trésorerie actif, trésorerie passif.
- **CPC :** chiffre d'affaires, résultat d'exploitation, résultat financier, résultat courant, résultat non courant, résultat avant impôts, impôts sur les résultats.

Prévus : immobilisations nettes ; chiffres clés des pages lues par l'image.

## Prévu : analyse

- **Ratios (étape F3, validée sur le développement, option `--ratios`, voir [ratios.md](ratios.md)) :** marge d'exploitation, marge nette, dettes de financement / capitaux propres, trésorerie nette, créances clients en jours de CA (pas un « délai de paiement » : les créances sont en général TTC et nettes de provisions, le CA est hors taxes), et variation de N-1 à N des 14 chiffres clés.
- **Étape suivante : délai fournisseurs.** Il faut d'abord extraire les achats (achats revendus de marchandises, achats consommés de matières et fournitures) : les dettes fournisseurs se rapportent aux achats, pas au chiffre d'affaires.
- **Variations atypiques :** règles simples (par exemple, des créances clients qui augmentent bien plus vite que le chiffre d'affaires), puis Isolation Forest sur l'ensemble des sociétés.
- **ESG :** vérifier dans le rapport ESG la part de femmes au conseil d'administration, par rapport au [quota de 30 % fixé par la loi sur les SA](https://fnh.ma/article/actualite-financiere-maroc/pratiques-esg).
- **Note pour l'auditeur**, avec renvoi aux pages, et validation humaine.

Mizan devra **signaler**, pas conclure. Une variation atypique est une question à poser, jamais une accusation.

## Prévu : comparaison de trois approches

| Approche | Description |
|---|---|
| A. Règles | pdfplumber (ou Docling), puis expressions régulières |
| B. LLM seul | La page est envoyée à un LLM, qui renvoie directement les chiffres en JSON |
| C. Mizan | Repérage des pages, extraction, contrôles comptables, relectures, lecture de l'image en secours |

Métriques prévues : justesse par champ (au dirham près), part des rapports qui passent tous les contrôles comptables, justesse du repérage des pages, temps et coût par rapport.

## Architecture technique

Existante :
- **Langage :** Python (3.11 ou plus récent).
- **Lecture des PDF :** pypdfium2 (texte et rendu des pages), pdfplumber (positions des mots).
- **Repérage des pages :** classifieur TF-IDF et régression logistique (scikit-learn), modèle versionné dans `models/` et vérifié par son empreinte SHA-256 ; règles en option.
- **Lecture par l'image (option `[ocr]`) :** docTR 1.2.0 sur CPU (torch).
- **Second lecteur d'images (option `--second-lecteur qwen`, expérimental, v0.7) :** Qwen3-VL 8B en local, via Ollama (les données ne sortent pas de la machine).
- **Sorties :** terminal, CSV, JSON.

```
mizan/
├── data/
│   ├── raw/               # jeu de développement, PDF non versionnés
│   ├── test/              # jeu de test scellé, PDF non versionnés
│   └── sources.csv        # société, année, fichier, type de comptes, jeu
├── docs/                  # cadrage et historique de l'évaluation
├── eval/                  # résultats d'analyse, vérité terrain, journal
├── models/                # classifieur de pages (joblib)
├── scripts/               # entraînement du classifieur, mesures
├── src/mizan/
│   ├── amounts.py         # lecture des montants (espaces, points, négatifs)
│   ├── pdftext.py         # lecture du texte des PDF (pypdfium2, pdfplumber)
│   ├── locate.py          # repérage des pages par règles
│   ├── pages_features.py  # variables de chaque page pour le classifieur
│   ├── page_classifier.py # classifieur de pages (TF-IDF, régression logistique)
│   ├── extract.py         # extraction des totaux et du résultat net
│   ├── units.py           # unité des états (dirhams, milliers, millions)
│   ├── positions.py       # relecture des montants d'après la position des mots
│   ├── ocr.py             # lecture par l'image (docTR), cache disque
│   ├── second_lecteur.py  # second lecteur d'images (Qwen3-VL via Ollama, option)
│   ├── checks.py          # contrôles comptables, confirmation des chiffres OCR
│   ├── chiffres_cles.py   # 14 chiffres clés, confirmés par un calcul (option --chiffres-cles)
│   ├── pipeline.py        # analyse d'un rapport, relectures
│   └── cli.py             # ligne de commande « mizan »
├── tests/                 # tests automatiques (pytest)
└── pyproject.toml
```

Prévue, non utilisée à ce jour : LLM local pour l'extraction (approche B de la comparaison), Pydantic, DuckDB, API FastAPI, Docker, démo Streamlit.

## Feuille de route détaillée

- [x] Test de faisabilité sur 10 rapports
- [x] v0.1 : extraction des totaux du bilan et du résultat net, contrôles comptables, tests automatiques
- [x] v0.2 à v0.4 : jeu de test scellé, unités, contrôles N-1, relecture par positions, recherche d'ambiguïté
- [x] v0.5 : classifieur de pages, mode par défaut
- [x] v0.6 : lecture par l'image (docTR), confirmation des chiffres OCR par un calcul
- [x] E3 : comparaison de trois lecteurs d'images (docTR, Granite-Docling, Qwen3-VL)
- [x] v0.7 : second lecteur Qwen en option (expérimental)
- [ ] Comparaison des approches (règles, LLM seul, Mizan) sur les mêmes rapports
- [x] v0.8 : 14 chiffres clés confirmés par un calcul
- [ ] Contrôle des sous-totaux
- [x] Ratios et variations (F3, validés sur le dev)
- [ ] Délai fournisseurs, variations atypiques, contrôle ESG
- [ ] Publication du jeu de données
- [ ] API, Docker, démo

## Principes

- **Traçabilité :** chaque chiffre renvoie à sa page dans le rapport source.
- **Humain dans la boucle :** Mizan est un outil d'aide à l'analyse, pas un avis d'audit ni un conseil en investissement.
- **Honnêteté des résultats :** les échecs sont mesurés et publiés, pas cachés.
- **Données publiques uniquement.**
