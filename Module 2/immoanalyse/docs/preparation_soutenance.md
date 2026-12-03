# Préparation de la soutenance — réponses chiffrées

*Toutes les valeurs viennent du notebook exécuté. Règle : répondre en 30 secondes avec un chiffre ET une conséquence. Jamais « c'est la méthode ».*

## Comp 1 — Types et statistiques
1. **Skewness de `prix` avant/après log ?** Ventes : 1.86 → -0.22. Mélange ventes+locations : 1.90 → -1.42 (bimodal : deux échelles).
2. **Médiane plutôt que moyenne ?** La distribution est asymétrique : moyenne/médiane = 1,40 pour les ventes ; la moyenne est tirée par les grosses villas.
3. **QQ-plot ?** Les points de `log(prix)` suivent la droite : la queue de droite est écrasée. Shapiro (n=500) p = 0.001 reste < 0,05 car le test est très sensible : on croise QQ-plot et skew, une normalité parfaite n'est pas le but.
4. **Conséquence d'un champ mal typé ?** Un `prix` en texte ne peut pas entrer dans une médiane ou une régression, et pandas ne lève aucune erreur : la colonne devient `object`. Ex. `particuliers.prix` mélange 663 entiers, 7 chaînes, 61 `None`.
5. **Prix en texte ?** `particuliers` : 7 chaînes (dont 2 « None FCFA »). `plateforme` : colonne lue entièrement en texte, 65 à reformater (« 147.52 millions », espaces) et 6 non convertibles (« à négocier »).

## Comp 2 — EDA
1. **Insights ?** 5 insights chiffrés dans le rapport (section 2), chacun relié à une décision.
2. **Simpson ?** Oui, sur `prix`~`surface` : r global (log-log) 0.43, |r| moyen par catégorie 0.05. Le lien est porté par la catégorie.
3. **Mann-Kendall ?** p = 0.71 (relatif à la catégorie p = 1.00) : pas de tendance → split aléatoire.
4. **Mécanisme des manquants ?** Un champ à 100 % de manque sur une source = structurel (`statut` d'historique) ; sinon aléatoire. 94 % des surfaces manquantes sont dans `particuliers` (khi² p = 3e-52).
5. **Qualité par source ?** % de lignes avec anomalie bloquante, par source (tableau D8 du notebook).
6. **Source la plus dégradée ?** `particuliers` : 18,6 % de ses lignes en quarantaine.

## Comp 3 — Nettoyage
1. **Quarantaine / avertissements par source ?** agence 9Q/22A ; historique 10Q/19A ; notaires 20Q/17A ; particuliers 136Q/24A ; plateforme 11Q/27A (Q = quarantaine, A = avertissements). Total : 186 Q, 109 A, 2874 conformes.
2. **Bloquante vs avertissement ?** Bloquante = la ligne est inutilisable (prix/surface absent ou ≤ 0, date impossible, date future + vendu, id absent) → quarantaine. Avertissement = valeur atypique mais plausible, conservée et signalée.
3. **Indicateur de manque ?** Non : 94 % des surfaces manquantes sont dans `particuliers`, l'indicateur serait un proxy de source (fuite type 4).
4. **Sort d'un outlier ?** Fourchette de SA catégorie d'abord (jamais la fourchette globale), puis IQR de `log(prix)` dans la catégorie : 80 ventes hors fourchette, 1 confirmée par l'IQR → conservées avec avertissement.
5. **Doublon probable ?** Même commune + catégorie + transaction + surface dans des sources différentes : 12 lignes / 6 groupes (6 en conflit de prix). **Fusion : non**, aucune adresse pour prouver que c'est le même bien.
6. **Mojibake ?** Octets `EF BF BD` (U+FFFD) : le caractère d'origine est perdu, impossible à décoder. Réparation par motif contre le référentiel quand le candidat est unique : 118 régions, 141 communes. À faire **avant** le test de cohérence région/commune et toute jointure, sinon `Lingu�re` ≠ `Linguère` et les faux positifs explosent.
7. **Header dupliqué de `plateforme` ?** Le fichier n'a pas d'en-tête en 1re ligne ; j'ai fourni les noms de colonnes puis filtré la ligne `ref_plateforme` en plein fichier (1 ligne).
8. **IDs dupliqués de `plateforme` ?** 15 IDs, tous à contenu **identique** : doublons exacts, 1 ligne conservée ; 0 conflit à arbitrer.
9. **Agence, surfaces négatives ?** 4 lignes en quarantaine : AGT-00826 (-30.0 m²), AGT-01065 (-25.0 m²), AGT-01238 (-30.0 m²), AGT-01356 (-12.0 m²).
- **Piège — pourquoi ne pas supprimer toutes les lignes avec manquants ?** Perte massive et biais : les manquants sont concentrés sur une source (`particuliers` perd déjà 18,6 %).
- **Piège — pourquoi pas la feuille `Params` ?** C'est de la métadonnée (date d'export), pas une annonce : elle corromprait le corpus.

## Comp 4 — Restitution
1. **Diagnostic vs restitution ?** Diagnostic = données brutes, pour décider ; restitution = données propres (`donnees_propres.csv`), pour prouver.
2. **Figure qui justifie `log(prix)` ?** V1 : skew 1.81 → -1.40 (ventes -0.23).
3. **Preuve du nettoyage ?** V5 : conformité 54.7 % → 90.7 %, doublons d'ID 15 → 0, caractères � 259 → 0, contrôle indépendant du fichier livré 100 %.
4. **V6 : sources alignées ?** En brut non (Kruskal p = 3e-06) ; une fois la catégorie contrôlée oui (p = 0.82). L'écart vient du mélange de catégories ; d'où `source` jamais en feature (comp 5) et ajoutée à la stratification (comp 7).

## Comp 5 — Encodage
1. **One-hot pour `categorie` ?** Pas d'ordre naturel entre Villa et Terrain : un label encoding inventerait une distance.
2. **`statut` ?** Exclu : postérieur à la publication (1537 lignes), 100 % vide pour historique, « Loué » ⇒ location. Fuite type 2.
3. **`source` ?** Exclue : identifiant de flux, pas une caractéristique du bien. Gain mesuré -0.0005.
4. **`commune` ?** Exclue : 46 modalités, gain mesuré **-0.0080** en CV (bruit).
5. **Preuve de non-fuite ?** Médiane du train transformé = 0.0 exactement, médiane de la validation = -0.055 ≠ 0 ; contre-exemple : un fit sur tout le jeu donne une moyenne de 0 exact.
6. **`handle_unknown='ignore'` ?** Le référentiel peut grandir : une nouvelle région ne doit pas faire planter la production (testé).
- **Piège — pourquoi ne pas one-hot `commune` ?** 46 modalités pour 2085 lignes d'entraînement, gain mesuré -0.0080.
- **Piège — pourquoi pas `source` ?** Elle corrèle avec le prix seulement parce que les flux n'ont pas le même mélange de catégories et de transactions ; en production cette relation ne se reproduira pas.

## Comp 6 — Features
1. **Créées ?** 5 candidates : region, surface, date (annee+mois), distance_dakar_km, categorie_x_type ; 3 mirages créés pour le test (prix_m2, ratio_prix_fourchette, source).
2. **Exclues ?** date, distance_dakar_km (gain nul), prix_m2, ratio (fuite), source, statut, commune.
3. **Meilleure candidate ?** `categorie_x_type` : +0.0163 de R² intra-type.
4. **`prix_m2` ?** log(prix_m2) fait passer le R² intra-type de 0.731 à 0.868 et `log(ratio_prix_fourchette)` à 1.0000 (R² global 1.0000) : **fuite de type 1**, elle contient la cible. Le gain n'est pas +0,99 car la baseline est déjà à 0,95 grâce à `type_transaction`.
5. **`source` ?** Gain -0.0005 ; exclue par principe (fuite **type 4**).
6. **Mesure du gain ?** CV à 5 plis sur le train, une feature à la fois ajoutée à la baseline, seuil ±0,01 sur le R² intra-type.
- **Piège — « R² de 0,99, excellent ? »** Non, signal d'alarme : une feature contient probablement `prix` (c'est le cas de `log(ratio_prix_fourchette)` : 1,0000). Notre R² global de 0,95 s'explique par `type_transaction` ; à l'intérieur d'un type il est de 0.72.

## Comp 7 — Split
1. **Ratio ?** 70/15/15 : 2979 lignes (> 1000), assez pour trois ensembles stables.
2. **Aléatoire ou temporel ?** Aléatoire : Mann-Kendall p = 0.54, pas de tendance.
3. **Test scellé ?** Aucune mesure ni décision sur le test avant la comp 9 ; il n'est lu qu'une fois pour l'évaluation finale (liste dans `reports/split_ids.csv`).
4. **Stratifier par `categorie` ?** Variable principale (74 % de la variance) : écart de proportion entre ensembles 0.45 point (seuil 0,5).
5. **5 sources représentées ?** Écart par source 0.69 point ; il valait 5.61 avec la catégorie seule, d'où l'ajout de la source (strates < 6 lignes regroupées).
6. **Relance identique ?** Oui, `random_state=42` : mêmes lignes (vérifié).
- **Piège — sources de périodes différentes ?** Un split aléatoire reste correct si Mann-Kendall ne détecte pas de tendance (p = 0.54) ; vérifié par source ; `historique` ne couvre que 2018-2020.

## Comp 8 — Anti-fuite
1. **4 types + exemple ?** Type 1 : `prix_m2`, `ratio_prix_fourchette`. Type 2 : `statut`. Type 3 : scaler/one-hot ajusté sur tout le jeu (contre-exemple montré). Type 4 : `source`, `quartier`, `description`, indicateur de manque.
2. **Fuite de type 2 ?** `statut` (Vendu, Loué…) : exclue.
3. **Scaler non fitté sur tout ?** Le centre appris par le RobustScaler = médiane du TRAIN, ≠ médiane du jeu entier (vérifié en comp 9).
4. **Type 4 ?** Une feature qui révèle la source ; prévention : retirer les colonnes mono-source avant concaténation ; mesure : deviner la source depuis les features donne 0.32 contre 0.28 au hasard.
5. **Détecter sans voir ?** Test du score : R² > 0,95 sur de l'immobilier est suspect ; on teste les features une à une et on regarde le gain.
6. **`date_expiration`, `quartier`, `description` ?** Elles n'existent que dans `plateforme` : elles révèlent la source (et `date_expiration` est postérieure).

## Comp 9 — Pipeline
1. **Dans le pipeline ?** Imputeurs, one-hot, log1p, RobustScaler, régression.
2. **Hors pipeline ?** Nettoyage, standardisation des 5 sources, construction des features (déterministes, aucun paramètre appris), log de la cible.
3. **Reproductible ?** Graine 42 ; deux ajustements → prédictions et coefficients identiques ; split identique ; rechargement dans un autre processus → prédictions identiques.
4. **Nouvelle modalité en production ?** `handle_unknown='ignore'` : prédiction possible, moins précise (testé avec « Château » et une région inconnue).
5. **Sérialisation ?** `joblib.dump` → `models/pipeline_preparation.joblib`, rechargé et vérifié.
6. **`particuliers` (JSON) vs `plateforme` (CSV) ?** Même fonction `preparer_ligne_brute(source, ligne, REF)` : `json_normalize` pour le JSON, noms de colonnes fournis pour le CSV ; les deux produisent les mêmes colonnes en entrée du pipeline (vérifié avec une ligne de chaque source).

## Questions transverses
1. **Décision la plus hésitante ?** Garder ventes et locations ensemble : cela impose `type_transaction` et rend le R² global trompeur (0,95).
2. **Que changer ?** Entraîner deux modèles séparés (ventes / locations) ou afficher d'emblée le R² intra-type.
3. **Limite principale ?** L'écart loyer/vente ; le R² intra-type (0.72) est le vrai niveau de qualité.
4. **Avec deux fois plus de temps ?** Tester un modèle non linéaire, obtenir les 40 lignes manquantes d'`agence`, vérifier le type de transaction d'`agence` à la source.
5. **Hypothèse la plus fragile ?** Le type de transaction d'`agence` déduit du statut.
6. **5 sources sans perdre le fil ?** Un schéma commun, une table `CARTE` de correspondance de colonnes, une colonne `source`, un registre de décisions (`justifications.md`) alimenté au fil de l'eau.

## Limites à reconnaître spontanément
`agence` = 640 lignes (680 annoncées) ; `particuliers` perd 18,6 % ; type d'`agence` déduit ; doublons probables non fusionnés (2 groupes sur 6 à cheval entre ensembles) ; `region` et `surface` gardées à gain nul ; modèle linéaire seulement.
