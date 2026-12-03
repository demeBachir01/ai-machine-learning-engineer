# ImmoAnalyse — Module 2 : préparation des données

Tout relancer de bout en bout : `python run_pipeline.py` (exécute le notebook, régénère toutes les sorties et le modèle, puis lance les tests).

## Architecture
| Chemin | Contenu |
|---|---|
| `sources/` | 5 sources brutes (**jamais modifiées**, empreintes SHA-256 vérifiées) |
| `referentiels/` | géographie, catégories, dictionnaire, règles métier (**jamais modifiés**) |
| `sortie/` | `donnees_propres.csv`, `quarantine.csv`, `avertissements.csv`, `rapport_qualite.md` (6 mesures) |
| `notebooks/02_preparation_analyse.ipynb` | notebook exécutable de bout en bout (comp 1 à 9) |
| `models/pipeline_preparation.joblib` | pipeline sérialisé (ajusté sur le train) |
| `reports/dictionnaire_features.csv` | variables documentées (retenues, exclues, rejetées) |
| `reports/figures/` | V1 à V6 (restitution), F6, F9 et figures diagnostiques `diag_*` |
| `reports/*.csv` | tableaux : types, features, fuites, audit, preuve du nettoyage, split, doublons probables, intégrité |
| `docs/justifications.md` | registre des décisions, chacune avec sa preuve chiffrée |
| `docs/rapport_final.md` / `.html` | rapport final en 7 parties (le .html embarque les figures) |
| `docs/pipeline.md` | structure, ordre des étapes, rechargement |
| `docs/preparation_soutenance.md` | réponses chiffrées aux questions de la fiche 11 |
| `src/` | `nettoyage.py`, `preparation.py` (fonctions déterministes, testées) |
| `tests/` | 8 tests unitaires (`pytest tests`) |
