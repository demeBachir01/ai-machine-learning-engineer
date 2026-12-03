# Pipeline de préparation et de modélisation — ImmoAnalyse

## Vue d'ensemble
```
ligne brute (1 des 5 sources)
   │  src/nettoyage.py::standardiser   (déterministe : conversion prix/surface/date, catégories, mojibake, type de transaction)
   │  src/preparation.py::construire_features   (déterministe : surface, annee, mois, distance, interaction)
   ▼
X = ['categorie', 'type_transaction', 'region', 'surface', 'categorie_x_type']
   │  models/pipeline_preparation.joblib   (apprend sur le TRAIN seulement)
   │     catégories : SimpleImputer(mode) -> OneHotEncoder(handle_unknown='ignore')
   │     type_transaction : SimpleImputer(mode) -> OneHotEncoder(drop='if_binary')
   │     surface : SimpleImputer(médiane) -> log1p -> RobustScaler
   │     modèle : LinearRegression
   ▼
prédiction de log(prix)   ->   prix = exp(prédiction)   (FCFA ; FCFA/mois pour une location)
```

## Pourquoi cet ordre
Imputer en premier : sinon les valeurs manquantes traversent le log et le scaler. Inverser scaler et log ne plante pas mais change le résultat (démontré dans le notebook, comp 9, vérification 1).

## Ce qui est dans le pipeline / hors pipeline
- **Dans le pipeline** (apprend des paramètres) : imputeurs, one-hot, log1p, RobustScaler, modèle.
- **Hors pipeline** (déterministe, aucun paramètre appris) : nettoyage, standardisation des 5 sources, construction des features, log de la cible.

## Reproductibilité
- Graine unique : **42** (split, validation croisée). Le modèle linéaire est déterministe.
- Split relancé : mêmes lignes (True). Deux ajustements successifs : prédictions et coefficients identiques.
- Rechargement testé dans un **autre processus Python** : prédictions identiques.

## Utilisation
```python
import joblib, sys, numpy as np; sys.path.insert(0, "src")
from nettoyage import charger_referentiels
from preparation import preparer_ligne_brute
ref = charger_referentiels("referentiels")
pipe = joblib.load("models/pipeline_preparation.joblib")
X, std = preparer_ligne_brute("agence", ligne_brute_df, ref)   # source : agence, historique, notaires, particuliers, plateforme
prix = np.exp(pipe.predict(X[['categorie', 'type_transaction', 'region', 'surface', 'categorie_x_type']]))
```
Pour `particuliers`, passer `pd.json_normalize([enregistrement_json], sep="_")`.

## Limites d'usage
- Les loyers sont prédits en FCFA par mois, les ventes en FCFA : toujours lire `type_transaction`.
- Une modalité inconnue (nouvelle région, nouvelle catégorie) est ignorée par le one-hot : la prédiction reste possible mais moins précise.
- Une surface manquante est imputée par la médiane du train.
