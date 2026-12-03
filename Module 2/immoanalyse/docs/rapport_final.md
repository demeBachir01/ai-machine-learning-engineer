# ImmoAnalyse — Rapport final de préparation des données (Module 2)

## 1. Introduction
**Objectif.** Transformer cinq sources hétérogènes d'annonces et de transactions immobilières au Sénégal en un corpus propre, documenté et reproductible, pour prédire `prix` (modélisé en `log(prix)`).

**Corpus.** 5 sources, **3184 lignes** : agence (640, Excel), historique (528, CSV avec mojibake), notaires (410, CSV), particuliers (731, JSON imbriqué), plateforme (875, CSV sans en-tête initial). Données synthétiques.

**Démarche.** Neuf compétences dans l'ordre officiel (types → EDA → nettoyage → restitution → encodage → features → split → anti-fuite → pipeline). Chaque décision est écrite avec sa preuve chiffrée dans `docs/justifications.md`. Les dossiers `sources/` et `referentiels/` n'ont jamais été modifiés (9 empreintes SHA-256 vérifiées au début et à la fin de l'exécution).

**Décisions de cadrage.** (1) On garde **ventes et locations** dans un même modèle ; (2) les features sont créées avant le split, puis mesurées sur le train seul ; (3) le type de transaction d'`agence` est déduit de son statut ; (4) on travaille avec les 640 lignes d'`agence` fournies (la fiche en annonçait 680).

## 2. Compétences 1 et 2 : types, statistiques, EDA
**Types.** `prix` et `surface` sont numériques dans `agence`, du texte dans `historique`/`plateforme`, un mélange nombres/texte/`None` dans `particuliers` (7 prix en texte, 61 `None`). Aucune `date` n'est une vraie date. La conversion crée 18 `NaN` supplémentaires (dates impossibles, « à négocier », « None FCFA », « quatre-vingt »).

**Cible.** Skew du prix des ventes 1.86 → -0.22 après log. Sur le mélange ventes+locations le log laisse un skew de -1.42 (deux échelles : loyer ≈ 0,3 M/mois, vente ≈ 75 M) ; `type_transaction` explique 82 % de la variance de `log(prix)`.

**Insights actionnables de l'EDA.**
1. `surface`/`prix` manquent surtout dans `particuliers` (94 % des surfaces manquantes) : mécanisme aléatoire, quarantaine (règle bloquante), PAS d'indicateur de manque (proxy de source, fuite type 4).
2. Confusion par la catégorie : Spearman global prix~surface = 0.43 mais |rho| moyen DANS les catégories = 0.06 (Pearson global 0.04, intra 0.07) ; la catégorie explique 74 % de la variance de log(prix des ventes) (ANOVA p=0) -> `categorie` = variable prioritaire ; `surface` apporte peu une fois la catégorie connue ; pas de `prix_m2` (fuite type 1).
3. Pas de tendance temporelle détectée (Mann-Kendall p=0.71, relatif p=1.00) -> split aléatoire acceptable (comp 7), à vérifier par source.
4. Ventes et loyers sur des échelles incomparables (≈ 74,565,000 vs 325,000 FCFA/mois) -> les deux sont gardés mais `type_transaction` est indispensable au modèle ; les fourchettes du référentiel ne valent que pour les ventes.
5. Source la plus dégradée : particuliers (18.6 % de lignes bloquées) ; mojibake sur historique, en-tête répété et 15 IDs dupliqués sur plateforme, 5 dates futures (2028-12-01) sur plateforme.

Tests : ANOVA log(prix)~catégorie F = 1228 (p ≈ 0, η² = 0.74) ; Spearman prix~surface 0.43 globalement et 0.06 par catégorie ; Mann-Kendall p = 0.71 ; khi² catégorie×région V de Cramér = 0.07.

## 3. Compétence 3 : nettoyage et les 6 mesures
**Bilan.** 3184 lignes → 3169 après 15 doublons exacts → **2874 conformes (90.7 %) · 109 avec avertissement · 186 en quarantaine**. Mojibake réparé via le référentiel : 118 régions et 141 communes (le caractère `�` est une perte d'information, pas un mauvais encodage). 1274 lignes corrigées et tracées. Aucun prix ni surface imputé.

**Mesure 1 — Taux de manquants par colonne (%) et mécanisme par source**

| source | date (%) | type_transaction (%) | statut (%) | commune (%) | prix (%) | surface (%) |
|---|---|---|---|---|---|---|
| agence | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| historique | 0.0 | 0.0 | 100.0 | 1.5 | 1.9 | 0.0 |
| notaires | 1.5 | 0.0 | 0.0 | 0.0 | 3.4 | 0.0 |
| particuliers | 0.0 | 0.0 | 0.0 | 0.0 | 8.6 | 10.8 |
| plateforme | 0.0 | 0.0 | 0.0 | 0.0 | 0.7 | 0.6 |

| source | champ | % manquant | mécanisme |
|---|---|---|---|
| historique | statut | 100.0 | STRUCTUREL (colonne absente de la source) |
| historique | commune | 1.5 | ALÉATOIRE (quelques lignes) |
| historique | prix | 1.9 | ALÉATOIRE (quelques lignes) |
| notaires | date | 1.5 | ALÉATOIRE (quelques lignes) |
| notaires | prix | 3.4 | ALÉATOIRE (quelques lignes) |
| particuliers | prix | 8.6 | ALÉATOIRE (quelques lignes) |
| particuliers | surface | 10.8 | ALÉATOIRE (quelques lignes) |
| plateforme | prix | 0.7 | ALÉATOIRE (quelques lignes) |
| plateforme | surface | 0.6 | ALÉATOIRE (quelques lignes) |

**Mesure 2 — Doublons exacts (qualité de la source)**

| source | doublons exacts (toutes colonnes) | ids dupliqués | supprimés (contenu identique) |
|---|---|---|---|
| agence | 0 | 0 | 0 |
| historique | 0 | 0 | 0 |
| notaires | 0 | 0 | 0 |
| particuliers | 0 | 0 | 0 |
| plateforme | 15 | 15 | 15 |

**Mesure 3 — Doublons probables (risque de fuite entre sources)**

| mesure | valeur |
|---|---|
| lignes en doublon probable | 12 |
| groupes de doublons probables | 6 |
| dont en conflit de prix (> 20 %) | 6 |
| fusionnés | 0 |

**Mesure 4 — Erreurs de conversion par champ**

| source | champ | convertis (texte->nombre/date) | échecs | NaN créés |
|---|---|---|---|---|
| agence | prix | 0 | 0 | 0 |
| agence | surface | 0 | 0 | 0 |
| agence | date | 298 | 0 | 0 |
| historique | prix | 72 | 0 | 0 |
| historique | surface | 50 | 0 | 0 |
| historique | date | 215 | 0 | 0 |
| notaires | prix | 0 | 0 | 0 |
| notaires | surface | 0 | 0 | 0 |
| notaires | date | 0 | 6 | 6 |
| particuliers | prix | 5 | 2 | 2 |
| particuliers | surface | 0 | 4 | 4 |
| particuliers | date | 446 | 0 | 0 |
| plateforme | prix | 65 | 6 | 6 |
| plateforme | surface | 29 | 0 | 0 |
| plateforme | date | 0 | 0 | 0 |

**Mesure 5 — Corrigés / quarantaine / avertissements**

| source | lignes | corrigées | quarantaine | avertissements | conformes |
|---|---|---|---|---|---|
| agence | 640 | 304 | 9 | 22 | 609 |
| historique | 528 | 425 | 10 | 19 | 499 |
| notaires | 410 | 0 | 20 | 17 | 373 |
| particuliers | 731 | 449 | 136 | 24 | 571 |
| plateforme | 860 | 96 | 11 | 27 | 822 |
| TOTAL | 3169 | 1274 | 186 | 109 | 2874 |

**Mesure 6 — Taux d'enregistrements entièrement conformes**

| mesure | valeur |
|---|---|
| lignes entièrement conformes (donnees_propres) | 90.7 % |
| lignes conservées (propres + avertissements) | 94.1 % |
| lignes en quarantaine | 5.9 % |

Par source : agence 95.2 %, historique 94.5 %, notaires 91.0 %, particuliers 78.1 %, plateforme 95.6 %.

## 4. Compétence 4 : figures de restitution V1 à V6 (sur `donnees_propres.csv`)
### V1 — Distribution de la cible
![V1](../reports/figures/V1_distribution_cible.png)

**Conclusion V1.** Le skew du prix brut vaut 1.81 ; en `log(prix)` il vaut -1.40, mais la distribution reste **bimodale** car un loyer mensuel (médiane 327,500 FCFA) et un prix de vente (médiane 72,790,000 FCFA) n'ont pas la même échelle. Sur les ventes seules : skew 1.77 → -0.23 ; après retrait de l'effet du type de transaction : -0.24.

**Décision reliée.** On modélise `log(prix)` (confirmé par la comp 1). Comme on garde ventes et locations (décision de projet), `type_transaction` est une variable obligatoire du modèle (comp 5).

### V2 — Prix par catégorie
![V2](../reports/figures/V2_prix_par_categorie.png)

**Conclusion V2.** Ratio médiane max / médiane min = **21.7** pour les ventes (Villa 255 M vs Chambre 11.7 M) et 12.0 pour les loyers. Les boîtes restent à l'intérieur des fourchettes du référentiel (les hors-fourchette sont isolés dans `avertissements.csv`).

**Décision reliée.** `categorie` est la variable prioritaire (comp 6) ; elle explique 74 % de la variance de `log(prix)` des ventes (comp 2). Elle sert aussi à contrôler l'effet de composition dans V6.

### V3 — Paradoxe de Simpson
![V3](../reports/figures/V3_simpson_prix_surface.png)

**Conclusion V3.** r global (log-log) = **0.43**, r moyen par catégorie = **0.05** (proche de 0) : paradoxe actif. Nuance : en brut (non log) le r de Pearson global n'est que de 0.03, car la relation est multiplicative ; c'est pourquoi on la lit en log-log, ce qui confirme le Spearman de la comp 2 (0,43 global, 0,06 par catégorie).

**Décision reliée.** Pas de `prix_m2` (il contient la cible : fuite type 1) et pas de `surface` comme feature directe fiable : le lien global vient de la catégorie. `surface` sera testée en CV (comp 6) et gardée seulement pour son sens métier.

### V4 — Corrélations entre numériques
![V4](../reports/figures/V4_correlations.png)

**Conclusion V4.** Paires redondantes (|r| > 0,8) : **0**. VIF max = 1.00 (seuil d'alerte 5). La corrélation prix~surface vaut 0.43 (confusion par la catégorie, voir V3).

**Décision reliée.** Aucune numérique à écarter pour redondance : pas de VIF problématique à traiter en comp 5/6. `distance_dakar_km` n'a qu'une valeur par région (redondante avec `region`) : elle sera tout de même mesurée en CV (comp 6).

### V5 — Preuve du nettoyage
![V5](../reports/figures/V5_preuve_nettoyage.png)

| indicateur | avant nettoyage | après (donnees_propres.csv) |
|---|---|---|
| Prix manquants ou non numériques | 93.0 | 0.0 |
| Surfaces manquantes ou non numériques | 84.0 | 0.0 |
| Prix ou surface ≤ 0 | 9.0 | 0.0 |
| Dates impossibles | 6.0 | 0.0 |
| Dates futures (> 2026-01-15) | 5.0 | 0.0 |
| Ventes hors fourchette de leur catégorie | 80.0 | 0.0 |
| Doublons d'ID | 15.0 | 0.0 |
| Caractères � dans région/commune | 259.0 | 0.0 |
| Libellés de catégorie distincts | 15.0 | 7.0 |
| Libellés de région distincts | 17.0 | 14.0 |
| Libellés de commune distincts | 68.0 | 46.0 |
| Lignes mises en quarantaine (isolées) | 0.0 | 186.0 |
| Taux de lignes entièrement conformes (%) | 54.7 | 90.7 |

**Conclusion V5.** Taux de conformité de **54.7 %** avant (lignes correctes sans aucune intervention) et **90.7 %** après (lignes entièrement conformes livrées) ; le contrôle indépendant du fichier livré valide 100 % des lignes. Prix/surface manquants : 93/84 → 0 ; doublons d'ID : 15 → 0 ; caractères � : 259 → 0 ; libellés de catégorie : 15 → 7. Les 80 ventes hors fourchette sont sorties de `donnees_propres.csv` (et conservées avec avertissement), sans suppression de données.

**Décision reliée.** Prouve que les règles de la comp 3 (quarantaine, normalisation, doublons, mojibake) ont produit un jeu exploitable sans perte silencieuse : 186 lignes isolées dans `quarantine.csv`, chacune avec sa raison.

### V6 — Comparaison des sources
![V6](../reports/figures/V6_comparaison_sources.png)

**Conclusion V6.** Médianes de prix de vente par source : particuliers 61 M, historique 64 M, notaires 78 M, plateforme 78 M, agence 80 M. Alignées (±5 % de la médiane commune) : **agence, notaires, plateforme** ; décalées : **historique, particuliers** (historique -18 %, particuliers -22 %). Mais en prix relatif à la catégorie, toutes les sources valent 0.98 à 1.03 (Kruskal p = 0.82, contre p = 3e-06 en brut) : l'écart vient de la composition (`historique` : 14 % de Chambres et 16 % de Locaux commerciaux contre 5 % et 5 % pour `plateforme` ; `particuliers` : 19 % de Terrains, 14 % de Villas). Les sources diffèrent aussi par le type : part de locations = {'agence': 17.0, 'historique': 0.0, 'notaires': 0.0, 'particuliers': 30.0, 'plateforme': 21.0}, et `historique` ne couvre que 2018-2020. Surface relative : p = 0.51.

**Décision reliée.** Aucune source n'est « structurellement différente » dans ses prix une fois la catégorie connue, donc rien à corriger par source. Mais `historique` (aucune location, 2018-2020, catégories uniformes) et `particuliers` (le plus de rejets) restent des flux particuliers : (comp 5) `source` n'est jamais une feature ; (comp 7) la source est ajoutée à la stratification pour que chaque flux soit représenté dans train, validation et test.

*Cohérence avec la comp 2 : écart relatif maximal entre figures diagnostiques et figures de restitution = 4.4 % : aucun nettoyage abusif.*

## 5. Compétences 5 et 6 : encodage et features
**Encodage.** `categorie` one-hot (7), `type_transaction` binaire, `region` one-hot (14), `surface` log1p + RobustScaler (outliers conservés), `handle_unknown='ignore'` partout. **Exclus** : `commune` (46 modalités, gain mesuré -0.0080), `statut` (fuite type 2 : 1537 lignes ont un statut postérieur à la publication), `source` (identifiant de flux, gain -0.0005). Preuve de non-fuite : médiane du train transformé = 0.0 exactement, celle de la validation = -0.055 ; moyenne de validation = -0.018 (≠ 0).

**Features.** Baseline = `categorie` + `type_transaction` (R² global 0.952, R² intra-type 0.731). Gains mesurés en CV (5 plis) sur le train, une candidate à la fois :

| Candidate | Gain R² intra-type | Décision |
|---|---|---|
| region | -0.0003 | GARDER (neutre, sens métier fort) |
| surface | -0.0005 | GARDER (neutre, sens métier fort) |
| date (annee + mois) | -0.0002 | EXCLURE (neutre, sens métier insuffisant) |
| distance_dakar_km | -0.0001 | EXCLURE (neutre, sens métier insuffisant) |
| categorie_x_type | +0.0163 | GARDER |

**Test de fuite et tests de décision d'encodage :**

| Feature testée | R² CV global | Gain R² intra-type | Alerte |
|---|---|---|---|
| prix_m2 (brut) | 0.9650 | +0.0155 | — |
| log(prix_m2) | 0.9781 | +0.1367 | FUITE (R² > 0,95 et gain intra > +0,10) |
| ratio_prix_fourchette (brut) | 0.9904 | +0.1072 | FUITE (R² > 0,95 et gain intra > +0,10) |
| log(ratio_prix_fourchette) | 1.0000 | +0.2690 | FUITE (R² > 0,95 et gain intra > +0,10) |
| source (one-hot) | 0.9522 | -0.0005 | — |
| commune (one-hot, 46 modalités) | 0.9520 | -0.0080 | — |
| statut (one-hot) | 0.9523 | +0.0016 | — |

![F6](../reports/figures/F6_gain_features.png)

`log(ratio_prix_fourchette)` donne un R² de 1.0000 : c'est le mirage d'une feature qui contient la cible. Le gain n'atteint pas +0,99 comme dans la fiche car la baseline explique déjà 95 % de la variance grâce à `type_transaction` ; le signal se lit dans le R² absolu qui tend vers 1. Features finales : **categorie, type_transaction, region, surface, categorie_x_type**.

## 6. Compétences 7, 8 et 9 : split, anti-fuite, pipeline
**Split.** 70/15/15, graine 42, aléatoire car Mann-Kendall p = 0.54 (pas de tendance), stratifié par categorie x type_transaction x source (strates < 6 lignes regroupées) : tailles {'train': 2085, 'val': 447, 'test': 447}. Écart de proportion de catégorie 0.45 point (seuil 0,5) ; écart par source 0.69 point après ajout de la source (il valait 5.61 sans elle, seuil 2). Relancé : mêmes lignes ; aucun identifiant partagé ; test scellé jusqu'à la comp 9.

**Anti-fuite.** Les quatre types sont audités (`reports/audit_fuites.csv`) : aucune feature ne dépend de `prix` (test mécanique : les features sont identiques sans la colonne), aucune date future, scalers ajustés sur le train, aucune feature ne révèle la source (précision 0.32 contre 0.28 au hasard). Colonnes mono-source (`quartier`, `description`, `date_expiration`, `devise`) retirées avant concaténation. Le R² global de validation (0.953) dépasse 0,95 mais s'explique par `type_transaction` : à l'intérieur d'un type il tombe à 0.77.

**Pipeline.** Imputer → encoder/log → scaler → régression linéaire, sérialisé dans `models/pipeline_preparation.joblib`. Six vérifications réussies : ordre des étapes, fit sur le train seul, reproductibilité, sérialisation et rechargement, une ligne brute par source, cohérence multi-source. Une ligne brute de chacune des 5 sources donne la même prédiction qu'en lot.

| Ensemble | R² global | R² intra-type | R² ventes | R² locations | Erreur relative médiane |
|---|---|---|---|---|---|
| train | 0.956 | 0.759 | 0.756 | 0.761 | 32 % |
| val | 0.953 | 0.775 | 0.746 | 0.803 | 33 % |
| test | 0.951 | 0.717 | 0.721 | 0.713 | 35 % |
| test (baseline) | 0.950 | 0.703 | 0.723 | 0.684 | 34 % |

![F9](../reports/figures/F9_predit_vs_reel_test.png)

## 7. Conclusion : bilan et limites
**Bilan.** Cinq sources hétérogènes sont devenues un corpus de 2874 lignes entièrement conformes (+ 109 signalées, 186 isolées avec leur raison), un pipeline sérialisé et rechargeable, et un modèle dont la performance est stable entre train, validation et test. Le chiffre à communiquer est le **R² intra-type ≈ 0.72** (erreur relative médiane ≈ 35 %), pas le R² global de 0.95, dominé par l'écart loyer/vente.

**Limites reconnues.**
1. `agence` compte 640 lignes au lieu des 680 annoncées.
2. `particuliers` perd 18,6 % de ses lignes (prix ou surface absents) : source sous-représentée.
3. Le type de transaction d'`agence` est **déduit** du statut (Loué/Disponible = location) : vérifié sur les prix, non prouvé.
4. Modèle additif dans le log (+ interaction catégorie × type) ; aucun modèle plus riche n'a été testé : ce module prépare les données.
5. `region` et `surface` sont gardées à gain nul pour leur sens métier : à réévaluer.
6. Doublons probables inter-sources signalés, jamais fusionnés (aucune adresse) ; 2 groupes sur 6 sont répartis sur plusieurs ensembles.
7. Les fourchettes de prix du référentiel ne concernent que les ventes ; pour les loyers seul un contrôle IQR par catégorie est appliqué.
8. Les 4 lignes à date future (2028-12-01) sont exclues de la modélisation mais conservées en avertissement.

*Réponses chiffrées pour la soutenance : `docs/preparation_soutenance.md`.*
