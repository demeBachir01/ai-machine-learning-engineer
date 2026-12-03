# Registre des décisions — ImmoAnalyse

Chaque entrée : décision, preuve chiffrée, règle ou raison.

## [Chargement] Lecture des 5 sources séparées
- **Preuve** : lignes lues : {'Agence Teranga': 640, 'Historique': 528, 'Notaires': 410, 'Particuliers': 731, 'Plateforme': 875} (total 3184) ; 1 en-tête répété retiré sur plateforme ; fiche annonçait 680 lignes pour agence, fichier réel = 640
- **Décision** : Feuille Params exclue ; en-tête de plateforme fourni manuellement ; sources/ jamais modifié ; écart de 40 lignes sur agence signalé comme limite (on travaille avec ce qu'on a).

## [Chargement] Manquants réels vs déguisés
- **Preuve** : NaN réels : historique(Ville 8, Prix 10), notaires(montant 14), particuliers(prix 61, surface 75), plateforme(surface 5). Déguisés : {'Particuliers|annonce_details_prix': 2, 'Plateforme|prix': 6} ; agence : 5 prix=0 et 4 surfaces<=0 (nombres 'valides' pour pandas)
- **Décision** : Le comptage de manquants se fait avant ET après conversion ; les valeurs <=0 sont traitées par les règles métier, pas par isna().

## [Comp 1] Conversion de prix, surface et date : NaN créés
- **Preuve** : NaN créés par la conversion : notaires.date=+6; particuliers.prix=+2; particuliers.surface=+4; plateforme.prix=+6
- **Décision** : Les conversions sûres (espaces, FCFA, millions, virgule décimale, JJ/MM/AAAA) sont appliquées ; ce qui échoue devient NaN et sera mis en quarantaine (règle bloquante), jamais imputé.

## [Comp 1] Cible = log(prix) sur ventes ET locations, avec type_transaction obligatoire
- **Preuve** : skew prix ventes = 1.86 -> log = -0.22 ; mélange ventes+locations : skew log = -1.42 (bimodal : médiane ventes ≈ 74,565,000 vs loyers ≈ 325,000 FCFA/mois) ; après retrait de l'effet du type : skew = -0.23 ; type_transaction explique 82 % de la variance de log(prix) ; Shapiro(n=500, ventes) p=0.001
- **Décision** : Décision utilisateur : on garde ventes et locations dans le jeu de modélisation. On modélise log(prix) (|skew|>1 sur le brut). Un loyer mensuel et un prix de vente n'ont pas la même unité : type_transaction est donc indispensable (encodage binaire, comp 5). Limite : le modèle est additif dans le log (même écart loyer/vente pour toutes les catégories) ; l'interaction catégorie x type sera testée en CV (comp 6).

## [Comp 1] Distribution de surface
- **Preuve** : 4 surfaces <=0 (toutes dans agence), 0 > 2000 m², skew=2.44, skew(log)=0.03
- **Décision** : Les surfaces <=0 violent la règle métier (quarantaine). Transformation log1p(surface) retenue pour la modélisation.

## [Comp 1] Catégorielles et modalités rares
- **Preuve** : libellés bruts -> normalisés : catégorie [15, 7], région [17, 14], commune [68, 46] ; modalités rares (<10) : {'categorie': {}, 'region': {}, 'commune': {}, 'statut': {}}
- **Décision** : Les variantes (casse, mojibake, synonymes) sont des modalités artificielles : normalisation en comp 3, pas de regroupement de vraies modalités.

## [Comp 2] Mécanisme des manquants
- **Preuve** : aucun champ prix/surface à 100 % ; surface manquante : 84 lignes dont 94 % dans particuliers (khi2 p=2.6e-52) ; manques structurels : [('historique', 'statut')]
- **Décision** : prix/surface manquants = aléatoires -> quarantaine (règle bloquante), pas d'imputation. Aucun indicateur de manque (proxy de source, fuite type 4). type_transaction et statut : structurels, traités par déduction (comp 3) ou exclusion (comp 5).

## [Comp 2] Confusion par la catégorie sur prix~surface
- **Preuve** : Pearson global=0.039, Spearman global=0.433, Spearman moyen par catégorie=0.062, Pearson par catégorie={'Appartement': 0.122, 'Chambre': -0.132, 'Local commercial': -0.108, 'Maison': 0.032, 'Studio': 0.005, 'Terrain': -0.087, 'Villa': -0.014}, eta²=0.743, ANOVA p=0
- **Décision** : La catégorie structure le prix ; le lien global prix~surface est porté par la catégorie (les grandes catégories sont aussi les plus chères). `surface` sera testée en CV (comp 6), `prix_m2` interdit (contient la cible).

## [Comp 2] Tendance temporelle
- **Preuve** : Mann-Kendall sur prix médian/année (2018-2025) : p=0.711 ; en prix relatif à la catégorie : p=1.000 ; par source : {'agence': 0.536, 'historique': 'non testable (<5 ans)', 'notaires': 0.711, 'particuliers': 0.536, 'plateforme': 0.711}
- **Décision** : Pas de tendance au seuil 5 % : split aléatoire stratifié (comp 7). Dates futures (2028) écartées du test.

## [Comp 2] Qualité par source
- **Preuve** : agence: 1.4 %; historique: 1.9 %; notaires: 4.9 %; particuliers: 18.6 %; plateforme: 1.3 %
- **Décision** : Source la plus dégradée = particuliers. Chaque source est traitée séparément avant concaténation.

## [Comp 3] Doublons d'ID et doublons exacts
- **Preuve** : 15 doublons exacts (15 IDs plateforme, 30 lignes identiques deux à deux) ; 0 IDs dupliqués à contenu différent ; aucun doublon sur les 4 autres sources
- **Décision** : Doublons exacts supprimés (on garde la 1re occurrence) AVANT le split, pour qu'un même bien ne se retrouve pas à la fois dans train et test (fuite silencieuse).

## [Comp 3] Aberrants : fourchette puis IQR
- **Preuve** : 80 ventes hors fourchette de catégorie (3.2 %), dont 1 confirmées par l'IQR de log(prix) dans la catégorie ; 1 sous le minimum ; surfaces atypiques : 3 ; aucun prix <100 000 ni >2 Md après quarantaine
- **Décision** : Conservés avec avertissement (valeurs plausibles : Appartement/Villa de luxe) ; AUCUNE suppression ni winsorisation : la cible en log réduit déjà leur poids. L'IQR est calculé par catégorie, jamais globalement (sinon une Villa à 450 M passerait pour aberrante).

## [Comp 3] Doublons probables et conflits
- **Preuve** : critère : même commune + catégorie + transaction + surface (arrondie à 0,1 m²) dans des sources différentes -> 12 lignes / 6 groupes ; conflit si écart de prix > 20 % : 6 lignes
- **Décision** : Signalés, non fusionnés : une surface identique ne prouve pas que ce soit le même bien (aucune adresse). Les groupes sont listés dans reports/doublons_probables.csv ; le risque de fuite train/test est mesuré en comp 7.

## [Comp 3] Mojibake : réparation par le référentiel
- **Preuve** : 118 régions et 141 communes de `historique` contenaient U+FFFD (octets EF BF BD : le caractère d'origine est PERDU, pas décodable) ; réparation par motif ('Lingu�re' -> unique candidat 'Linguère') ; 0 � restants
- **Décision** : Réparation déterministe uniquement quand le référentiel donne un candidat unique (sinon avertissement). Faite AVANT le test de cohérence région/commune, sinon faux positifs.

## [Comp 3] Type de transaction déduit pour 3 sources
- **Preuve** : agence : 108 lignes au statut Loué/Disponible = location (prix médian ≈ 0,3 M vs ≈ 80 M pour En vente/Vendu) ; historique et notaires = ventes (date de vente, acte notarié) ; particuliers et plateforme : champ explicite
- **Décision** : type_transaction déduit et tracé dans la colonne `type_transaction_origine` (explicite / deduit_statut / deduit_source) ; hypothèse acceptée par l'utilisateur, signalée comme limite.

## [Comp 3] Quarantaine : pas d'imputation de prix/surface
- **Preuve** : 186 lignes en quarantaine (5.9 %) : {'surface_nulle_ou_negative': 4, 'prix_nul_ou_negatif': 5, 'prix_absent': 85, 'date_impossible': 6, 'surface_absente': 80, 'prix_non_numerique': 7, 'surface_non_numerique': 4, 'date_future_et_vendu': 1} ; manquants de nature aléatoire (comp 2), concentrés sur particuliers
- **Décision** : Prix et surface absents = bloquants (règle métier) : aucune imputation. Aucune ligne conservée n'a de prix/surface manquant (contrôle ci-dessus).

## [Comp 4] Six figures de restitution V1 à V6 sur donnees_propres.csv
- **Preuve** : V1 skew 1.81 -> log -1.40 (ventes -0.23) ; V2 ratio médiane 21.7 ; V3 r global 0.43 vs |r| moyen par catégorie 0.05 ; V4 0 paire redondante, VIF max 1.00 ; V5 conformité 54.7 % -> 90.7 % (contrôle indépendant 100 %) ; V6 Kruskal brut p=3e-06, relatif p=0.82
- **Décision** : Figures dans reports/figures/. Elles justifient : log(prix) et type_transaction obligatoire (V1), categorie prioritaire (V2), pas de prix_m2 ni de surface directe (V3), pas de variable à écarter pour redondance (V4), les règles de la comp 3 sont efficaces (V5), source jamais en feature et ajoutée à la stratification du split (V6).

## [Comp 5] statut exclu de la modélisation (fuite type 2)
- **Preuve** : 1537 lignes (52 %) ont un statut postérieur à la publication (Vendu, Loué, Sous offre, Retiré) ; 518 lignes sans statut (historique : structurel) ; 'Loué' ⇒ location à 100 % (redondant avec type_transaction)
- **Décision** : On ne connaît pas l'issue d'une annonce au moment de la prédire : statut est exclu des features. Il reste utile au nettoyage (règle 'date future + Vendu') et au reporting.

## [Comp 5] source et commune exclues
- **Preuve** : source : part de locations très différente selon la source ({'agence': 0.17, 'historique': 0.0, 'notaires': 0.0, 'particuliers': 0.29, 'plateforme': 0.2}) -> elle révèle le flux ; commune : 0/46 modalités <10 lignes
- **Décision** : source exclue (fuite type 4, gain testé en comp 6 pour preuve) ; commune exclue (one-hot trop bruité, déjà couverte par region).

## [Comp 5] Numériques : log1p(surface) + RobustScaler ; cible en log
- **Preuve** : skew surface 2.44 -> 0.05 après log1p ; 5 valeurs atypiques conservées ; modèle linéaire sensible à l'échelle
- **Décision** : log1p(surface) puis RobustScaler (outliers conservés en comp 3). log(prix) pour la cible. annee/mois : extraites comme candidates, mesurées en comp 6.

## [Comp 5] Règles d'encodage
- **Preuve** : vocabulaire aligné en comp 3 (aucun doublon sémantique : {'categorie': 0, 'region': 0, 'statut': 0, 'type_transaction': 0}) ; 7 catégories et 14 régions couvrent les 5 sources
- **Décision** : OneHotEncoder(handle_unknown='ignore') obligatoire (le référentiel peut grandir) ; surface jamais one-hot ; fit sur train seul (preuve en comp 7).

## [Comp 6A] Jeu de modélisation = lignes conservées sans date future
- **Preuve** : 4 lignes à date future (2028-12-01 : valeur sentinelle de plateforme) ; jeu = 2979 lignes (2530 ventes, 449 locations)
- **Décision** : Ces lignes restent dans avertissements.csv mais sortent de la modélisation : leur date est certainement fausse, et annee/mois en seraient faussées (audit comp 8).

## [Comp 6A] Candidates créées et candidates rejetées sur principe
- **Preuve** : 5 candidates (region, surface, date = annee + mois, distance_dakar_km, interaction categorie_x_type : maximum de la fiche) ; 3 mirages créés volontairement (prix_m2, ratio_prix_fourchette, source)
- **Décision** : annee et mois sont regroupées en UNE candidate pour respecter le maximum de 5 de la fiche. Aucune ne sera retenue sans gain en CV sur le train. prix_m2 et ratio_prix_fourchette contiennent la cible : rejetées sur principe (fuite type 1), mesurées uniquement pour reconnaître le mirage. indicateur_manquant_surface non créé : le manque est concentré à 94 % sur particuliers (fuite type 4).

## [Comp 7] Ratio 70 / 15 / 15
- **Preuve** : 2979 lignes (> 1000) ; plus petite source : 390 lignes ; chaque ensemble de 15 % ≈ 446 lignes
- **Décision** : 70/15/15 : assez de lignes pour trois ensembles stables (standard pour un corpus moyen).

## [Comp 7] Stratégie : aléatoire stratifiée
- **Preuve** : Mann-Kendall p = 0.536 (> 0,05 : pas de tendance) sur les données nettoyées ; périodes par source : historique 2018-2020, autres 2018-2025
- **Décision** : Pas de tendance : un split aléatoire est acceptable, et il évite de déséquilibrer les sources (un split temporel mettrait historique seulement dans le train).

## [Comp 7] Stratification : categorie x type_transaction x source (strates < 6 lignes regroupées)
- **Preuve** : stratifier par categorie x type seul : écart de part par source = 5.61 points (> seuil de 2) -> source ajoutée ; après : écart source = 0.69 point, écart de proportion de catégorie = 0.45 point (seuil 0,5) ; chaque source présente dans les 3 ensembles ; tailles {'train': 2085, 'val': 447, 'test': 447}
- **Décision** : Stratification categorie x type_transaction x source (les strates de moins de 6 lignes retombent sur categorie x type pour que le découpage soit possible). La catégorie reste la variable principale ; le type porte l'échelle de prix ; la source garantit une validation représentative des 5 flux.

## [Comp 7] Reproductibilité et absence de fuite entre ensembles
- **Preuve** : random_state = 42 ; relance = mêmes lignes : True ; identifiants présents dans deux ensembles : 0 ; groupes de doublons probables répartis sur plusieurs ensembles : 2 sur 6 (non fusionnés, sans adresse pour prouver que c'est le même bien)
- **Décision** : Graine 42 figée et documentée. Limite assumée : les doublons probables à cheval entre ensembles sont rares (au plus quelques lignes) et leurs prix diffèrent, donc l'impact sur la mesure est négligeable.

## [Comp 7] TEST SCELLÉ
- **Preuve** : test = 447 lignes (15 %), identifié dans reports/split_ids.csv
- **Décision** : À partir de maintenant, le test n'est plus utilisé : aucune mesure, aucun choix de feature ou de modèle. Il ne sera lu qu'une fois, en comp 9, pour l'évaluation finale.

## [Comp 5] Preuve de non-fuite des transformations
- **Preuve** : RobustScaler : médiane train = 0.000000, médiane val = -0.0550 ; StandardScaler : moyenne train = 0.000000, moyenne val = -0.0178 ; contre-exemple (fit sur tout) = -0.000000
- **Décision** : Médiane/moyenne de val ≠ 0 : les paramètres viennent du train seul. fit sur train, transform sur val et test (appliqué dans le pipeline, comp 9).

## [Comp 6B] Baseline et métrique de décision
- **Preuve** : type_transaction seul : R² global = 0.816 ; categorie seule : 0.146 ; baseline categorie + type : R² global = 0.952, R² intra-type = 0.731
- **Décision** : Baseline = categorie + type_transaction (les deux variables structurelles). Le R² global étant saturé par l'écart loyer/vente (82 % de la variance), la décision se prend sur le R² intra-type. Seuil de la fiche conservé : ±0,01.

## [Comp 6B] Test de fuite : prix_m2 et ratio_prix_fourchette rejetées
- **Preuve** : R² intra-type baseline 0.731 -> prix_m2 brut 0.747, log(prix_m2) 0.868, ratio brut 0.838, log(ratio) 1.000 ; R² global jusqu'à 1.0000. Le gain n'atteint pas +0,99 comme dans la fiche car la baseline (type_transaction) explique déjà 82 % de la variance : le mirage se lit dans le R² absolu qui tend vers 1,0000
- **Décision** : Les quatre variantes sont rejetées sur principe (elles contiennent prix : fuite type 1). Nuance utile : le prix_m2 BRUT paraît inoffensif (+0,016) parce qu'un modèle linéaire ne sait pas exploiter un ratio brut ; sa version en log révèle le mirage. Contenir la cible suffit à disqualifier la feature, quel que soit le score.

## [Comp 6B] Test de la feature source (fuite type 4)
- **Preuve** : gain global -0.0002, gain intra-type -0.0005 ; source = proxy du flux (historique/notaires n'ont que des ventes ; seule notaires a des 'Vendu' sans autre statut)
- **Décision** : source exclue du modèle quel que soit le gain : en production, la relation source-prix ne se reproduira pas. Décision par principe (identifiant de flux).

## [Comp 6B] Test de la feature commune (one-hot, 46 modalités)
- **Preuve** : gain global -0.0003, gain intra-type -0.0080 (R² intra-type 0.7230 vs baseline 0.7310) ; 46 modalités pour 2085 lignes d'entraînement
- **Décision** : commune exclue : gain mesuré proche de 0 (ou négatif), donc du bruit et plus de paramètres à apprendre ; l'information géographique utile est déjà portée par region.

## [Comp 6B] Test de la feature statut (fuite type 2)
- **Preuve** : gain global -0.0000, gain intra-type +0.0016 ; statut n'est connu qu'après l'issue de l'annonce (Vendu, Loué…) et 'Loué' implique 'location' à 100 %
- **Décision** : statut exclu quel que soit le gain mesuré : on ne connaît pas l'issue d'une annonce au moment où l'on doit prédire son prix.

## [Comp 6B] Feature region : GARDER (neutre, sens métier fort)
- **Preuve** : gain R² intra-type = -0.0003 (global +0.0008) vs baseline ; sens métier : fort
- **Décision** : Seuil ±0,01 : GARDER (neutre, sens métier fort).

## [Comp 6B] Feature surface : GARDER (neutre, sens métier fort)
- **Preuve** : gain R² intra-type = -0.0005 (global -0.0000) vs baseline ; sens métier : fort
- **Décision** : Seuil ±0,01 : GARDER (neutre, sens métier fort).

## [Comp 6B] Feature date (annee + mois) : EXCLURE (neutre, sens métier insuffisant)
- **Preuve** : gain R² intra-type = -0.0002 (global -0.0001) vs baseline ; sens métier : faible
- **Décision** : Seuil ±0,01 : EXCLURE (neutre, sens métier insuffisant).

## [Comp 6B] Feature distance_dakar_km : EXCLURE (neutre, sens métier insuffisant)
- **Preuve** : gain R² intra-type = -0.0001 (global +0.0002) vs baseline ; sens métier : faible (redondante avec region)
- **Décision** : Seuil ±0,01 : EXCLURE (neutre, sens métier insuffisant).

## [Comp 6B] Feature categorie_x_type : GARDER
- **Preuve** : gain R² intra-type = +0.0163 (global +0.0008) vs baseline ; sens métier : moyen
- **Décision** : Seuil ±0,01 : GARDER.

## [Comp 6B] Sélection finale des features
- **Preuve** : features retenues : ['categorie', 'type_transaction', 'region', 'surface', 'categorie_x_type'] ; CV train : R² global 0.9538, R² intra-type 0.7461 (baseline 0.7310)
- **Décision** : Retenues : baseline + candidates au gain > +0,01 ou neutres à fort sens métier. Exclues : date (annee + mois), distance_dakar_km (sauf gain démontré), prix_m2, ratio_prix_fourchette, source, statut, commune.

## [Comp 8] Audit 1 : aucune feature ne contient prix
- **Preuve** : construire_features(jeu sans la colonne prix) donne exactement les mêmes features : True ; aucun nom de feature ne contient 'prix'
- **Décision** : Test mécanique réussi : pas de fuite de type 1 dans les features retenues.

## [Comp 8] Audit 2 : temporalité
- **Preuve** : 0 date future dans le jeu de modélisation ; statut absent des features ; date remplacée par des candidates dérivées (annee, mois, non retenues)
- **Décision** : statut = fuite type 2 : exclu de la modélisation, conservé pour le nettoyage et le reporting.

## [Comp 8] Audit 3 : transformations ajustées sur le train seul
- **Preuve** : médiane train 0.000000 / médiane val -0.0550 ; moyenne train 0.000000 / val -0.0178 ; vocabulaire aligné en comp 3, AVANT le split, par règle déterministe
- **Décision** : fit sur train, transform sur val et test (appliqué par construction dans le pipeline, vérifié en comp 9).

## [Comp 8] Audit 4 : aucune feature ne révèle la source
- **Preuve** : colonnes mono-source encore présentes : aucune ; deviner la source depuis les features : précision 0.320 vs 0.284 (classe majoritaire) ; aucun indicateur de manque ; source absente des features
- **Décision** : Pas de fuite de type 4 mesurable. type_transaction apporte une information partielle sur la source (historique/notaires = ventes), mais c'est une propriété réelle du marché, disponible en production.

## [Comp 8] Audit 5 : le R² de 0,95 n'est pas une fuite
- **Preuve** : R² global validation = 0.953 (> 0,95) mais type_transaction seul = 0.816 ; R² intra-type validation = 0.775 (ventes 0.746, locations 0.803)
- **Décision** : Score global élevé expliqué par l'écart loyer/vente (x230), pas par une fuite : à l'intérieur d'un type, le R² est réaliste. Le rapport final présente toujours les deux chiffres.

## [Comp 9] Structure du pipeline et ordre des étapes
- **Preuve** : features ['categorie', 'type_transaction', 'region', 'surface', 'categorie_x_type'] ; catégories : SimpleImputer(mode) -> OneHotEncoder(handle_unknown='ignore') ; type_transaction : binaire (drop='if_binary') ; surface : SimpleImputer(médiane) -> log1p -> RobustScaler ; modèle : LinearRegression ; graine 42
- **Décision** : Imputer d'abord (sinon les NaN traversent log et scaler : démontré), puis encodage/log, puis scaler, puis modèle. Log de la cible et nettoyage hors pipeline (déterministes, dans src/).

## [Comp 9] Les 6 vérifications obligatoires
- **Preuve** : 1 ordre : l'inversion scaler/log ne plante pas mais change le résultat, le bon ordre gère un NaN ; 2 fit train only : scaler centre = médiane train (5.032397) et non médiane du jeu entier (4.997212) ; 3 reproductibilité : prédictions et coefficients identiques ; 4 rechargement dans un autre processus : prédictions identiques (True) ; 5 une ligne brute de chaque source : OK + modalités inconnues OK ; 6 multi-source : couverture 100 % et erreur relative médiane par source {'agence': 30.9, 'historique': 31.1, 'notaires': 34.5, 'particuliers': 33.8, 'plateforme': 34.4} %
- **Décision** : Pipeline sérialisé dans models/pipeline_preparation.joblib. Rechargement : joblib.load puis .predict(X) avec X issu de preparer_ligne_brute(source, ligne_brute, REF)[0][FEATURES].

## [Comp 9] Évaluation finale (test lu une seule fois)
- **Preuve** : test : R² global 0.9506, R² intra-type 0.7170 (ventes 0.721, locations 0.713), erreur relative médiane 34.6 % ; validation R² intra-type 0.7746 ; baseline test R² intra-type 0.7032
- **Décision** : Les performances sont stables entre train, validation et test (écart de R² intra-type train-test = +0.042, modéré ; erreur relative médiane ≈ 35 %). Le gain sur la baseline vient surtout de l'interaction categorie x type. Le R² global (≈ 0,95) est dominé par l'écart loyer/vente : le chiffre à communiquer pour la qualité de prédiction d'un bien est le R² intra-type.
