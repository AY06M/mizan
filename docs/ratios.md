# Indicateurs et variations (étape F3)

Code : [`src/mizan/ratios.py`](../src/mizan/ratios.py), option `--ratios fichier.csv` de `mizan analyse`, désactivée par défaut. Les indicateurs sont calculés depuis les chiffres clés retenus (étape F2, [chiffres_cles.md](chiffres_cles.md)) et le résultat net du CPC déjà confirmé. Sans l'option, aucune sortie ne change.

**Statut : validé sur le développement, pas encore testé sur le jeu scellé.**

## Formules

Pour l'exercice N et l'exercice N-1 :

| Indicateur | Formule | Unité |
|---|---|---|
| Marge d'exploitation | résultat d'exploitation (III) / chiffre d'affaires | fraction |
| Marge nette | résultat net / chiffre d'affaires | fraction |
| Dettes de financement / capitaux propres | DF / CP | fraction |
| Trésorerie nette | trésorerie actif − trésorerie passif | dirhams |
| Créances clients en jours de CA | clients et comptes rattachés / CA × 360 | jours |

Et la variation de N-1 à N de chacun des 14 chiffres clés : relative (fraction) si N et N-1 sont strictement positifs, sinon en montant (dirhams). Le montant en dirhams est toujours donné.

- **Résultat net.** C'est le résultat net du CPC, chiffre principal confirmé par le contrôle « résultat net bilan = CPC » de l'exercice ; sans ce contrôle OK, la marge nette n'est pas calculable. La référence de mesure utilise XI − XII (le modèle impose XIII = XI − XII).
- **« Dettes de financement / capitaux propres », pas « endettement ».** Le rapport ne mesure que les dettes de financement. Maroc Telecom 2020 : 0,05 %, alors que sa trésorerie passif (crédits de trésorerie, hors dettes de financement) atteint 11,05 milliards de DH. Le mot « endettement » ferait croire à une société sans dette.
- **Créances clients en jours de CA, pas « délai de paiement ».** Les créances sont en général TTC et nettes de provisions, le CA est hors taxes : le rapport n'est pas un délai de paiement des clients.
- **Unités.** Les calculs se font en dirhams (valeur de la page × facteur de l'unité) : Maroc Telecom publie en milliers. Les composants sont affichés avec leur valeur dans l'unité de la page.

## Règles

- Composant absent ou « lu, non confirmé » : non calculable, avec la raison.
- Dénominateur vide, nul ou négatif : non calculable.
- Cellule vide ailleurs : compte pour zéro, avec la mention.
- Chiffres de deux états (trésorerie nette : actif et passif ; créances en jours : actif et CPC) : seulement si le contrôle principal qui les relie est OK pour l'exercice, ce qui garantit la même unité.
- Force = la plus faible des chiffres clés composants ; le résultat net du CPC, confirmé par le contrôle bilan = CPC, ne l'abaisse pas. Chaque composant est donné avec sa page, sa valeur et sa force.
- Aucun seuil, aucun jugement (« bon », « anormal ») : Mizan donne le chiffre et d'où il vient.

Colonnes du CSV (séparateur `;`) : fichier, société, année, type (indicateur ou variation), indicateur, exercice, statut (calculé ou non calculable), valeur, unité, montant en dirhams (variations), force, formule, composants, mention.

## Mesure sur le développement (décembre 2026)

Critère et référence commités avant le code (`eval/journal.md`, commit 5a759bf). La référence, [`scripts/reference_ratios.py`](../scripts/reference_ratios.py), calcule les valeurs attendues depuis la vérité terrain des chiffres clés (8 rapports), sans importer Mizan : [`eval/f3_reference.csv`](../eval/f3_reference.csv). Ses totaux de contrôle, calculés à part par un autre programme avec l'aide d'un assistant IA, concordent. Tolérances : 0,00001 pour les fractions (0,001 point), 0,001 jour, 0,01 DH, sur les valeurs non arrondies. Mesure : [`scripts/eval_ratios.py`](../scripts/eval_ratios.py).

| 8 rapports de la vérité terrain | Rendus | Justes | Faux |
|---|---|---|---|
| Indicateurs | 74/80 | 74 | 0 |
| Variations | 111/112 | 111 | 0 |

- Seuls manquent les indicateurs qui dépendent du chiffre d'affaires de LafargeHolcim, absent (« séparation des montants ambiguë ») : marges et créances en jours, N et N-1, et la variation du CA.
- Écart maximal à la référence : 5·10⁻⁸ sur les fractions (marge nette de Maroc Telecom, arrondi au millier du résultat net), 4·10⁻⁷ jour, 10⁻⁷ DH.
- Force des 185 valeurs rendues : 105 forte, 13 moyenne, 67 faible. Marges et créances en jours sont souvent faibles : le chiffre d'affaires ne repose que sur le calcul de détail CA = ventes de marchandises + ventes de biens et services.
- **10 indicateurs recalculés par l'auteur à partir des pages des rapports, 10/10 ; les cases à lire avaient été repérées par un assistant IA.** Indicateurs tirés au hasard (graine 20261227) parmi les 74 rendus ([`eval/f3_fiche.csv`](../eval/f3_fiche.csv)), comparés à Mizan et à la référence dans les tolérances du critère. L'auteur n'avait pas les résultats sous les yeux, mais la référence avait été affichée avant et deux des réponses (n° 3 et 9) avaient été citées.
- Sans `--ratios`, les sorties du dev (CSV principal, JSON complet, terminal) sont identiques.

**Couverture des 20 autres rapports du dev**, publiée sans seuil (elle découle de l'extraction des chiffres clés, déjà testée) :

| Indicateur | Calculés |
|---|---|
| Marge d'exploitation | 10/40 |
| Marge nette | 10/40 |
| Dettes de financement / capitaux propres | 16/40 |
| Trésorerie nette | 12/40 |
| Créances clients en jours de CA | 10/40 |
| Variations (14 chiffres) | 105/280 |

Les non-calculs viennent tous de composants absents.

## Limites

- Comptes sociaux seulement, au format CGNC ; pas de comptes consolidés.
- Exercice supposé de 12 mois : les créances en jours et les variations ne sont pas corrigées pour un exercice plus court ou plus long.
- Créances clients en général TTC et nettes de provisions, face à un CA hors taxes : le nombre de jours n'est pas un délai de paiement.
- Les indicateurs n'existent que là où les chiffres clés sont retenus : rapports avec texte, états ancrés par un total confirmé.
- Délai fournisseurs : pas encore calculé ; il faut d'abord extraire les achats (voir [cadrage.md](cadrage.md)).
