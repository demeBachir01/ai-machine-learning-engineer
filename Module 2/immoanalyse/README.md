<div align="center">

# ImmoAnalyse

### MODULE 02 — PRÉPARATION DES DONNÉES

**De données hétérogènes à un jeu de données fiable, structuré et exploitable.**

<br>

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-Data_Processing-150458?style=flat-square&logo=pandas&logoColor=white)
![Scikit-learn](https://img.shields.io/badge/Scikit--learn-ML_Pipeline-F7931E?style=flat-square&logo=scikitlearn&logoColor=white)
![Jupyter](https://img.shields.io/badge/Jupyter-Notebook-F37626?style=flat-square&logo=jupyter&logoColor=white)
![Pytest](https://img.shields.io/badge/Pytest-Testing-0A9EDC?style=flat-square&logo=pytest&logoColor=white)

<br>

| 5 sources | 3 184 enregistrements initiaux | 8 tests unitaires |
|:---:|:---:|:---:|

</div>

---

## Sommaire

- [01. Présentation](#01--présentation)
- [02. Objectifs](#02--objectifs-du-module)
- [03. Sources de données](#03--sources-de-données)
- [04. Architecture du projet](#04--architecture-du-projet)
- [05. Pipeline de préparation](#05--pipeline-de-préparation)
- [06. Méthodologie de traitement](#06--méthodologie-de-traitement)
- [07. Environnement technique](#07--environnement-technique)
- [08. Installation et exécution](#08--installation-et-exécution)
- [09. Livrables](#09--livrables)
- [10. Perspectives](#10--perspectives)

---

## 01 — Présentation

**ImmoAnalyse** est un projet d'analyse et de préparation de données immobilières synthétiques inspirées du marché immobilier sénégalais.

Ce deuxième module est consacré à la **préparation des données (*Data Preparation*)**. Il intervient après la collecte et l'exploration initiale des différentes sources.

L'enjeu principal consiste à transformer plusieurs jeux de données hétérogènes en un ensemble cohérent, fiable, documenté et exploitable pour les futurs travaux de Data Science et de Machine Learning.

Le module met en œuvre une chaîne de traitement reproductible intégrant le nettoyage, l'harmonisation, les contrôles qualité, la validation métier et la préparation des variables.

### Périmètre du module

| Axe | Description |
|:---|:---|
| Collecte et chargement | Importation des différentes sources |
| Qualité des données | Identification des anomalies et incohérences |
| Nettoyage | Traitement des valeurs manquantes et des doublons |
| Harmonisation | Uniformisation des formats et des référentiels |
| Validation | Application des règles de cohérence métier |
| Préparation | Construction et sauvegarde du pipeline de transformation |
| Documentation | Traçabilité des décisions et restitution des résultats |

---

## 02 — Objectifs du module

L'objectif général est de construire un processus de préparation fiable et reproductible.

Les objectifs spécifiques sont les suivants :

- Charger et structurer plusieurs sources de données hétérogènes.
- Évaluer la qualité des données disponibles.
- Détecter et traiter les valeurs manquantes et les doublons.
- Harmoniser les formats, les types et les valeurs.
- Normaliser les informations géographiques.
- Identifier les incohérences et les valeurs aberrantes.
- Appliquer des règles de validation métier.
- Préparer les variables destinées aux futurs modèles.
- Construire un pipeline de préparation reproductible.
- Documenter les décisions et produire des rapports de qualité.

---

## 03 — Sources de données

Le projet repose sur cinq sources de données immobilières synthétiques présentant des structures, des formats et des niveaux de qualité différents.

### Inventaire des sources

| Source | Format | Volume initial |
|:---|:---:|---:|
| Agence Teranga | XLSX | 640 |
| Historique immobilier | CSV | 528 |
| Notaires | CSV | 410 |
| Particuliers | JSON | 731 |
| Plateforme immobilière SN | CSV | 875 |
| **Total** | | **3 184** |

### Particularités techniques

| Source | Particularités identifiées |
|:---|:---|
| Agence Teranga | Fichier Excel avec feuilles `Annonces` et `Params` |
| Historique immobilier | CSV avec séparateur point-virgule |
| Notaires | CSV avec séparateur virgule |
| Particuliers | Données JSON imbriquées nécessitant une normalisation |
| Plateforme immobilière SN | Particularités d'en-tête et présence de lignes à contrôler |

> **Principe d'intégrité :** les fichiers sources sont conservés dans leur état initial. Les traitements sont effectués sur des structures de travail, sans altérer les données originales.

---

## 04 — Architecture du projet

L'architecture est organisée de manière modulaire afin de séparer les données sources, les référentiels, les traitements, les résultats et les éléments de validation.

### Architecture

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

### Vue d'ensemble de l'architecture

```mermaid
flowchart TB
    A["SOURCES<br/>5 fichiers bruts"]
    B["RÉFÉRENTIELS<br/>Géographie · Catégories · Règles métier"]
    C["NOTEBOOK<br/>02_preparation_analyse.ipynb"]
    D["MODULES PYTHON<br/>src/nettoyage.py<br/>src/preparation.py"]
    E["SORTIES<br/>Dataset propre · Quarantaine<br/>Avertissements"]
    F["MODÈLE<br/>pipeline_preparation.joblib"]
    G["REPORTS & DOCS<br/>Audits · Figures · Justifications"]
    H["TESTS<br/>8 tests unitaires"]

    A --> C
    B --> C
    D <--> C
    C --> E
    C --> F
    C --> G
    C --> H

    style A fill:#EAF2F8,stroke:#2874A6,color:#17365D
    style B fill:#EAF2F8,stroke:#2874A6,color:#17365D
    style C fill:#D6EAF8,stroke:#2874A6,color:#17365D
    style D fill:#E8F8F5,stroke:#148F77,color:#145A32
    style E fill:#E8F8F5,stroke:#148F77,color:#145A32
    style F fill:#FCF3CF,stroke:#B7950B,color:#7D6608
    style G fill:#F4ECF7,stroke:#884EA0,color:#512E5F
    style H fill:#FDEDEC,stroke:#C0392B,color:#78281F
```

### Principes architecturaux

| Principe | Mise en œuvre |
|:---|:---|
| **Intégrité** | Conservation des sources et référentiels originaux, vérification SHA-256. |
| **Modularité** | Séparation des fonctions de nettoyage et de préparation. |
| **Reproductibilité** | Exécution automatisée du pipeline complet. |
| **Traçabilité** | Rapports, audits et justifications chiffrées. |
| **Testabilité** | Fonctions déterministes et tests unitaires. |

---

## 05 — Pipeline de préparation

Le traitement suit une succession d'étapes organisées pour garantir la cohérence et la qualité des données produites.

### Chaîne de traitement

```mermaid
flowchart TD
    A["01 — Sources brutes"]
    B["02 — Vérification SHA-256"]
    C["03 — Chargement et structuration"]
    D["04 — Analyse de la qualité"]
    E["05 — Nettoyage et harmonisation"]
    F["06 — Validation métier"]
    G["07 — Contrôle qualité final"]
    H["08 — Préparation des variables"]
    I["09 — Séparation Train / Test"]
    J["10 — Ajustement du pipeline"]
    K["11 — Sérialisation"]
    L["12 — Rapports et documentation"]

    A --> B --> C --> D --> E --> F --> G --> H --> I --> J --> K --> L

    G --> M["Quarantaine"]
    G --> N["Données propres"]

    style A fill:#EAF2F8,stroke:#2874A6,color:#17365D
    style N fill:#D5F5E3,stroke:#239B56,color:#145A32
    style M fill:#FADBD8,stroke:#C0392B,color:#78281F
    style K fill:#FCF3CF,stroke:#B7950B,color:#7D6608
```

### Résultats du pipeline

Le pipeline produit plusieurs catégories de résultats :

| Catégorie | Résultat |
|:---|:---|
| Données | Dataset nettoyé et harmonisé |
| Contrôle | Quarantaine et avertissements |
| Modélisation | Pipeline de préparation sérialisé |
| Audit | Tableaux de contrôle et preuves |
| Documentation | Rapports et justifications |
| Validation | Résultats des tests unitaires |

---

## 06 — Méthodologie de traitement

### 6.1. Chargement et structuration

- Importation des fichiers CSV, Excel et JSON.
- Gestion des séparateurs et des encodages.
- Normalisation des structures JSON.
- Attribution et harmonisation des noms de colonnes.
- Identification des lignes d'en-tête répétées.

### 6.2. Analyse de la qualité

Les contrôles portent notamment sur :

- Les valeurs manquantes.
- Les doublons.
- Les incohérences de types.
- Les anomalies textuelles.
- Les formats de dates.
- Les incohérences géographiques.
- Les valeurs aberrantes.
- Les violations des règles métier.

### 6.3. Nettoyage et harmonisation

- Uniformisation des formats de dates.
- Normalisation des chaînes de caractères.
- Harmonisation des régions et des villes.
- Standardisation des catégories de biens.
- Conversion et validation des types.
- Traitement des doublons.
- Gestion des valeurs manquantes.

### 6.4. Validation métier

Quelques exemples de règles de cohérence :

| Variable | Règle de validation |
|:---|:---|
| Prix | Strictement positif |
| Surface | Strictement positive |
| Chambres | Valeur non négative |
| Région / Ville | Cohérence géographique |
| Type de bien | Appartenance aux catégories autorisées |
| Date | Respect du format attendu |

Les décisions de nettoyage sont documentées dans `docs/justifications.md` et accompagnées de preuves chiffrées.

---

## 07 — Environnement technique

Les technologies utilisées dans ce module sont les suivantes :

| Technologie | Rôle |
|:---|:---|
| Python | Langage principal |
| Pandas | Manipulation et nettoyage des données |
| NumPy | Calculs numériques |
| Matplotlib | Visualisation |
| Seaborn | Analyse graphique |
| Scikit-learn | Pipelines de transformation |
| Joblib | Sérialisation du pipeline |
| Jupyter Notebook | Expérimentation et orchestration |
| Openpyxl | Lecture Excel |
| Pytest | Tests unitaires |

---

## 08 — Installation et exécution

### Prérequis

- Python 3.10 ou supérieur.
- pip.
- Jupyter Notebook ou JupyterLab.

### 1. Cloner le dépôt

```bash
git clone <URL_DU_DEPOT>
cd ImmoAnalyse
```

### 2. Créer un environnement virtuel

```bash
python -m venv venv
```

**Linux / macOS**

```bash
source venv/bin/activate
```

**Windows**

```bash
venv\Scripts\activate
```

### 3. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 4. Exécuter le pipeline complet

Une seule commande permet de relancer l'intégralité du processus :

```bash
python run_pipeline.py
```

Cette commande :

1. Exécute le notebook `02_preparation_analyse.ipynb`.
2. Relance les différentes étapes de préparation.
3. Régénère les fichiers de sortie.
4. Génère les rapports et les figures.
5. Ajuste et sauvegarde le pipeline de préparation.
6. Sérialise le modèle dans `models/pipeline_preparation.joblib`.
7. Lance les tests unitaires.

> **Point d'entrée principal :** `run_pipeline.py` orchestre l'ensemble du processus. Il permet de reproduire le traitement de bout en bout sans exécuter manuellement chaque étape.

### 5. Exécuter les tests séparément

```bash
pytest tests
```

Le projet comporte **8 tests unitaires** destinés à vérifier le comportement des fonctions de nettoyage et de préparation.

---

## 09 — Livrables

| Livrable | Emplacement |
|:---|:---|
| Dataset propre | `sortie/donnees_propres.csv` |
| Données en quarantaine | `sortie/quarantine.csv` |
| Avertissements | `sortie/avertissements.csv` |
| Rapport qualité | `sortie/rapport_qualite.md` |
| Pipeline sérialisé | `models/pipeline_preparation.joblib` |
| Dictionnaire des features | `reports/dictionnaire_features.csv` |
| Figures et diagnostics | `reports/figures/` |
| Justifications méthodologiques | `docs/justifications.md` |
| Rapport final Markdown | `docs/rapport_final.md` |
| Rapport final HTML | `docs/rapport_final.html` |
| Documentation du pipeline | `docs/pipeline.md` |
| Préparation de la soutenance | `docs/preparation_soutenance.md` |
| Tests unitaires | `tests/` |

---

## 10 — Perspectives

Les données préparées dans ce module constituent la base des prochaines étapes du projet ImmoAnalyse :

- Analyse exploratoire approfondie (*Exploratory Data Analysis*).
- Feature Engineering.
- Analyse des facteurs influençant les prix immobiliers.
- Préparation des variables pour l'apprentissage automatique.
- Développement de modèles de prédiction des prix immobiliers.

---

<div align="center">

### IMMOANALYSE · MODULE 02

**Préparer des données fiables, reproductibles et documentées pour construire des modèles pertinents.**

*Data Preparation · Data Quality · Reproducible Pipeline*

</div>