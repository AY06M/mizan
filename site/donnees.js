// Produit par scripts/construit_demo.py : ne pas modifier à la main.
window.MIZAN_DEMO = {
 "source": "Produit par scripts/construit_demo.py à partir de l'analyse de Mizan ; ne pas modifier à la main.",
 "depot": "https://github.com/AY06M/mizan",
 "ordre_indicateurs": [
  "marge d'exploitation",
  "marge nette",
  "dettes de financement / capitaux propres",
  "trésorerie nette",
  "créances clients en jours de CA"
 ],
 "rapports": [
  {
   "fichier": "Cimar_RFA_2025.pdf",
   "cas": "tout confirmé",
   "preuve": {
    "code": "CA",
    "exercice": "N"
   },
   "affichage": {
    "diviseur": 1.0,
    "decimales": 2,
    "unite": "dirhams"
   },
   "societe": "Cimar",
   "annee": 2025,
   "rapport": "rapport financier annuel",
   "nb_pages": 80,
   "unite": "dirhams",
   "controles": [
    {
     "nom": "actif = passif",
     "statut": "ok",
     "detail": "actif 7 888 813 493.81 / passif 7 888 813 493.81",
     "gauche": {
      "libelle": "Total de l'actif",
      "valeur_dh": 7888813493.81,
      "page": 46
     },
     "droite": {
      "libelle": "Total du passif",
      "valeur_dh": 7888813493.81,
      "page": 46
     }
    },
    {
     "nom": "résultat net bilan = CPC",
     "statut": "ok",
     "detail": "bilan 1 242 674 880.15 / CPC 1 242 674 880.15",
     "gauche": {
      "libelle": "Résultat net au bilan",
      "valeur_dh": 1242674880.15,
      "page": 46
     },
     "droite": {
      "libelle": "Résultat net au CPC",
      "valeur_dh": 1242674880.15,
      "page": 47
     }
    }
   ],
   "chiffres": [
    {
     "code": "CA",
     "libelle": "Chiffre d'affaires",
     "etat": "cpc",
     "page": 47,
     "ligne_lue": "Chiffre d'affaires 4140705374.65 4140705374.65 3902740243.80",
     "N": {
      "statut": "retenu",
      "force": "faible",
      "valeur_dh": 4140705374.65,
      "vide": false,
      "calcul": "CA = ventes de marchandises + ventes de biens et services : écart 0,00"
     },
     "N-1": {
      "statut": "retenu",
      "force": "faible",
      "valeur_dh": 3902740243.8,
      "vide": false,
      "calcul": "CA = ventes de marchandises + ventes de biens et services : écart 0,00"
     },
     "extrait": {
      "fichier": "extraits/cimar_rfa_2025_ca.png",
      "largeur": 1010,
      "hauteur": 135,
      "entete": true,
      "N": {
       "x": 0.684,
       "l": 0.0915,
       "y": 0.762,
       "h": 0.1264,
       "vide": false
      },
      "N-1": {
       "x": 0.8334,
       "l": 0.0915,
       "y": 0.762,
       "h": 0.1264,
       "vide": false
      },
      "ligne": {
       "x": 0.003,
       "l": 0.994,
       "y": 0.762,
       "h": 0.1264
      }
     },
     "evolution": {
      "statut": "calculé",
      "valeur": 0.060973858362220704,
      "unite": "fraction",
      "montant_dh": 237965130.8499999,
      "mention": ""
     }
    },
    {
     "code": "III",
     "libelle": "Résultat d'exploitation",
     "etat": "cpc",
     "page": 47,
     "ligne_lue": "RÉSULTAT D'EXPLOITATION (I-II) 1538155722.56 -3285004.78 1534870717.78 1381203808.28",
     "N": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": 1534870717.78,
      "vide": false,
      "calcul": "III = I − II : écart 0,00; VII = III + VI : écart 0,00"
     },
     "N-1": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": 1381203808.28,
      "vide": false,
      "calcul": "III = I − II : écart 0,00; VII = III + VI : écart 0,00"
     },
     "extrait": {
      "fichier": "extraits/cimar_rfa_2025_iii.png",
      "largeur": 1010,
      "hauteur": 144,
      "entete": true,
      "N": {
       "x": 0.684,
       "l": 0.0915,
       "y": 0.7513,
       "h": 0.1228,
       "vide": false
      },
      "N-1": {
       "x": 0.8334,
       "l": 0.0915,
       "y": 0.7513,
       "h": 0.1228,
       "vide": false
      },
      "ligne": {
       "x": 0.003,
       "l": 0.994,
       "y": 0.7513,
       "h": 0.1228
      }
     },
     "evolution": {
      "statut": "calculé",
      "valeur": 0.11125578178890191,
      "unite": "fraction",
      "montant_dh": 153666909.5,
      "mention": ""
     }
    },
    {
     "code": "VI",
     "libelle": "Résultat financier",
     "etat": "cpc",
     "page": 47,
     "ligne_lue": "VI RÉSULTAT FINANCIER (IV-V) 188897935.81 188897935.81 170964901.90",
     "N": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": 188897935.81,
      "vide": false,
      "calcul": "VI = IV − V : écart 0,00; VII = III + VI : écart 0,00"
     },
     "N-1": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": 170964901.9,
      "vide": false,
      "calcul": "VI = IV − V : écart 0,00; VII = III + VI : écart 0,00"
     },
     "extrait": {
      "fichier": "extraits/cimar_rfa_2025_vi.png",
      "largeur": 1029,
      "hauteur": 174,
      "entete": true,
      "N": {
       "x": 0.6929,
       "l": 0.0874,
       "y": 0.7024,
       "h": 0.1033,
       "vide": false
      },
      "N-1": {
       "x": 0.8395,
       "l": 0.0874,
       "y": 0.7024,
       "h": 0.1033,
       "vide": false
      },
      "ligne": {
       "x": 0.003,
       "l": 0.994,
       "y": 0.7024,
       "h": 0.1033
      }
     },
     "evolution": {
      "statut": "calculé",
      "valeur": 0.10489307285122945,
      "unite": "fraction",
      "montant_dh": 17933033.909999996,
      "mention": ""
     }
    },
    {
     "code": "VII",
     "libelle": "Résultat courant",
     "etat": "cpc",
     "page": 47,
     "ligne_lue": "VII RÉSULTAT COURANT (III+VI) 1727053658.37 -3285004.78 1723768653.59 1552168710.18",
     "N": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": 1723768653.59,
      "vide": false,
      "calcul": "VII = III + VI : écart 0,00; XI = VII + X : écart 0,00"
     },
     "N-1": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": 1552168710.18,
      "vide": false,
      "calcul": "VII = III + VI : écart 0,00; XI = VII + X : écart 0,00"
     },
     "extrait": {
      "fichier": "extraits/cimar_rfa_2025_vii.png",
      "largeur": 1031,
      "hauteur": 142,
      "entete": true,
      "N": {
       "x": 0.6842,
       "l": 0.0958,
       "y": 0.8524,
       "h": 0.1266,
       "vide": false
      },
      "N-1": {
       "x": 0.8304,
       "l": 0.0958,
       "y": 0.8524,
       "h": 0.1266,
       "vide": false
      },
      "ligne": {
       "x": 0.003,
       "l": 0.994,
       "y": 0.8524,
       "h": 0.1266
      }
     },
     "evolution": {
      "statut": "calculé",
      "valeur": 0.11055495596873613,
      "unite": "fraction",
      "montant_dh": 171599943.40999985,
      "mention": ""
     }
    },
    {
     "code": "X",
     "libelle": "Résultat non courant",
     "etat": "cpc",
     "page": 47,
     "ligne_lue": "X RÉSULTAT NON COURANT (VIII-IX) 69687028.57 277782.99 69964811.56 -144326953.60",
     "N": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": 69964811.56,
      "vide": false,
      "calcul": "X = VIII − IX : écart 0,00; XI = VII + X : écart 0,00"
     },
     "N-1": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": -144326953.6,
      "vide": false,
      "calcul": "X = VIII − IX : écart 0,00; XI = VII + X : écart 0,00"
     },
     "extrait": {
      "fichier": "extraits/cimar_rfa_2025_x.png",
      "largeur": 997,
      "hauteur": 202,
      "entete": true,
      "N": {
       "x": 0.7365,
       "l": 0.089,
       "y": 0.7439,
       "h": 0.0944,
       "vide": false
      },
      "N-1": {
       "x": 0.8583,
       "l": 0.0956,
       "y": 0.7439,
       "h": 0.0944,
       "vide": false
      },
      "ligne": {
       "x": 0.003,
       "l": 0.994,
       "y": 0.7439,
       "h": 0.0944
      }
     },
     "evolution": {
      "statut": "calculé",
      "valeur": 214291765.16,
      "unite": "dirhams",
      "montant_dh": 214291765.16,
      "mention": ""
     }
    },
    {
     "code": "XI",
     "libelle": "Résultat avant impôts",
     "etat": "cpc",
     "page": 47,
     "ligne_lue": "XI RÉSULTAT AVANT IMPÔTS (VII+X) 1796740686.94 -3007221.79 1793733465.15 1407841756.58",
     "N": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": 1793733465.15,
      "vide": false,
      "calcul": "XI = VII + X : écart 0,00; XIII = XI − XII : écart 0,00"
     },
     "N-1": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": 1407841756.58,
      "vide": false,
      "calcul": "XI = VII + X : écart 0,00; XIII = XI − XII : écart 0,00"
     },
     "extrait": {
      "fichier": "extraits/cimar_rfa_2025_xi.png",
      "largeur": 998,
      "hauteur": 198,
      "entete": true,
      "N": {
       "x": 0.7208,
       "l": 0.105,
       "y": 0.7401,
       "h": 0.0963,
       "vide": false
      },
      "N-1": {
       "x": 0.849,
       "l": 0.105,
       "y": 0.7401,
       "h": 0.0963,
       "vide": false
      },
      "ligne": {
       "x": 0.003,
       "l": 0.994,
       "y": 0.7401,
       "h": 0.0963
      }
     },
     "evolution": {
      "statut": "calculé",
      "valeur": 0.2741016216960546,
      "unite": "fraction",
      "montant_dh": 385891708.5700002,
      "mention": ""
     }
    },
    {
     "code": "XII",
     "libelle": "Impôts sur les résultats",
     "etat": "cpc",
     "page": 47,
     "ligne_lue": "XII IMPÔTS SUR LES RÉSULTATS 551058585.00 551058585.00 508349690.00",
     "N": {
      "statut": "retenu",
      "force": "moyenne",
      "valeur_dh": 551058585.0,
      "vide": false,
      "calcul": "XIII = XI − XII : écart 0,00"
     },
     "N-1": {
      "statut": "retenu",
      "force": "moyenne",
      "valeur_dh": 508349690.0,
      "vide": false,
      "calcul": "XIII = XI − XII : écart 0,00"
     },
     "extrait": {
      "fichier": "extraits/cimar_rfa_2025_xii.png",
      "largeur": 999,
      "hauteur": 199,
      "entete": true,
      "N": {
       "x": 0.7308,
       "l": 0.0954,
       "y": 0.7363,
       "h": 0.0958,
       "vide": false
      },
      "N-1": {
       "x": 0.8589,
       "l": 0.0954,
       "y": 0.7363,
       "h": 0.0958,
       "vide": false
      },
      "ligne": {
       "x": 0.003,
       "l": 0.994,
       "y": 0.7363,
       "h": 0.0958
      }
     },
     "evolution": {
      "statut": "calculé",
      "valeur": 0.08401479501246474,
      "unite": "fraction",
      "montant_dh": 42708895.0,
      "mention": ""
     }
    },
    {
     "code": "CP",
     "libelle": "Capitaux propres",
     "etat": "passif",
     "page": 46,
     "ligne_lue": "CAPITAUX PROPRES 3574353640.71 3197839000.56",
     "N": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": 3574353640.71,
      "vide": false,
      "calcul": "TOTAL I passif = A + B + C + D + E : écart 0,00; Capitaux propres (A) = somme de ses 7 lignes : écart 0,00"
     },
     "N-1": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": 3197839000.56,
      "vide": false,
      "calcul": "TOTAL I passif = A + B + C + D + E : écart 0,00; Capitaux propres (A) = somme de ses 7 lignes : écart 0,00"
     },
     "extrait": {
      "fichier": "extraits/cimar_rfa_2025_cp.png",
      "largeur": 983,
      "hauteur": 116,
      "entete": true,
      "N": {
       "x": 0.5906,
       "l": 0.1088,
       "y": 0.6747,
       "h": 0.162,
       "vide": false
      },
      "N-1": {
       "x": 0.8437,
       "l": 0.1088,
       "y": 0.6747,
       "h": 0.162,
       "vide": false
      },
      "ligne": {
       "x": 0.003,
       "l": 0.994,
       "y": 0.6747,
       "h": 0.162
      }
     },
     "evolution": {
      "statut": "calculé",
      "valeur": 0.11774033654729507,
      "unite": "fraction",
      "montant_dh": 376514640.1500001,
      "mention": ""
     }
    },
    {
     "code": "DF",
     "libelle": "Dettes de financement",
     "etat": "passif",
     "page": 46,
     "ligne_lue": "Dettes de financement (C) 2368676504.00",
     "N": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": 2368676504.0,
      "vide": false,
      "calcul": "TOTAL I passif = A + B + C + D + E : écart 0,00; Dettes de financement (C) = somme de ses 2 lignes : écart 0,00"
     },
     "N-1": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": null,
      "vide": true,
      "calcul": "TOTAL I passif = A + B + C + D + E : écart 0,00; Dettes de financement (C) = somme de ses 2 lignes : écart 0,00"
     },
     "extrait": {
      "fichier": "extraits/cimar_rfa_2025_df.png",
      "largeur": 983,
      "hauteur": 94,
      "entete": true,
      "N": {
       "x": 0.5906,
       "l": 0.1088,
       "y": 0.6012,
       "h": 0.1999,
       "vide": false
      },
      "N-1": {
       "x": 0.8538,
       "l": 0.0987,
       "y": 0.6012,
       "h": 0.1999,
       "vide": true
      },
      "ligne": {
       "x": 0.003,
       "l": 0.994,
       "y": 0.6012,
       "h": 0.1999
      }
     },
     "evolution": {
      "statut": "calculé",
      "valeur": 2368676504.0,
      "unite": "dirhams",
      "montant_dh": 2368676504.0,
      "mention": "DF N-1 cellule vide, compte pour zéro"
     }
    },
    {
     "code": "STK",
     "libelle": "Stocks",
     "etat": "actif",
     "page": 46,
     "ligne_lue": "Stocks→[F] 689734638.01 91306271.32 598428366.69 616077077.98",
     "N": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": 598428366.69,
      "vide": false,
      "calcul": "TOTAL II actif = F + G + H + I : écart 0,00; Stocks (F) = somme de ses 4 lignes : écart 0,00; Stocks : brut − amortissements et provisions = net : écart 0,00"
     },
     "N-1": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": 616077077.98,
      "vide": false,
      "calcul": "TOTAL II actif = F + G + H + I : écart 0,00; Stocks (F) = somme de ses 4 lignes : écart 0,00"
     },
     "extrait": {
      "fichier": "extraits/cimar_rfa_2025_stk.png",
      "largeur": 1003,
      "hauteur": 169,
      "entete": true,
      "N": {
       "x": 0.6772,
       "l": 0.0828,
       "y": 0.7638,
       "h": 0.1029,
       "vide": false
      },
      "N-1": {
       "x": 0.8409,
       "l": 0.0828,
       "y": 0.7638,
       "h": 0.1029,
       "vide": false
      },
      "ligne": {
       "x": 0.003,
       "l": 0.994,
       "y": 0.7638,
       "h": 0.1029
      }
     },
     "evolution": {
      "statut": "calculé",
      "valeur": -0.028646920849363103,
      "unite": "fraction",
      "montant_dh": -17648711.28999996,
      "mention": ""
     }
    },
    {
     "code": "CLI",
     "libelle": "Clients et comptes rattachés",
     "etat": "actif",
     "page": 46,
     "ligne_lue": "Clients et comptes rattachés 904832496.42 74123722.34 830708774.08 759140581.71",
     "N": {
      "statut": "retenu",
      "force": "moyenne",
      "valeur_dh": 830708774.08,
      "vide": false,
      "calcul": "Créances de l'actif circulant (G) = somme de ses 7 lignes : écart 0,00; Clients et comptes rattachés : brut − amortissements et provisions = net : écart 0,00"
     },
     "N-1": {
      "statut": "retenu",
      "force": "faible",
      "valeur_dh": 759140581.71,
      "vide": false,
      "calcul": "Créances de l'actif circulant (G) = somme de ses 7 lignes : écart 0,00"
     },
     "extrait": {
      "fichier": "extraits/cimar_rfa_2025_cli.png",
      "largeur": 1003,
      "hauteur": 162,
      "entete": true,
      "N": {
       "x": 0.6776,
       "l": 0.0824,
       "y": 0.7475,
       "h": 0.1055,
       "vide": false
      },
      "N-1": {
       "x": 0.8413,
       "l": 0.0824,
       "y": 0.7475,
       "h": 0.1055,
       "vide": false
      },
      "ligne": {
       "x": 0.003,
       "l": 0.994,
       "y": 0.7475,
       "h": 0.1055
      }
     },
     "evolution": {
      "statut": "calculé",
      "valeur": 0.0942752819363039,
      "unite": "fraction",
      "montant_dh": 71568192.37,
      "mention": ""
     }
    },
    {
     "code": "FRN",
     "libelle": "Fournisseurs et comptes rattachés",
     "etat": "passif",
     "page": 46,
     "ligne_lue": "Fournisseurs et comptes rattachés 892416802.84 691385008.24",
     "N": {
      "statut": "retenu",
      "force": "faible",
      "valeur_dh": 892416802.84,
      "vide": false,
      "calcul": "Dettes du passif circulant (F) = somme de ses 8 lignes : écart 0,00"
     },
     "N-1": {
      "statut": "retenu",
      "force": "faible",
      "valeur_dh": 691385008.24,
      "vide": false,
      "calcul": "Dettes du passif circulant (F) = somme de ses 8 lignes : écart 0,00"
     },
     "extrait": {
      "fichier": "extraits/cimar_rfa_2025_frn.png",
      "largeur": 983,
      "hauteur": 132,
      "entete": true,
      "N": {
       "x": 0.6007,
       "l": 0.0987,
       "y": 0.7168,
       "h": 0.1424,
       "vide": false
      },
      "N-1": {
       "x": 0.8538,
       "l": 0.0987,
       "y": 0.7168,
       "h": 0.1424,
       "vide": false
      },
      "ligne": {
       "x": 0.003,
       "l": 0.994,
       "y": 0.7168,
       "h": 0.1424
      }
     },
     "evolution": {
      "statut": "calculé",
      "valeur": 0.29076678291267777,
      "unite": "fraction",
      "montant_dh": 201031794.60000002,
      "mention": ""
     }
    },
    {
     "code": "TRA",
     "libelle": "Trésorerie actif",
     "etat": "actif",
     "page": 46,
     "ligne_lue": "TOTAL III 151603050.37 4238253.75 147364796.62 82043229.39",
     "N": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": 147364796.62,
      "vide": false,
      "calcul": "TOTAL GÉNÉRAL actif = I + II + III : écart 0,00; Trésorerie-actif = somme de ses 3 lignes : écart 0,00; Trésorerie actif : brut − amortissements et provisions = net : écart 0,00"
     },
     "N-1": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": 82043229.39,
      "vide": false,
      "calcul": "TOTAL GÉNÉRAL actif = I + II + III : écart 0,00; Trésorerie-actif = somme de ses 3 lignes : écart 0,00"
     },
     "extrait": {
      "fichier": "extraits/cimar_rfa_2025_tra.png",
      "largeur": 1002,
      "hauteur": 173,
      "entete": true,
      "N": {
       "x": 0.6697,
       "l": 0.0903,
       "y": 0.7289,
       "h": 0.1034,
       "vide": false
      },
      "N-1": {
       "x": 0.8397,
       "l": 0.0842,
       "y": 0.7289,
       "h": 0.1034,
       "vide": false
      },
      "ligne": {
       "x": 0.003,
       "l": 0.994,
       "y": 0.7289,
       "h": 0.1034
      }
     },
     "evolution": {
      "statut": "calculé",
      "valeur": 0.7961847396265688,
      "unite": "fraction",
      "montant_dh": 65321567.230000004,
      "mention": ""
     }
    },
    {
     "code": "TRP",
     "libelle": "Trésorerie passif",
     "etat": "passif",
     "page": 46,
     "ligne_lue": "TOTAL III 208532454.76 186553379.87",
     "N": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": 208532454.76,
      "vide": false,
      "calcul": "TOTAL GÉNÉRAL passif = I + II + III : écart 0,00; Trésorerie-passif = somme de ses 2 lignes : écart 0,00"
     },
     "N-1": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": 186553379.87,
      "vide": false,
      "calcul": "TOTAL GÉNÉRAL passif = I + II + III : écart 0,00; Trésorerie-passif = somme de ses 2 lignes : écart 0,00"
     },
     "extrait": {
      "fichier": "extraits/cimar_rfa_2025_trp.png",
      "largeur": 983,
      "hauteur": 164,
      "entete": true,
      "N": {
       "x": 0.5951,
       "l": 0.1046,
       "y": 0.6252,
       "h": 0.1208,
       "vide": false
      },
      "N-1": {
       "x": 0.8483,
       "l": 0.1046,
       "y": 0.6252,
       "h": 0.1208,
       "vide": false
      },
      "ligne": {
       "x": 0.003,
       "l": 0.994,
       "y": 0.6252,
       "h": 0.1208
      }
     },
     "evolution": {
      "statut": "calculé",
      "valeur": 0.11781654615593744,
      "unite": "fraction",
      "montant_dh": 21979074.889999986,
      "mention": ""
     }
    }
   ],
   "indicateurs": [
    {
     "nom": "marge d'exploitation",
     "exercice": "N",
     "statut": "calculé",
     "valeur": 0.37067856292715284,
     "unite": "fraction",
     "force": "faible",
     "formule": "résultat d'exploitation ÷ chiffre d'affaires",
     "composants": [
      {
       "libelle": "Résultat d'exploitation",
       "statut": "retenu",
       "valeur_dh": 1534870717.78,
       "vide": false,
       "page": 47,
       "force": "forte",
       "raison": null
      },
      {
       "libelle": "Chiffre d'affaires",
       "statut": "retenu",
       "valeur_dh": 4140705374.65,
       "vide": false,
       "page": 47,
       "force": "faible",
       "raison": null
      }
     ],
     "mention": ""
    },
    {
     "nom": "marge nette",
     "exercice": "N",
     "statut": "calculé",
     "valeur": 0.3001118813615275,
     "unite": "fraction",
     "force": "faible",
     "formule": "résultat net ÷ chiffre d'affaires",
     "composants": [
      {
       "libelle": "Résultat net",
       "valeur_dh": 1242674880.15,
       "vide": false,
       "page": 47,
       "force": null,
       "confirme": "contrôle résultat net bilan = CPC"
      },
      {
       "libelle": "Chiffre d'affaires",
       "statut": "retenu",
       "valeur_dh": 4140705374.65,
       "vide": false,
       "page": 47,
       "force": "faible",
       "raison": null
      }
     ],
     "mention": ""
    },
    {
     "nom": "dettes de financement / capitaux propres",
     "exercice": "N",
     "statut": "calculé",
     "valeur": 0.6626866678836771,
     "unite": "fraction",
     "force": "forte",
     "formule": "dettes de financement ÷ capitaux propres",
     "composants": [
      {
       "libelle": "Dettes de financement",
       "statut": "retenu",
       "valeur_dh": 2368676504.0,
       "vide": false,
       "page": 46,
       "force": "forte",
       "raison": null
      },
      {
       "libelle": "Capitaux propres",
       "statut": "retenu",
       "valeur_dh": 3574353640.71,
       "vide": false,
       "page": 46,
       "force": "forte",
       "raison": null
      }
     ],
     "mention": ""
    },
    {
     "nom": "trésorerie nette",
     "exercice": "N",
     "statut": "calculé",
     "valeur": -61167658.139999986,
     "unite": "dirhams",
     "force": "forte",
     "formule": "trésorerie actif − trésorerie passif",
     "composants": [
      {
       "libelle": "Trésorerie actif",
       "statut": "retenu",
       "valeur_dh": 147364796.62,
       "vide": false,
       "page": 46,
       "force": "forte",
       "raison": null
      },
      {
       "libelle": "Trésorerie passif",
       "statut": "retenu",
       "valeur_dh": 208532454.76,
       "vide": false,
       "page": 46,
       "force": "forte",
       "raison": null
      }
     ],
     "mention": ""
    },
    {
     "nom": "créances clients en jours de CA",
     "exercice": "N",
     "statut": "calculé",
     "valeur": 72.22324015122138,
     "unite": "jours",
     "force": "faible",
     "formule": "créances clients ÷ chiffre d'affaires × 360",
     "composants": [
      {
       "libelle": "Clients et comptes rattachés",
       "statut": "retenu",
       "valeur_dh": 830708774.08,
       "vide": false,
       "page": 46,
       "force": "moyenne",
       "raison": null
      },
      {
       "libelle": "Chiffre d'affaires",
       "statut": "retenu",
       "valeur_dh": 4140705374.65,
       "vide": false,
       "page": 47,
       "force": "faible",
       "raison": null
      }
     ],
     "mention": ""
    },
    {
     "nom": "marge d'exploitation",
     "exercice": "N-1",
     "statut": "calculé",
     "valeur": 0.35390615874941156,
     "unite": "fraction",
     "force": "faible",
     "formule": "résultat d'exploitation ÷ chiffre d'affaires",
     "composants": [
      {
       "libelle": "Résultat d'exploitation",
       "statut": "retenu",
       "valeur_dh": 1381203808.28,
       "vide": false,
       "page": 47,
       "force": "forte",
       "raison": null
      },
      {
       "libelle": "Chiffre d'affaires",
       "statut": "retenu",
       "valeur_dh": 3902740243.8,
       "vide": false,
       "page": 47,
       "force": "faible",
       "raison": null
      }
     ],
     "mention": ""
    },
    {
     "nom": "marge nette",
     "exercice": "N-1",
     "statut": "calculé",
     "valeur": 0.23047705211971453,
     "unite": "fraction",
     "force": "faible",
     "formule": "résultat net ÷ chiffre d'affaires",
     "composants": [
      {
       "libelle": "Résultat net",
       "valeur_dh": 899492066.58,
       "vide": false,
       "page": 47,
       "force": null,
       "confirme": "contrôle résultat net bilan = CPC"
      },
      {
       "libelle": "Chiffre d'affaires",
       "statut": "retenu",
       "valeur_dh": 3902740243.8,
       "vide": false,
       "page": 47,
       "force": "faible",
       "raison": null
      }
     ],
     "mention": ""
    },
    {
     "nom": "dettes de financement / capitaux propres",
     "exercice": "N-1",
     "statut": "calculé",
     "valeur": 0.0,
     "unite": "fraction",
     "force": "forte",
     "formule": "dettes de financement ÷ capitaux propres",
     "composants": [
      {
       "libelle": "Dettes de financement",
       "statut": "retenu",
       "valeur_dh": null,
       "vide": true,
       "page": 46,
       "force": "forte",
       "raison": null
      },
      {
       "libelle": "Capitaux propres",
       "statut": "retenu",
       "valeur_dh": 3197839000.56,
       "vide": false,
       "page": 46,
       "force": "forte",
       "raison": null
      }
     ],
     "mention": "DF N-1 cellule vide, compte pour zéro"
    },
    {
     "nom": "trésorerie nette",
     "exercice": "N-1",
     "statut": "calculé",
     "valeur": -104510150.48,
     "unite": "dirhams",
     "force": "forte",
     "formule": "trésorerie actif − trésorerie passif",
     "composants": [
      {
       "libelle": "Trésorerie actif",
       "statut": "retenu",
       "valeur_dh": 82043229.39,
       "vide": false,
       "page": 46,
       "force": "forte",
       "raison": null
      },
      {
       "libelle": "Trésorerie passif",
       "statut": "retenu",
       "valeur_dh": 186553379.87,
       "vide": false,
       "page": 46,
       "force": "forte",
       "raison": null
      }
     ],
     "mention": ""
    },
    {
     "nom": "créances clients en jours de CA",
     "exercice": "N-1",
     "statut": "calculé",
     "valeur": 70.02531358569327,
     "unite": "jours",
     "force": "faible",
     "formule": "créances clients ÷ chiffre d'affaires × 360",
     "composants": [
      {
       "libelle": "Clients et comptes rattachés",
       "statut": "retenu",
       "valeur_dh": 759140581.71,
       "vide": false,
       "page": 46,
       "force": "faible",
       "raison": null
      },
      {
       "libelle": "Chiffre d'affaires",
       "statut": "retenu",
       "valeur_dh": 3902740243.8,
       "vide": false,
       "page": 47,
       "force": "faible",
       "raison": null
      }
     ],
     "mention": ""
    }
   ]
  },
  {
   "fichier": "Maroc_Telecom_doc_enregistrement_universel_2020.pdf",
   "cas": "ratio juste qui peut tromper",
   "preuve": {
    "code": "TRP",
    "exercice": "N"
   },
   "affichage": {
    "diviseur": 1000.0,
    "decimales": 0,
    "unite": "milliers de dirhams"
   },
   "societe": "Maroc Telecom",
   "annee": 2020,
   "rapport": "document d'enregistrement universel",
   "nb_pages": 248,
   "unite": "milliers de dirhams",
   "controles": [
    {
     "nom": "actif = passif",
     "statut": "ok",
     "detail": "actif 39 841 922 000.00 / passif 39 841 922 000.00",
     "gauche": {
      "libelle": "Total de l'actif",
      "valeur_dh": 39841922000.0,
      "page": 200
     },
     "droite": {
      "libelle": "Total du passif",
      "valeur_dh": 39841922000.0,
      "page": 201
     }
    },
    {
     "nom": "résultat net bilan = CPC",
     "statut": "ok",
     "detail": "bilan 6 248 419 000.00 / CPC 6 248 419 000.00",
     "gauche": {
      "libelle": "Résultat net au bilan",
      "valeur_dh": 6248419000.0,
      "page": 201
     },
     "droite": {
      "libelle": "Résultat net au CPC",
      "valeur_dh": 6248419000.0,
      "page": 202
     }
    }
   ],
   "chiffres": [
    {
     "code": "CA",
     "libelle": "Chiffre d'affaires",
     "etat": "cpc",
     "page": 202,
     "ligne_lue": "Chiffre d’affaires 20289226.00 20978906.00",
     "N": {
      "statut": "retenu",
      "force": "faible",
      "valeur_dh": 20289226000.0,
      "vide": false,
      "calcul": "CA = ventes de marchandises + ventes de biens et services : écart −1,00"
     },
     "N-1": {
      "statut": "retenu",
      "force": "faible",
      "valeur_dh": 20978906000.0,
      "vide": false,
      "calcul": "CA = ventes de marchandises + ventes de biens et services : écart 0,00"
     },
     "extrait": {
      "fichier": "extraits/maroc_telecom_doc_enregistrement_universel_2020_ca.png",
      "largeur": 793,
      "hauteur": 93,
      "entete": true,
      "N": {
       "x": 0.6884,
       "l": 0.1037,
       "y": 0.5706,
       "h": 0.2136,
       "vide": false
      },
      "N-1": {
       "x": 0.8498,
       "l": 0.1037,
       "y": 0.5706,
       "h": 0.2136,
       "vide": false
      },
      "ligne": {
       "x": 0.003,
       "l": 0.994,
       "y": 0.5706,
       "h": 0.2136
      }
     },
     "evolution": {
      "statut": "calculé",
      "valeur": -0.032874926843182384,
      "unite": "fraction",
      "montant_dh": -689680000.0,
      "mention": ""
     }
    },
    {
     "code": "III",
     "libelle": "Résultat d'exploitation",
     "etat": "cpc",
     "page": 202,
     "ligne_lue": "III- Résultat d’exploitation I-II 8249364.00 8130761.00",
     "N": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": 8249364000.0,
      "vide": false,
      "calcul": "III = I − II : écart 0,00; VII = III + VI : écart 1,00"
     },
     "N-1": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": 8130761000.0,
      "vide": false,
      "calcul": "III = I − II : écart 0,00; VII = III + VI : écart −1,00"
     },
     "extrait": {
      "fichier": "extraits/maroc_telecom_doc_enregistrement_universel_2020_iii.png",
      "largeur": 793,
      "hauteur": 93,
      "entete": true,
      "N": {
       "x": 0.6981,
       "l": 0.0941,
       "y": 0.5706,
       "h": 0.2136,
       "vide": false
      },
      "N-1": {
       "x": 0.8594,
       "l": 0.0941,
       "y": 0.5706,
       "h": 0.2136,
       "vide": false
      },
      "ligne": {
       "x": 0.003,
       "l": 0.994,
       "y": 0.5706,
       "h": 0.2136
      }
     },
     "evolution": {
      "statut": "calculé",
      "valeur": 0.014586949487262017,
      "unite": "fraction",
      "montant_dh": 118603000.0,
      "mention": ""
     }
    },
    {
     "code": "VI",
     "libelle": "Résultat financier",
     "etat": "cpc",
     "page": 202,
     "ligne_lue": "VI- Résultat financiers IV – V 749580.00 943187.00",
     "N": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": 749580000.0,
      "vide": false,
      "calcul": "VI = IV − V : écart 0,00; VII = III + VI : écart 1,00"
     },
     "N-1": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": 943187000.0,
      "vide": false,
      "calcul": "VI = IV − V : écart 0,00; VII = III + VI : écart −1,00"
     },
     "extrait": {
      "fichier": "extraits/maroc_telecom_doc_enregistrement_universel_2020_vi.png",
      "largeur": 793,
      "hauteur": 93,
      "entete": true,
      "N": {
       "x": 0.7118,
       "l": 0.0803,
       "y": 0.5706,
       "h": 0.2136,
       "vide": false
      },
      "N-1": {
       "x": 0.8732,
       "l": 0.0803,
       "y": 0.5706,
       "h": 0.2136,
       "vide": false
      },
      "ligne": {
       "x": 0.003,
       "l": 0.994,
       "y": 0.5706,
       "h": 0.2136
      }
     },
     "evolution": {
      "statut": "calculé",
      "valeur": -0.20526894454652153,
      "unite": "fraction",
      "montant_dh": -193607000.0,
      "mention": ""
     }
    },
    {
     "code": "VII",
     "libelle": "Résultat courant",
     "etat": "cpc",
     "page": 202,
     "ligne_lue": "VII- Résultat courant III + VI 8998945.00 9073947.00",
     "N": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": 8998945000.0,
      "vide": false,
      "calcul": "VII = III + VI : écart 1,00; XI = VII + X : écart −1,00"
     },
     "N-1": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": 9073947000.0,
      "vide": false,
      "calcul": "VII = III + VI : écart −1,00; XI = VII + X : écart 0,00"
     },
     "extrait": {
      "fichier": "extraits/maroc_telecom_doc_enregistrement_universel_2020_vii.png",
      "largeur": 793,
      "hauteur": 93,
      "entete": true,
      "N": {
       "x": 0.6981,
       "l": 0.0941,
       "y": 0.5706,
       "h": 0.2136,
       "vide": false
      },
      "N-1": {
       "x": 0.8594,
       "l": 0.0941,
       "y": 0.5706,
       "h": 0.2136,
       "vide": false
      },
      "ligne": {
       "x": 0.003,
       "l": 0.994,
       "y": 0.5706,
       "h": 0.2136
      }
     },
     "evolution": {
      "statut": "calculé",
      "valeur": -0.008265642283341527,
      "unite": "fraction",
      "montant_dh": -75002000.0,
      "mention": ""
     }
    },
    {
     "code": "X",
     "libelle": "Résultat non courant",
     "etat": "cpc",
     "page": 202,
     "ligne_lue": "X- Résultat non courant VIII – IX -454147.00 -3426140.00",
     "N": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": -454147000.0,
      "vide": false,
      "calcul": "X = VIII − IX : écart 0,00; XI = VII + X : écart −1,00"
     },
     "N-1": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": -3426140000.0,
      "vide": false,
      "calcul": "X = VIII − IX : écart 0,00; XI = VII + X : écart 0,00"
     },
     "extrait": {
      "fichier": "extraits/maroc_telecom_doc_enregistrement_universel_2020_x.png",
      "largeur": 793,
      "hauteur": 93,
      "entete": true,
      "N": {
       "x": 0.7014,
       "l": 0.0907,
       "y": 0.5706,
       "h": 0.2136,
       "vide": false
      },
      "N-1": {
       "x": 0.849,
       "l": 0.1045,
       "y": 0.5706,
       "h": 0.2136,
       "vide": false
      },
      "ligne": {
       "x": 0.003,
       "l": 0.994,
       "y": 0.5706,
       "h": 0.2136
      }
     },
     "evolution": {
      "statut": "calculé",
      "valeur": 2971993000.0,
      "unite": "dirhams",
      "montant_dh": 2971993000.0,
      "mention": ""
     }
    },
    {
     "code": "XI",
     "libelle": "Résultat avant impôts",
     "etat": "cpc",
     "page": 202,
     "ligne_lue": "XI- Résultat avant impôts VII + X 8544797.00 5647807.00",
     "N": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": 8544797000.0,
      "vide": false,
      "calcul": "XI = VII + X : écart −1,00; XIII = XI − XII : écart 1,00"
     },
     "N-1": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": 5647807000.0,
      "vide": false,
      "calcul": "XI = VII + X : écart 0,00; XIII = XI − XII : écart 0,00"
     },
     "extrait": {
      "fichier": "extraits/maroc_telecom_doc_enregistrement_universel_2020_xi.png",
      "largeur": 793,
      "hauteur": 93,
      "entete": true,
      "N": {
       "x": 0.6981,
       "l": 0.0941,
       "y": 0.5706,
       "h": 0.2136,
       "vide": false
      },
      "N-1": {
       "x": 0.8594,
       "l": 0.0941,
       "y": 0.5706,
       "h": 0.2136,
       "vide": false
      },
      "ligne": {
       "x": 0.003,
       "l": 0.994,
       "y": 0.5706,
       "h": 0.2136
      }
     },
     "evolution": {
      "statut": "calculé",
      "valeur": 0.5129406865354995,
      "unite": "fraction",
      "montant_dh": 2896990000.0,
      "mention": ""
     }
    },
    {
     "code": "XII",
     "libelle": "Impôts sur les résultats",
     "etat": "cpc",
     "page": 202,
     "ligne_lue": "XII- Impôt sur les sociétés 2296379.00 2388514.00",
     "N": {
      "statut": "retenu",
      "force": "moyenne",
      "valeur_dh": 2296379000.0,
      "vide": false,
      "calcul": "XIII = XI − XII : écart 1,00"
     },
     "N-1": {
      "statut": "retenu",
      "force": "moyenne",
      "valeur_dh": 2388514000.0,
      "vide": false,
      "calcul": "XIII = XI − XII : écart 0,00"
     },
     "extrait": {
      "fichier": "extraits/maroc_telecom_doc_enregistrement_universel_2020_xii.png",
      "largeur": 793,
      "hauteur": 93,
      "entete": true,
      "N": {
       "x": 0.6981,
       "l": 0.0941,
       "y": 0.5706,
       "h": 0.2136,
       "vide": false
      },
      "N-1": {
       "x": 0.8594,
       "l": 0.0941,
       "y": 0.5706,
       "h": 0.2136,
       "vide": false
      },
      "ligne": {
       "x": 0.003,
       "l": 0.994,
       "y": 0.5706,
       "h": 0.2136
      }
     },
     "evolution": {
      "statut": "calculé",
      "valeur": -0.038574192991960694,
      "unite": "fraction",
      "montant_dh": -92135000.0,
      "mention": ""
     }
    },
    {
     "code": "CP",
     "libelle": "Capitaux propres",
     "etat": "passif",
     "page": 201,
     "ligne_lue": "Capitaux propres (A) 14603256.00 13224863.00",
     "N": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": 14603256000.0,
      "vide": false,
      "calcul": "TOTAL I passif = A + B + C + D + E : écart 0,00; Capitaux propres (A) = somme de ses 9 lignes : écart 0,00"
     },
     "N-1": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": 13224863000.0,
      "vide": false,
      "calcul": "TOTAL I passif = A + B + C + D + E : écart 0,00; Capitaux propres (A) = somme de ses 9 lignes : écart 0,00"
     },
     "extrait": {
      "fichier": "extraits/maroc_telecom_doc_enregistrement_universel_2020_cp.png",
      "largeur": 790,
      "hauteur": 69,
      "entete": true,
      "N": {
       "x": 0.691,
       "l": 0.1041,
       "y": 0.4019,
       "h": 0.2878,
       "vide": false
      },
      "N-1": {
       "x": 0.853,
       "l": 0.1041,
       "y": 0.4019,
       "h": 0.2878,
       "vide": false
      },
      "ligne": {
       "x": 0.003,
       "l": 0.994,
       "y": 0.4019,
       "h": 0.2878
      }
     },
     "evolution": {
      "statut": "calculé",
      "valeur": 0.1042273935087267,
      "unite": "fraction",
      "montant_dh": 1378393000.0,
      "mention": ""
     }
    },
    {
     "code": "DF",
     "libelle": "Dettes de financement",
     "etat": "passif",
     "page": 201,
     "ligne_lue": "Dettes de financement (C) 6874.00 6874.00",
     "N": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": 6874000.0,
      "vide": false,
      "calcul": "TOTAL I passif = A + B + C + D + E : écart 0,00; Dettes de financement (C) = somme de ses 2 lignes : écart 0,00"
     },
     "N-1": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": 6874000.0,
      "vide": false,
      "calcul": "TOTAL I passif = A + B + C + D + E : écart 0,00; Dettes de financement (C) = somme de ses 2 lignes : écart 0,00"
     },
     "extrait": {
      "fichier": "extraits/maroc_telecom_doc_enregistrement_universel_2020_df.png",
      "largeur": 790,
      "hauteur": 96,
      "entete": true,
      "N": {
       "x": 0.7339,
       "l": 0.0612,
       "y": 0.5712,
       "h": 0.2069,
       "vide": false
      },
      "N-1": {
       "x": 0.8959,
       "l": 0.0612,
       "y": 0.5712,
       "h": 0.2069,
       "vide": false
      },
      "ligne": {
       "x": 0.003,
       "l": 0.994,
       "y": 0.5712,
       "h": 0.2069
      }
     },
     "evolution": {
      "statut": "calculé",
      "valeur": 0.0,
      "unite": "fraction",
      "montant_dh": 0.0,
      "mention": ""
     }
    },
    {
     "code": "STK",
     "libelle": "Stocks",
     "etat": "actif",
     "page": 200,
     "ligne_lue": "Stocks (F) 213236.00 112372.00 100865.00 173090.00",
     "N": {
      "statut": "retenu",
      "force": "moyenne",
      "valeur_dh": 100865000.0,
      "vide": false,
      "calcul": "Stocks (F) = somme de ses 5 lignes : écart 1,00; Stocks : brut − amortissements et provisions = net : écart −1,00"
     },
     "N-1": {
      "statut": "retenu",
      "force": "faible",
      "valeur_dh": 173090000.0,
      "vide": false,
      "calcul": "Stocks (F) = somme de ses 5 lignes : écart −1,00"
     },
     "extrait": {
      "fichier": "extraits/maroc_telecom_doc_enregistrement_universel_2020_stk.png",
      "largeur": 802,
      "hauteur": 107,
      "entete": true,
      "N": {
       "x": 0.7677,
       "l": 0.0794,
       "y": 0.6246,
       "h": 0.1856,
       "vide": false
      },
      "N-1": {
       "x": 0.8953,
       "l": 0.0794,
       "y": 0.6246,
       "h": 0.1856,
       "vide": false
      },
      "ligne": {
       "x": 0.003,
       "l": 0.994,
       "y": 0.6246,
       "h": 0.1856
      }
     },
     "evolution": {
      "statut": "calculé",
      "valeur": -0.41726847304870296,
      "unite": "fraction",
      "montant_dh": -72225000.0,
      "mention": ""
     }
    },
    {
     "code": "CLI",
     "libelle": "Clients et comptes rattachés",
     "etat": "actif",
     "page": 200,
     "ligne_lue": "Clients et comptes rattachés 14594224.00 8323183.00 6271041.00 6203987.00",
     "N": {
      "statut": "retenu",
      "force": "moyenne",
      "valeur_dh": 6271041000.0,
      "vide": false,
      "calcul": "Créances de l'actif circulant (G) = somme de ses 7 lignes : écart 0,00; Clients et comptes rattachés : brut − amortissements et provisions = net : écart 0,00"
     },
     "N-1": {
      "statut": "retenu",
      "force": "faible",
      "valeur_dh": 6203987000.0,
      "vide": false,
      "calcul": "Créances de l'actif circulant (G) = somme de ses 7 lignes : écart 1,00"
     },
     "extrait": {
      "fichier": "extraits/maroc_telecom_doc_enregistrement_universel_2020_cli.png",
      "largeur": 802,
      "hauteur": 107,
      "entete": true,
      "N": {
       "x": 0.754,
       "l": 0.093,
       "y": 0.6246,
       "h": 0.1856,
       "vide": false
      },
      "N-1": {
       "x": 0.8817,
       "l": 0.093,
       "y": 0.6246,
       "h": 0.1856,
       "vide": false
      },
      "ligne": {
       "x": 0.003,
       "l": 0.994,
       "y": 0.6246,
       "h": 0.1856
      }
     },
     "evolution": {
      "statut": "calculé",
      "valeur": 0.010808210913401334,
      "unite": "fraction",
      "montant_dh": 67054000.0,
      "mention": ""
     }
    },
    {
     "code": "FRN",
     "libelle": "Fournisseurs et comptes rattachés",
     "etat": "passif",
     "page": 201,
     "ligne_lue": "Fournisseurs et comptes rattachés 6700916.00 7111716.00",
     "N": {
      "statut": "retenu",
      "force": "faible",
      "valeur_dh": 6700916000.0,
      "vide": false,
      "calcul": "Dettes du passif circulant (F) = somme de ses 8 lignes : écart 0,00"
     },
     "N-1": {
      "statut": "retenu",
      "force": "faible",
      "valeur_dh": 7111716000.0,
      "vide": false,
      "calcul": "Dettes du passif circulant (F) = somme de ses 8 lignes : écart 0,00"
     },
     "extrait": {
      "fichier": "extraits/maroc_telecom_doc_enregistrement_universel_2020_frn.png",
      "largeur": 790,
      "hauteur": 96,
      "entete": true,
      "N": {
       "x": 0.7007,
       "l": 0.0944,
       "y": 0.5712,
       "h": 0.2069,
       "vide": false
      },
      "N-1": {
       "x": 0.8627,
       "l": 0.0944,
       "y": 0.5712,
       "h": 0.2069,
       "vide": false
      },
      "ligne": {
       "x": 0.003,
       "l": 0.994,
       "y": 0.5712,
       "h": 0.2069
      }
     },
     "evolution": {
      "statut": "calculé",
      "valeur": -0.05776383646366081,
      "unite": "fraction",
      "montant_dh": -410800000.0,
      "mention": ""
     }
    },
    {
     "code": "TRA",
     "libelle": "Trésorerie actif",
     "etat": "actif",
     "page": 200,
     "ligne_lue": "TOTAL III 554212.00 554212.00 213687.00",
     "N": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": 554212000.0,
      "vide": false,
      "calcul": "TOTAL GÉNÉRAL actif = I + II + III : écart 0,00; Trésorerie-actif = somme de ses 3 lignes : écart 0,00; Trésorerie actif : brut − amortissements et provisions = net : écart 0,00"
     },
     "N-1": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": 213687000.0,
      "vide": false,
      "calcul": "TOTAL GÉNÉRAL actif = I + II + III : écart 1,00; Trésorerie-actif = somme de ses 3 lignes : écart 0,00"
     },
     "extrait": {
      "fichier": "extraits/maroc_telecom_doc_enregistrement_universel_2020_tra.png",
      "largeur": 802,
      "hauteur": 109,
      "entete": true,
      "N": {
       "x": 0.7677,
       "l": 0.0794,
       "y": 0.6132,
       "h": 0.1822,
       "vide": false
      },
      "N-1": {
       "x": 0.8953,
       "l": 0.0794,
       "y": 0.6132,
       "h": 0.1822,
       "vide": false
      },
      "ligne": {
       "x": 0.003,
       "l": 0.994,
       "y": 0.6132,
       "h": 0.1822
      }
     },
     "evolution": {
      "statut": "calculé",
      "valeur": 1.593569098728514,
      "unite": "fraction",
      "montant_dh": 340525000.0,
      "mention": ""
     }
    },
    {
     "code": "TRP",
     "libelle": "Trésorerie passif",
     "etat": "passif",
     "page": 201,
     "ligne_lue": "TOTAL III 11050780.00 10238446.00",
     "N": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": 11050780000.0,
      "vide": false,
      "calcul": "TOTAL GÉNÉRAL passif = I + II + III : écart 1,00; Trésorerie-passif = somme de ses 3 lignes : écart 0,00"
     },
     "N-1": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": 10238446000.0,
      "vide": false,
      "calcul": "TOTAL GÉNÉRAL passif = I + II + III : écart 1,00; Trésorerie-passif = somme de ses 3 lignes : écart 0,00"
     },
     "extrait": {
      "fichier": "extraits/maroc_telecom_doc_enregistrement_universel_2020_trp.png",
      "largeur": 790,
      "hauteur": 97,
      "entete": true,
      "N": {
       "x": 0.691,
       "l": 0.1041,
       "y": 0.5653,
       "h": 0.2048,
       "vide": false
      },
      "N-1": {
       "x": 0.853,
       "l": 0.1041,
       "y": 0.5653,
       "h": 0.2048,
       "vide": false
      },
      "ligne": {
       "x": 0.003,
       "l": 0.994,
       "y": 0.5653,
       "h": 0.2048
      }
     },
     "evolution": {
      "statut": "calculé",
      "valeur": 0.07934153288497102,
      "unite": "fraction",
      "montant_dh": 812334000.0,
      "mention": ""
     }
    }
   ],
   "indicateurs": [
    {
     "nom": "marge d'exploitation",
     "exercice": "N",
     "statut": "calculé",
     "valeur": 0.4065884031258758,
     "unite": "fraction",
     "force": "faible",
     "formule": "résultat d'exploitation ÷ chiffre d'affaires",
     "composants": [
      {
       "libelle": "Résultat d'exploitation",
       "statut": "retenu",
       "valeur_dh": 8249364000.0,
       "vide": false,
       "page": 202,
       "force": "forte",
       "raison": null
      },
      {
       "libelle": "Chiffre d'affaires",
       "statut": "retenu",
       "valeur_dh": 20289226000.0,
       "vide": false,
       "page": 202,
       "force": "faible",
       "raison": null
      }
     ],
     "mention": ""
    },
    {
     "nom": "marge nette",
     "exercice": "N",
     "statut": "calculé",
     "valeur": 0.30796734187888686,
     "unite": "fraction",
     "force": "faible",
     "formule": "résultat net ÷ chiffre d'affaires",
     "composants": [
      {
       "libelle": "Résultat net",
       "valeur_dh": 6248419000.0,
       "vide": false,
       "page": 202,
       "force": null,
       "confirme": "contrôle résultat net bilan = CPC"
      },
      {
       "libelle": "Chiffre d'affaires",
       "statut": "retenu",
       "valeur_dh": 20289226000.0,
       "vide": false,
       "page": 202,
       "force": "faible",
       "raison": null
      }
     ],
     "mention": ""
    },
    {
     "nom": "dettes de financement / capitaux propres",
     "exercice": "N",
     "statut": "calculé",
     "valeur": 0.0004707169414820914,
     "unite": "fraction",
     "force": "forte",
     "formule": "dettes de financement ÷ capitaux propres",
     "composants": [
      {
       "libelle": "Dettes de financement",
       "statut": "retenu",
       "valeur_dh": 6874000.0,
       "vide": false,
       "page": 201,
       "force": "forte",
       "raison": null
      },
      {
       "libelle": "Capitaux propres",
       "statut": "retenu",
       "valeur_dh": 14603256000.0,
       "vide": false,
       "page": 201,
       "force": "forte",
       "raison": null
      }
     ],
     "mention": ""
    },
    {
     "nom": "trésorerie nette",
     "exercice": "N",
     "statut": "calculé",
     "valeur": -10496568000.0,
     "unite": "dirhams",
     "force": "forte",
     "formule": "trésorerie actif − trésorerie passif",
     "composants": [
      {
       "libelle": "Trésorerie actif",
       "statut": "retenu",
       "valeur_dh": 554212000.0,
       "vide": false,
       "page": 200,
       "force": "forte",
       "raison": null
      },
      {
       "libelle": "Trésorerie passif",
       "statut": "retenu",
       "valeur_dh": 11050780000.0,
       "vide": false,
       "page": 201,
       "force": "forte",
       "raison": null
      }
     ],
     "mention": ""
    },
    {
     "nom": "créances clients en jours de CA",
     "exercice": "N",
     "statut": "calculé",
     "valeur": 111.26963443553736,
     "unite": "jours",
     "force": "faible",
     "formule": "créances clients ÷ chiffre d'affaires × 360",
     "composants": [
      {
       "libelle": "Clients et comptes rattachés",
       "statut": "retenu",
       "valeur_dh": 6271041000.0,
       "vide": false,
       "page": 200,
       "force": "moyenne",
       "raison": null
      },
      {
       "libelle": "Chiffre d'affaires",
       "statut": "retenu",
       "valeur_dh": 20289226000.0,
       "vide": false,
       "page": 202,
       "force": "faible",
       "raison": null
      }
     ],
     "mention": ""
    },
    {
     "nom": "marge d'exploitation",
     "exercice": "N-1",
     "statut": "calculé",
     "valeur": 0.38756839846653585,
     "unite": "fraction",
     "force": "faible",
     "formule": "résultat d'exploitation ÷ chiffre d'affaires",
     "composants": [
      {
       "libelle": "Résultat d'exploitation",
       "statut": "retenu",
       "valeur_dh": 8130761000.0,
       "vide": false,
       "page": 202,
       "force": "forte",
       "raison": null
      },
      {
       "libelle": "Chiffre d'affaires",
       "statut": "retenu",
       "valeur_dh": 20978906000.0,
       "vide": false,
       "page": 202,
       "force": "faible",
       "raison": null
      }
     ],
     "mention": ""
    },
    {
     "nom": "marge nette",
     "exercice": "N-1",
     "statut": "calculé",
     "valeur": 0.1553604844790286,
     "unite": "fraction",
     "force": "faible",
     "formule": "résultat net ÷ chiffre d'affaires",
     "composants": [
      {
       "libelle": "Résultat net",
       "valeur_dh": 3259293000.0,
       "vide": false,
       "page": 202,
       "force": null,
       "confirme": "contrôle résultat net bilan = CPC"
      },
      {
       "libelle": "Chiffre d'affaires",
       "statut": "retenu",
       "valeur_dh": 20978906000.0,
       "vide": false,
       "page": 202,
       "force": "faible",
       "raison": null
      }
     ],
     "mention": ""
    },
    {
     "nom": "dettes de financement / capitaux propres",
     "exercice": "N-1",
     "statut": "calculé",
     "valeur": 0.0005197785413731696,
     "unite": "fraction",
     "force": "forte",
     "formule": "dettes de financement ÷ capitaux propres",
     "composants": [
      {
       "libelle": "Dettes de financement",
       "statut": "retenu",
       "valeur_dh": 6874000.0,
       "vide": false,
       "page": 201,
       "force": "forte",
       "raison": null
      },
      {
       "libelle": "Capitaux propres",
       "statut": "retenu",
       "valeur_dh": 13224863000.0,
       "vide": false,
       "page": 201,
       "force": "forte",
       "raison": null
      }
     ],
     "mention": ""
    },
    {
     "nom": "trésorerie nette",
     "exercice": "N-1",
     "statut": "calculé",
     "valeur": -10024759000.0,
     "unite": "dirhams",
     "force": "forte",
     "formule": "trésorerie actif − trésorerie passif",
     "composants": [
      {
       "libelle": "Trésorerie actif",
       "statut": "retenu",
       "valeur_dh": 213687000.0,
       "vide": false,
       "page": 200,
       "force": "forte",
       "raison": null
      },
      {
       "libelle": "Trésorerie passif",
       "statut": "retenu",
       "valeur_dh": 10238446000.0,
       "vide": false,
       "page": 201,
       "force": "forte",
       "raison": null
      }
     ],
     "mention": ""
    },
    {
     "nom": "créances clients en jours de CA",
     "exercice": "N-1",
     "statut": "calculé",
     "valeur": 106.46100039725617,
     "unite": "jours",
     "force": "faible",
     "formule": "créances clients ÷ chiffre d'affaires × 360",
     "composants": [
      {
       "libelle": "Clients et comptes rattachés",
       "statut": "retenu",
       "valeur_dh": 6203987000.0,
       "vide": false,
       "page": 200,
       "force": "faible",
       "raison": null
      },
      {
       "libelle": "Chiffre d'affaires",
       "statut": "retenu",
       "valeur_dh": 20978906000.0,
       "vide": false,
       "page": 202,
       "force": "faible",
       "raison": null
      }
     ],
     "mention": ""
    }
   ]
  },
  {
   "fichier": "LafargeHolcim_RFA_2025.pdf",
   "cas": "abstention",
   "preuve": {
    "code": "CA",
    "exercice": "N"
   },
   "affichage": {
    "diviseur": 1.0,
    "decimales": 2,
    "unite": "dirhams"
   },
   "societe": "LafargeHolcim Maroc",
   "annee": 2025,
   "rapport": "rapport financier annuel",
   "nb_pages": 100,
   "unite": "dirhams",
   "controles": [
    {
     "nom": "actif = passif",
     "statut": "ok",
     "detail": "actif 16 426 195 969.31 / passif 16 426 195 969.31",
     "gauche": {
      "libelle": "Total de l'actif",
      "valeur_dh": 16426195969.31,
      "page": 61
     },
     "droite": {
      "libelle": "Total du passif",
      "valeur_dh": 16426195969.31,
      "page": 62
     }
    },
    {
     "nom": "résultat net bilan = CPC",
     "statut": "ok",
     "detail": "bilan 1 940 785 515.45 / CPC 1 940 785 515.45",
     "gauche": {
      "libelle": "Résultat net au bilan",
      "valeur_dh": 1940785515.45,
      "page": 62
     },
     "droite": {
      "libelle": "Résultat net au CPC",
      "valeur_dh": 1940785515.45,
      "page": 62
     }
    }
   ],
   "chiffres": [
    {
     "code": "CA",
     "libelle": "Chiffre d'affaires",
     "etat": "cpc",
     "page": 62,
     "ligne_lue": "Chiffre d’affaires",
     "N": {
      "statut": "absent",
      "force": null,
      "valeur_dh": null,
      "vide": false,
      "raison": "séparation des montants ambiguë"
     },
     "N-1": {
      "statut": "absent",
      "force": null,
      "valeur_dh": null,
      "vide": false,
      "raison": "séparation des montants ambiguë"
     },
     "extrait": {
      "fichier": "extraits/lafargeholcim_rfa_2025_ca.png",
      "largeur": 955,
      "hauteur": 219,
      "entete": true,
      "N": null,
      "N-1": null,
      "ligne": {
       "x": 0.003,
       "l": 0.994,
       "y": 0.8143,
       "h": 0.0989
      }
     },
     "evolution": {
      "statut": "non calculable",
      "valeur": null,
      "unite": "",
      "montant_dh": null,
      "mention": "non calculable : CA N absent (séparation des montants ambiguë)"
     }
    },
    {
     "code": "III",
     "libelle": "Résultat d'exploitation",
     "etat": "cpc",
     "page": 62,
     "ligne_lue": "III RÉSULTAT D’EXPLOITATION (I-II) 3524529843.19 3042091082.96",
     "N": {
      "statut": "retenu",
      "force": "moyenne",
      "valeur_dh": 3524529843.19,
      "vide": false,
      "calcul": "VII = III + VI : écart 0,00"
     },
     "N-1": {
      "statut": "retenu",
      "force": "moyenne",
      "valeur_dh": 3042091082.96,
      "vide": false,
      "calcul": "VII = III + VI : écart 0,00"
     },
     "extrait": {
      "fichier": "extraits/lafargeholcim_rfa_2025_iii.png",
      "largeur": 991,
      "hauteur": 220,
      "entete": true,
      "N": {
       "x": 0.6692,
       "l": 0.1291,
       "y": 0.8145,
       "h": 0.0985,
       "vide": false
      },
      "N-1": {
       "x": 0.7939,
       "l": 0.1291,
       "y": 0.8145,
       "h": 0.0985,
       "vide": false
      },
      "ligne": {
       "x": 0.003,
       "l": 0.994,
       "y": 0.8145,
       "h": 0.0985
      }
     },
     "evolution": {
      "statut": "calculé",
      "valeur": 0.15858787494310653,
      "unite": "fraction",
      "montant_dh": 482438760.23,
      "mention": ""
     }
    },
    {
     "code": "VI",
     "libelle": "Résultat financier",
     "etat": "cpc",
     "page": 62,
     "ligne_lue": "VI RÉSULTAT FINANCIER (IV-V) -159030260.60 -190823161.52",
     "N": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": -159030260.6,
      "vide": false,
      "calcul": "VI = IV − V : écart 0,00; VII = III + VI : écart 0,00"
     },
     "N-1": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": -190823161.52,
      "vide": false,
      "calcul": "VI = IV − V : écart 0,00; VII = III + VI : écart 0,00"
     },
     "extrait": {
      "fichier": "extraits/lafargeholcim_rfa_2025_vi.png",
      "largeur": 991,
      "hauteur": 223,
      "entete": true,
      "N": {
       "x": 0.6766,
       "l": 0.1218,
       "y": 0.8071,
       "h": 0.0972,
       "vide": false
      },
      "N-1": {
       "x": 0.8013,
       "l": 0.1218,
       "y": 0.8071,
       "h": 0.0972,
       "vide": false
      },
      "ligne": {
       "x": 0.003,
       "l": 0.994,
       "y": 0.8071,
       "h": 0.0972
      }
     },
     "evolution": {
      "statut": "calculé",
      "valeur": 31792900.920000017,
      "unite": "dirhams",
      "montant_dh": 31792900.920000017,
      "mention": ""
     }
    },
    {
     "code": "VII",
     "libelle": "Résultat courant",
     "etat": "cpc",
     "page": 62,
     "ligne_lue": "VII RÉSULTAT COURANT (III+VI) 3365499582.59 2851267921.44",
     "N": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": 3365499582.59,
      "vide": false,
      "calcul": "VII = III + VI : écart 0,00; XI = VII + X : écart 0,00"
     },
     "N-1": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": 2851267921.44,
      "vide": false,
      "calcul": "VII = III + VI : écart 0,00; XI = VII + X : écart 0,00"
     },
     "extrait": {
      "fichier": "extraits/lafargeholcim_rfa_2025_vii.png",
      "largeur": 991,
      "hauteur": 223,
      "entete": true,
      "N": {
       "x": 0.6692,
       "l": 0.1291,
       "y": 0.812,
       "h": 0.0972,
       "vide": false
      },
      "N-1": {
       "x": 0.7939,
       "l": 0.1291,
       "y": 0.812,
       "h": 0.0972,
       "vide": false
      },
      "ligne": {
       "x": 0.003,
       "l": 0.994,
       "y": 0.812,
       "h": 0.0972
      }
     },
     "evolution": {
      "statut": "calculé",
      "valeur": 0.18035192599168068,
      "unite": "fraction",
      "montant_dh": 514231661.1500001,
      "mention": ""
     }
    },
    {
     "code": "X",
     "libelle": "Résultat non courant",
     "etat": "cpc",
     "page": 62,
     "ligne_lue": "X RÉSULTAT NON COURANT (VIII-IX) -165486925.13 -164577842.13",
     "N": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": -165486925.13,
      "vide": false,
      "calcul": "X = VIII − IX : écart 0,00; XI = VII + X : écart 0,00"
     },
     "N-1": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": -164577842.13,
      "vide": false,
      "calcul": "X = VIII − IX : écart 0,00; XI = VII + X : écart 0,00"
     },
     "extrait": {
      "fichier": "extraits/lafargeholcim_rfa_2025_x.png",
      "largeur": 991,
      "hauteur": 221,
      "entete": true,
      "N": {
       "x": 0.6766,
       "l": 0.1218,
       "y": 0.8144,
       "h": 0.098,
       "vide": false
      },
      "N-1": {
       "x": 0.8013,
       "l": 0.1218,
       "y": 0.8144,
       "h": 0.098,
       "vide": false
      },
      "ligne": {
       "x": 0.003,
       "l": 0.994,
       "y": 0.8144,
       "h": 0.098
      }
     },
     "evolution": {
      "statut": "calculé",
      "valeur": -909083.0,
      "unite": "dirhams",
      "montant_dh": -909083.0,
      "mention": ""
     }
    },
    {
     "code": "XI",
     "libelle": "Résultat avant impôts",
     "etat": "cpc",
     "page": 62,
     "ligne_lue": "XI RÉSULTAT AVANT IMPÔTS (VII+X) 3200012657.46 2686690079.31",
     "N": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": 3200012657.46,
      "vide": false,
      "calcul": "XI = VII + X : écart 0,00; XIII = XI − XII : écart 0,00"
     },
     "N-1": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": 2686690079.31,
      "vide": false,
      "calcul": "XI = VII + X : écart 0,00; XIII = XI − XII : écart 0,00"
     },
     "extrait": {
      "fichier": "extraits/lafargeholcim_rfa_2025_xi.png",
      "largeur": 991,
      "hauteur": 220,
      "entete": true,
      "N": {
       "x": 0.6692,
       "l": 0.1291,
       "y": 0.8158,
       "h": 0.0985,
       "vide": false
      },
      "N-1": {
       "x": 0.7939,
       "l": 0.1291,
       "y": 0.8158,
       "h": 0.0985,
       "vide": false
      },
      "ligne": {
       "x": 0.003,
       "l": 0.994,
       "y": 0.8158,
       "h": 0.0985
      }
     },
     "evolution": {
      "statut": "calculé",
      "valeur": 0.1910613293669631,
      "unite": "fraction",
      "montant_dh": 513322578.1500001,
      "mention": ""
     }
    },
    {
     "code": "XII",
     "libelle": "Impôts sur les résultats",
     "etat": "cpc",
     "page": 62,
     "ligne_lue": "XII IMPÔTS SUR LES SOCIÉTÉS 1259227142.01 1005714374.85",
     "N": {
      "statut": "retenu",
      "force": "moyenne",
      "valeur_dh": 1259227142.01,
      "vide": false,
      "calcul": "XIII = XI − XII : écart 0,00"
     },
     "N-1": {
      "statut": "retenu",
      "force": "moyenne",
      "valeur_dh": 1005714374.85,
      "vide": false,
      "calcul": "XIII = XI − XII : écart 0,00"
     },
     "extrait": {
      "fichier": "extraits/lafargeholcim_rfa_2025_xii.png",
      "largeur": 991,
      "hauteur": 220,
      "entete": true,
      "N": {
       "x": 0.6692,
       "l": 0.1291,
       "y": 0.8141,
       "h": 0.0985,
       "vide": false
      },
      "N-1": {
       "x": 0.7939,
       "l": 0.1291,
       "y": 0.8141,
       "h": 0.0985,
       "vide": false
      },
      "ligne": {
       "x": 0.003,
       "l": 0.994,
       "y": 0.8141,
       "h": 0.0985
      }
     },
     "evolution": {
      "statut": "calculé",
      "valeur": 0.2520723313692427,
      "unite": "fraction",
      "montant_dh": 253512767.15999997,
      "mention": ""
     }
    },
    {
     "code": "CP",
     "libelle": "Capitaux propres",
     "etat": "passif",
     "page": 62,
     "ligne_lue": "Total des capitaux propres (A) 10379358399.65 10070945982.22",
     "N": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": 10379358399.65,
      "vide": false,
      "calcul": "TOTAL I passif = A + B + C + D + E : écart 0,00; Capitaux propres (A) = somme de ses 8 lignes : écart 0,00"
     },
     "N-1": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": 10070945982.22,
      "vide": false,
      "calcul": "TOTAL I passif = A + B + C + D + E : écart 0,00; Capitaux propres (A) = somme de ses 8 lignes : écart 0,00"
     },
     "extrait": {
      "fichier": "extraits/lafargeholcim_rfa_2025_cp.png",
      "largeur": 991,
      "hauteur": 138,
      "entete": true,
      "N": {
       "x": 0.6512,
       "l": 0.1373,
       "y": 0.6353,
       "h": 0.157,
       "vide": false
      },
      "N-1": {
       "x": 0.7855,
       "l": 0.1373,
       "y": 0.6353,
       "h": 0.157,
       "vide": false
      },
      "ligne": {
       "x": 0.003,
       "l": 0.994,
       "y": 0.6353,
       "h": 0.157
      }
     },
     "evolution": {
      "statut": "calculé",
      "valeur": 0.0306239769307168,
      "unite": "fraction",
      "montant_dh": 308412417.4300003,
      "mention": ""
     }
    },
    {
     "code": "DF",
     "libelle": "Dettes de financement",
     "etat": "passif",
     "page": 62,
     "ligne_lue": "DETTES DE FINANCEMENT (C) 3480776162.33 4300000001.19",
     "N": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": 3480776162.33,
      "vide": false,
      "calcul": "TOTAL I passif = A + B + C + D + E : écart 0,00; Dettes de financement (C) = somme de ses 2 lignes : écart 0,00"
     },
     "N-1": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": 4300000001.19,
      "vide": false,
      "calcul": "TOTAL I passif = A + B + C + D + E : écart 0,00; Dettes de financement (C) = somme de ses 2 lignes : écart 0,00"
     },
     "extrait": {
      "fichier": "extraits/lafargeholcim_rfa_2025_df.png",
      "largeur": 991,
      "hauteur": 138,
      "entete": true,
      "N": {
       "x": 0.6594,
       "l": 0.1291,
       "y": 0.6362,
       "h": 0.157,
       "vide": false
      },
      "N-1": {
       "x": 0.7937,
       "l": 0.1291,
       "y": 0.6362,
       "h": 0.157,
       "vide": false
      },
      "ligne": {
       "x": 0.003,
       "l": 0.994,
       "y": 0.6362,
       "h": 0.157
      }
     },
     "evolution": {
      "statut": "calculé",
      "valeur": -0.1905171717751824,
      "unite": "fraction",
      "montant_dh": -819223838.8599997,
      "mention": ""
     }
    },
    {
     "code": "STK",
     "libelle": "Stocks",
     "etat": "actif",
     "page": 61,
     "ligne_lue": "STOCKS (F) 773739513.71 68029788.62 705709725.09 575009348.15",
     "N": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": 705709725.09,
      "vide": false,
      "calcul": "TOTAL II actif = F + G + H + I : écart 0,00; Stocks (F) = somme de ses 4 lignes : écart 0,00; Stocks : brut − amortissements et provisions = net : écart 0,00"
     },
     "N-1": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": 575009348.15,
      "vide": false,
      "calcul": "TOTAL II actif = F + G + H + I : écart 0,00; Stocks (F) = somme de ses 4 lignes : écart 0,00"
     },
     "extrait": {
      "fichier": "extraits/lafargeholcim_rfa_2025_stk.png",
      "largeur": 991,
      "hauteur": 150,
      "entete": true,
      "N": {
       "x": 0.672,
       "l": 0.1168,
       "y": 0.7258,
       "h": 0.1444,
       "vide": false
      },
      "N-1": {
       "x": 0.8063,
       "l": 0.1168,
       "y": 0.7258,
       "h": 0.1444,
       "vide": false
      },
      "ligne": {
       "x": 0.003,
       "l": 0.994,
       "y": 0.7258,
       "h": 0.1444
      }
     },
     "evolution": {
      "statut": "calculé",
      "valeur": 0.2273013079883092,
      "unite": "fraction",
      "montant_dh": 130700376.94000006,
      "mention": ""
     }
    },
    {
     "code": "CLI",
     "libelle": "Clients et comptes rattachés",
     "etat": "actif",
     "page": 61,
     "ligne_lue": "Clients et comptes rattachés 1323010600.92 181920878.17 1141089722.75 1032545537.83",
     "N": {
      "statut": "retenu",
      "force": "moyenne",
      "valeur_dh": 1141089722.75,
      "vide": false,
      "calcul": "Créances de l'actif circulant (G) = somme de ses 7 lignes : écart 0,00; Clients et comptes rattachés : brut − amortissements et provisions = net : écart 0,00"
     },
     "N-1": {
      "statut": "retenu",
      "force": "faible",
      "valeur_dh": 1032545537.83,
      "vide": false,
      "calcul": "Créances de l'actif circulant (G) = somme de ses 7 lignes : écart 0,00"
     },
     "extrait": {
      "fichier": "extraits/lafargeholcim_rfa_2025_cli.png",
      "largeur": 991,
      "hauteur": 150,
      "entete": true,
      "N": {
       "x": 0.6597,
       "l": 0.1291,
       "y": 0.7229,
       "h": 0.1444,
       "vide": false
      },
      "N-1": {
       "x": 0.794,
       "l": 0.1291,
       "y": 0.7229,
       "h": 0.1444,
       "vide": false
      },
      "ligne": {
       "x": 0.003,
       "l": 0.994,
       "y": 0.7229,
       "h": 0.1444
      }
     },
     "evolution": {
      "statut": "calculé",
      "valeur": 0.10512290348774027,
      "unite": "fraction",
      "montant_dh": 108544184.91999996,
      "mention": ""
     }
    },
    {
     "code": "FRN",
     "libelle": "Fournisseurs et comptes rattachés",
     "etat": "passif",
     "page": 62,
     "ligne_lue": "Fournisseurs et comptes rattachés 949551303.68 858871082.13",
     "N": {
      "statut": "retenu",
      "force": "faible",
      "valeur_dh": 949551303.68,
      "vide": false,
      "calcul": "Dettes du passif circulant (F) = somme de ses 8 lignes : écart 0,00"
     },
     "N-1": {
      "statut": "retenu",
      "force": "faible",
      "valeur_dh": 858871082.13,
      "vide": false,
      "calcul": "Dettes du passif circulant (F) = somme de ses 8 lignes : écart 0,00"
     },
     "extrait": {
      "fichier": "extraits/lafargeholcim_rfa_2025_frn.png",
      "largeur": 991,
      "hauteur": 137,
      "entete": true,
      "N": {
       "x": 0.6717,
       "l": 0.1168,
       "y": 0.6292,
       "h": 0.1582,
       "vide": false
      },
      "N-1": {
       "x": 0.806,
       "l": 0.1168,
       "y": 0.6292,
       "h": 0.1582,
       "vide": false
      },
      "ligne": {
       "x": 0.003,
       "l": 0.994,
       "y": 0.6292,
       "h": 0.1582
      }
     },
     "evolution": {
      "statut": "calculé",
      "valeur": 0.10558071337681207,
      "unite": "fraction",
      "montant_dh": 90680221.54999995,
      "mention": ""
     }
    },
    {
     "code": "TRA",
     "libelle": "Trésorerie actif",
     "etat": "actif",
     "page": 61,
     "ligne_lue": "TOTAL III 116222323.74 2538076.34 113684247.40 156612707.24",
     "N": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": 113684247.4,
      "vide": false,
      "calcul": "TOTAL GÉNÉRAL actif = I + II + III : écart 0,00; Trésorerie-actif = somme de ses 1 lignes : écart 0,00; Trésorerie actif : brut − amortissements et provisions = net : écart 0,00"
     },
     "N-1": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": 156612707.24,
      "vide": false,
      "calcul": "TOTAL GÉNÉRAL actif = I + II + III : écart 0,00; Trésorerie-actif = somme de ses 1 lignes : écart 0,00"
     },
     "extrait": {
      "fichier": "extraits/lafargeholcim_rfa_2025_tra.png",
      "largeur": 991,
      "hauteur": 154,
      "entete": true,
      "N": {
       "x": 0.6728,
       "l": 0.116,
       "y": 0.7126,
       "h": 0.1407,
       "vide": false
      },
      "N-1": {
       "x": 0.8062,
       "l": 0.1168,
       "y": 0.7126,
       "h": 0.1407,
       "vide": false
      },
      "ligne": {
       "x": 0.003,
       "l": 0.994,
       "y": 0.7126,
       "h": 0.1407
      }
     },
     "evolution": {
      "statut": "calculé",
      "valeur": -0.2741058538386326,
      "unite": "fraction",
      "montant_dh": -42928459.84,
      "mention": ""
     }
    },
    {
     "code": "TRP",
     "libelle": "Trésorerie passif",
     "etat": "passif",
     "page": 62,
     "ligne_lue": "Total III 152486975.14 178401823.89",
     "N": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": 152486975.14,
      "vide": false,
      "calcul": "TOTAL GÉNÉRAL passif = I + II + III : écart −0,01; Trésorerie-passif = somme de ses 1 lignes : écart 0,00"
     },
     "N-1": {
      "statut": "retenu",
      "force": "forte",
      "valeur_dh": 178401823.89,
      "vide": false,
      "calcul": "TOTAL GÉNÉRAL passif = I + II + III : écart 0,00; Trésorerie-passif = somme de ses 1 lignes : écart 0,00"
     },
     "extrait": {
      "fichier": "extraits/lafargeholcim_rfa_2025_trp.png",
      "largeur": 991,
      "hauteur": 139,
      "entete": true,
      "N": {
       "x": 0.6717,
       "l": 0.1168,
       "y": 0.6307,
       "h": 0.1568,
       "vide": false
      },
      "N-1": {
       "x": 0.806,
       "l": 0.1168,
       "y": 0.6307,
       "h": 0.1568,
       "vide": false
      },
      "ligne": {
       "x": 0.003,
       "l": 0.994,
       "y": 0.6307,
       "h": 0.1568
      }
     },
     "evolution": {
      "statut": "calculé",
      "valeur": -0.14526112000950575,
      "unite": "fraction",
      "montant_dh": -25914848.75,
      "mention": ""
     }
    }
   ],
   "indicateurs": [
    {
     "nom": "marge d'exploitation",
     "exercice": "N",
     "statut": "non calculable",
     "valeur": null,
     "unite": "fraction",
     "force": null,
     "formule": "résultat d'exploitation ÷ chiffre d'affaires",
     "composants": [
      {
       "libelle": "Résultat d'exploitation",
       "statut": "retenu",
       "valeur_dh": 3524529843.19,
       "vide": false,
       "page": 62,
       "force": "moyenne",
       "raison": null
      },
      {
       "libelle": "Chiffre d'affaires",
       "statut": "absent",
       "valeur_dh": null,
       "vide": false,
       "page": 62,
       "force": null,
       "raison": "séparation des montants ambiguë"
      }
     ],
     "mention": "non calculable : CA N absent (séparation des montants ambiguë)"
    },
    {
     "nom": "marge nette",
     "exercice": "N",
     "statut": "non calculable",
     "valeur": null,
     "unite": "fraction",
     "force": null,
     "formule": "résultat net ÷ chiffre d'affaires",
     "composants": [
      {
       "libelle": "Résultat net",
       "valeur_dh": 1940785515.45,
       "vide": false,
       "page": 62,
       "force": null,
       "confirme": "contrôle résultat net bilan = CPC"
      },
      {
       "libelle": "Chiffre d'affaires",
       "statut": "absent",
       "valeur_dh": null,
       "vide": false,
       "page": 62,
       "force": null,
       "raison": "séparation des montants ambiguë"
      }
     ],
     "mention": "non calculable : CA N absent (séparation des montants ambiguë)"
    },
    {
     "nom": "dettes de financement / capitaux propres",
     "exercice": "N",
     "statut": "calculé",
     "valeur": 0.3353556191341629,
     "unite": "fraction",
     "force": "forte",
     "formule": "dettes de financement ÷ capitaux propres",
     "composants": [
      {
       "libelle": "Dettes de financement",
       "statut": "retenu",
       "valeur_dh": 3480776162.33,
       "vide": false,
       "page": 62,
       "force": "forte",
       "raison": null
      },
      {
       "libelle": "Capitaux propres",
       "statut": "retenu",
       "valeur_dh": 10379358399.65,
       "vide": false,
       "page": 62,
       "force": "forte",
       "raison": null
      }
     ],
     "mention": ""
    },
    {
     "nom": "trésorerie nette",
     "exercice": "N",
     "statut": "calculé",
     "valeur": -38802727.73999998,
     "unite": "dirhams",
     "force": "forte",
     "formule": "trésorerie actif − trésorerie passif",
     "composants": [
      {
       "libelle": "Trésorerie actif",
       "statut": "retenu",
       "valeur_dh": 113684247.4,
       "vide": false,
       "page": 61,
       "force": "forte",
       "raison": null
      },
      {
       "libelle": "Trésorerie passif",
       "statut": "retenu",
       "valeur_dh": 152486975.14,
       "vide": false,
       "page": 62,
       "force": "forte",
       "raison": null
      }
     ],
     "mention": ""
    },
    {
     "nom": "créances clients en jours de CA",
     "exercice": "N",
     "statut": "non calculable",
     "valeur": null,
     "unite": "jours",
     "force": null,
     "formule": "créances clients ÷ chiffre d'affaires × 360",
     "composants": [
      {
       "libelle": "Clients et comptes rattachés",
       "statut": "retenu",
       "valeur_dh": 1141089722.75,
       "vide": false,
       "page": 61,
       "force": "moyenne",
       "raison": null
      },
      {
       "libelle": "Chiffre d'affaires",
       "statut": "absent",
       "valeur_dh": null,
       "vide": false,
       "page": 62,
       "force": null,
       "raison": "séparation des montants ambiguë"
      }
     ],
     "mention": "non calculable : CA N absent (séparation des montants ambiguë)"
    },
    {
     "nom": "marge d'exploitation",
     "exercice": "N-1",
     "statut": "non calculable",
     "valeur": null,
     "unite": "fraction",
     "force": null,
     "formule": "résultat d'exploitation ÷ chiffre d'affaires",
     "composants": [
      {
       "libelle": "Résultat d'exploitation",
       "statut": "retenu",
       "valeur_dh": 3042091082.96,
       "vide": false,
       "page": 62,
       "force": "moyenne",
       "raison": null
      },
      {
       "libelle": "Chiffre d'affaires",
       "statut": "absent",
       "valeur_dh": null,
       "vide": false,
       "page": 62,
       "force": null,
       "raison": "séparation des montants ambiguë"
      }
     ],
     "mention": "non calculable : CA N-1 absent (séparation des montants ambiguë)"
    },
    {
     "nom": "marge nette",
     "exercice": "N-1",
     "statut": "non calculable",
     "valeur": null,
     "unite": "fraction",
     "force": null,
     "formule": "résultat net ÷ chiffre d'affaires",
     "composants": [
      {
       "libelle": "Résultat net",
       "valeur_dh": 1680975704.46,
       "vide": false,
       "page": 62,
       "force": null,
       "confirme": "contrôle résultat net bilan = CPC"
      },
      {
       "libelle": "Chiffre d'affaires",
       "statut": "absent",
       "valeur_dh": null,
       "vide": false,
       "page": 62,
       "force": null,
       "raison": "séparation des montants ambiguë"
      }
     ],
     "mention": "non calculable : CA N-1 absent (séparation des montants ambiguë)"
    },
    {
     "nom": "dettes de financement / capitaux propres",
     "exercice": "N-1",
     "statut": "calculé",
     "valeur": 0.4269708137429732,
     "unite": "fraction",
     "force": "forte",
     "formule": "dettes de financement ÷ capitaux propres",
     "composants": [
      {
       "libelle": "Dettes de financement",
       "statut": "retenu",
       "valeur_dh": 4300000001.19,
       "vide": false,
       "page": 62,
       "force": "forte",
       "raison": null
      },
      {
       "libelle": "Capitaux propres",
       "statut": "retenu",
       "valeur_dh": 10070945982.22,
       "vide": false,
       "page": 62,
       "force": "forte",
       "raison": null
      }
     ],
     "mention": ""
    },
    {
     "nom": "trésorerie nette",
     "exercice": "N-1",
     "statut": "calculé",
     "valeur": -21789116.649999976,
     "unite": "dirhams",
     "force": "forte",
     "formule": "trésorerie actif − trésorerie passif",
     "composants": [
      {
       "libelle": "Trésorerie actif",
       "statut": "retenu",
       "valeur_dh": 156612707.24,
       "vide": false,
       "page": 61,
       "force": "forte",
       "raison": null
      },
      {
       "libelle": "Trésorerie passif",
       "statut": "retenu",
       "valeur_dh": 178401823.89,
       "vide": false,
       "page": 62,
       "force": "forte",
       "raison": null
      }
     ],
     "mention": ""
    },
    {
     "nom": "créances clients en jours de CA",
     "exercice": "N-1",
     "statut": "non calculable",
     "valeur": null,
     "unite": "jours",
     "force": null,
     "formule": "créances clients ÷ chiffre d'affaires × 360",
     "composants": [
      {
       "libelle": "Clients et comptes rattachés",
       "statut": "retenu",
       "valeur_dh": 1032545537.83,
       "vide": false,
       "page": 61,
       "force": "faible",
       "raison": null
      },
      {
       "libelle": "Chiffre d'affaires",
       "statut": "absent",
       "valeur_dh": null,
       "vide": false,
       "page": 62,
       "force": null,
       "raison": "séparation des montants ambiguë"
      }
     ],
     "mention": "non calculable : CA N-1 absent (séparation des montants ambiguë)"
    }
   ]
  }
 ],
 "auteur": {
  "texte": "Projet personnel d'Aymen Ibnelhabib, élève ingénieur en IA et science des données (EMSI Casablanca)"
 },
 "mesures": [
  {
   "texte": "Premier passage sur 46 rapports que l'outil n'avait jamais vus : Mizan a confirmé que le total de l'actif égale celui du passif pour 31/46 rapports, et que le résultat net du bilan égale celui du compte de produits et charges pour 28/46. Pour les autres, il a écrit « non vérifiable », sauf 3 échecs du contrôle.",
   "source": "docs/evaluation.md"
  },
  {
   "texte": "Chiffres clés, sur les rapports de test dont les deux contrôles sont confirmés : 535/672 chiffres retenus (79,6 %). 60 chiffres retenus tirés au hasard, comparés à l'œil aux pages des rapports : 60/60 justes. Cela n'exclut pas un taux d'erreur allant jusqu'à environ 5 %.",
   "source": "docs/evaluation.md"
  },
  {
   "texte": "La plupart des rapports de test avaient été gardés d'une version à l'autre parce qu'ils réussissaient les contrôles, ce qui flatte ces scores.",
   "source": "docs/evaluation.md"
  },
  {
   "texte": "Les trois rapports de cette page font partie de ceux qui ont servi à mettre l'outil au point : ils montrent comment il fonctionne, pas sa fiabilité.",
   "source": "docs/evaluation.md"
  },
  {
   "texte": "Indicateurs : comparés à un calcul indépendant sur 8 rapports de mise au point, 0 faux sur 185 valeurs ; pas encore mesurés sur des rapports nouveaux.",
   "source": "docs/ratios.md"
  }
 ],
 "limites": [
  {
   "texte": "Comptes sociaux au format comptable marocain (CGNC) seulement : ni comptes consolidés, ni banques, assurances ou sociétés de financement.",
   "source": "README.md"
  },
  {
   "texte": "Seuls le total du bilan, le résultat net et 14 chiffres clés sont extraits.",
   "source": "README.md"
  },
  {
   "texte": "Rapports scannés (pages en image, sans texte) : dans les tests, la lecture par l'image n'a réussi que sur 1 vrai scan sur 4. Elle est lente et échoue sur les scans flous ou inclinés.",
   "source": "docs/evaluation.md"
  },
  {
   "texte": "Certaines présentations du compte de produits et charges ne sont pas reconnues : chez AFG, MOX, Sonasid, TGCC et Total, 70 valeurs n'ont pas été lues.",
   "source": "docs/evaluation.md"
  },
  {
   "texte": "Les indicateurs supposent un exercice de 12 mois. Les créances clients sont en général toutes taxes comprises, le chiffre d'affaires hors taxes : le nombre de jours n'est pas un délai de paiement.",
   "source": "docs/ratios.md"
  },
  {
   "texte": "Mizan ne dit pas si un chiffre est bon ou mauvais : aucun seuil, aucun jugement.",
   "source": "docs/ratios.md"
  },
  {
   "texte": "Petits échantillons : 28 rapports de mise au point, 28 de test ; 224 chiffres clés vérifiés à la main sur 8 rapports.",
   "source": "docs/evaluation.md"
  }
 ]
};
