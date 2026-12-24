# Déploiement d'applications intelligentes (MLOps)

Ce dépôt contient mes travaux pratiques (**TP01 à TP12**) et le **projet de synthèse** du module **Déploiement d'applications intelligentes (MLOps)**, faits en travail individuel en 5e année **Ingénierie des Applications et Science des Données (5IASD1)** à l'**EMSI Rabat**.

- **Étudiant** : Amjad AAYD
- **Filière / Groupe** : 5IASD1, EMSI Rabat
- **Encadrant** : Prof. E. Elgraoui
- **Environnement de référence** : Windows 11, PowerShell, Python 3.12, Docker Desktop, kind / Kubernetes, Node.js, Expo / React Native

---

## Le module

Presque tous les TP utilisent le même cas : la **détection de fraude sur des transactions bancaires** (`montant`, `anciennete`, `freq_24h`, `nuit` -> probabilité de fraude). Le **projet de synthèse** change de sujet et classe les **médicaments remboursables CNOPS** en générique ou princeps.

1. **Bases et traçabilité (TP01 à TP04 et synthèse)** : MLflow Tracking et Registry, DVC, PowerShell, pipeline en trois étapes avec garde-fou, défis performance et coût métier, signature et alias de modèles, versions de données et expériences avec DVC.
2. **AutoML, low-code et orchestration (TP05 à TP07)** : FLAML, Orange et KNIME, puis H2O-3 et FLAML servis par MLflow (latence, panne provoquée), et enfin réentraînement planifié avec Prefect et surveillance avec Node-RED.
3. **Explicabilité, conteneurs et API (TP08 à TP11)** : SHAP, LIME, PDP/ICE, EBM, Fairlearn, Orange Explain et H2O, Docker et Kubernetes (`kind`), API FastAPI sécurisée (8 attaques, 8 protections), et trois clients : **Flask**, **Django** et **React Native / Android**.
4. **Cloud managé (TP12)** : la même chaîne avec les commandes d'Azure Machine Learning (données et environnement versionnés, job YAML, registre, endpoint, bascule bleu/vert, coût), exécutée sur la plateforme locale `amlocal` fournie avec le sujet, sans abonnement Azure.

```mermaid
flowchart LR
    D["Données & DVC (TP01, TP04)"] --> T["Entraînement & AutoML (TP02, TP05, TP06)"]
    T --> R["Registre MLflow (TP03)"]
    R --> O["Orchestration Prefect & Node-RED (TP07)"]
    R --> X["Explicabilité XAI & Équité (TP08)"]
    R --> K["Docker & Kubernetes kind (TP09)"]
    K --> A["API REST FastAPI Sécurisée (TP10)"]
    A --> C["Clients Flask, Django & React Native (TP11)"]
    R --> Z["Azure ML : job, endpoint, bleu/vert (TP12)"]
```

---

## Sommaire des travaux pratiques

Dans chaque dossier : le code, les données légères, les captures (`captures/`), le compte rendu en Markdown (`README.md`) et le même compte rendu en PDF.

| # | Dossier | Thème et outils principaux | Résultats clés | Compte rendu |
|---|---|---|---|---|
| **TP01** | [`TP01-decouverte-boite-a-outils-mlops`](./TP01-decouverte-boite-a-outils-mlops) | Boîte à outils MLOps (MLflow Tracking, Registry, DVC, PowerShell) | `rf-500-16` (`F1 = 0,8669`), alias `@production`, pointeur DVC `102 o` | [Markdown](./TP01-decouverte-boite-a-outils-mlops/README.md) · [PDF](./TP01-decouverte-boite-a-outils-mlops/Compte_Rendu_TP01_Amjad_AAYD.pdf) |
| **TP02** | [`TP02-pipeline-mlops-simple`](./TP02-pipeline-mlops-simple) | Pipeline 3 étapes (`params.yaml`, `MLproject`, garde-fou) + Défis 1 & 2 | `F1 = 0,8636` (refus à `0,2013`), Défi 1 `0,8659` (`1,39 Mo`, `8,87 ms`), coût `-52,9 %` | [Markdown](./TP02-pipeline-mlops-simple/README.md) · [PDF](./TP02-pipeline-mlops-simple/Compte_Rendu_TP02_Amjad_AAYD.pdf) |
| **TP03** | [`TP03-enregistrer-modeles-et-artefacts-mlflow`](./TP03-enregistrer-modeles-et-artefacts-mlflow) | Packaging, signature, registre, alias et service HTTP MLflow | `F1 = 0,8669` (`rf-500-16`), rollback par alias, validation HTTP 200 / 400 | [Markdown](./TP03-enregistrer-modeles-et-artefacts-mlflow/README.md) · [PDF](./TP03-enregistrer-modeles-et-artefacts-mlflow/Compte_Rendu_TP03_Amjad_AAYD.pdf) |
| **Synthèse** | [`TP-synthese-projet-medicaments`](./TP-synthese-projet-medicaments) | Projet Médicaments CNOPS (`data.gov.ma`, ODbL, pipeline MLflow + HTTP) | `GradientBoosting` (`F1 = 0,7947`), ablation `+0,0835`, `GroupShuffleSplit`, 12 captures et 4 figures | [Markdown](./TP-synthese-projet-medicaments/README.md) · [PDF](./TP-synthese-projet-medicaments/Compte_Rendu_Projet_Medicaments_Amjad_AAYD.pdf) |
| **TP04** | [`TP04-versioning-donnees-dvc`](./TP04-versioning-donnees-dvc) | Versioning des données, pipelines reproductibles et `dvc exp` | Versions `v1`/`v2` MD5 vérifiées, cache 100 %, meilleur `F1 = 0,8638` (`depth8`) | [Markdown](./TP04-versioning-donnees-dvc/README.md) · [PDF](./TP04-versioning-donnees-dvc/Compte_Rendu_TP04_Amjad_AAYD.pdf) |
| **TP05** | [`TP05-automl-et-low-code`](./TP05-automl-et-low-code) | AutoML et low-code (FLAML, Orange Data Mining, KNIME) | FLAML `0,8636` (120 s), Orange GB `0,837`, KNIME AutoML XGBoost `0,8426` | [Markdown](./TP05-automl-et-low-code/README.md) · [PDF](./TP05-automl-et-low-code/Compte_Rendu_TP05_Amjad_AAYD.pdf) |
| **TP06** | [`TP06-deployer-modele-automl`](./TP06-deployer-modele-automl) | AutoML et déploiement HTTP (H2O-3 Flow, FLAML, MLflow) | H2O StackedEnsemble `F1 = 0,8623` (`~253 ms`) vs FLAML `F1 = 0,8359` (`11,2 ms`) | [Markdown](./TP06-deployer-modele-automl/README.md) · [PDF](./TP06-deployer-modele-automl/Compte_Rendu_TP06_Amjad_AAYD.pdf) |
| **TP07** | [`TP07-automatiser-workflows-mlops`](./TP07-automatiser-workflows-mlops) | Orchestration et supervision (Prefect 3.9, Node-RED 5.0, DVC) | Garde-fou `F1 >= 0,82` (`Completed` vs `Failed`), cron lundi 06:00, alertes `ECONNREFUSED` | [Markdown](./TP07-automatiser-workflows-mlops/README.md) · [PDF](./TP07-automatiser-workflows-mlops/Compte_Rendu_TP07_Amjad_AAYD.pdf) |
| **TP08** | [`TP08-techniques-xai`](./TP08-techniques-xai) | Explicabilité et équité (SHAP, LIME, PDP/ICE, EBM, Fairlearn, Orange, H2O) | Dossier Mme Benali (`P = 0,8899`), fuite détectée (`63,6%`), `MODEL_CARD.md` | [Markdown](./TP08-techniques-xai/README.md) · [PDF](./TP08-techniques-xai/Compte_Rendu_TP08_Amjad_AAYD.pdf) |
| **TP09** | [`TP09-docker-et-kubernetes`](./TP09-docker-et-kubernetes) | Conteneurisation Docker et déploiement Kubernetes (`kind`) | Cache `1,71 s` vs `226 s`, auto-réparation 4 pods, `0` erreur en rollout/rollback | [Markdown](./TP09-docker-et-kubernetes/README.md) · [PDF](./TP09-docker-et-kubernetes/Compte_Rendu_TP09_Amjad_AAYD.pdf) |
| **TP10** | [`TP10-api-rest-et-securite`](./TP10-api-rest-et-securite) | API REST FastAPI, tests Pytest, benchmarks et audit de sécurité | 5/5 tests, `44 req/s` (`--workers 2`), 8 attaques bloquées sur 8 | [Markdown](./TP10-api-rest-et-securite/README.md) · [PDF](./TP10-api-rest-et-securite/Compte_Rendu_TP10_Amjad_AAYD.pdf) |
| **TP11** | [`TP11-applications-web-et-mobile`](./TP11-applications-web-et-mobile) | Clients Web (Flask, Django) et Mobile (React Native / Expo, Android) | Score `0,8899` identique sur 3 clients, plan de tests 8/8, émulateur `10.0.2.2` | [Markdown](./TP11-applications-web-et-mobile/README.md) · [PDF](./TP11-applications-web-et-mobile/Compte_Rendu_TP11_Amjad_AAYD.pdf) |
| **TP12** | [`TP12-azure-machine-learning`](./TP12-azure-machine-learning) | Azure Machine Learning sur la plateforme locale `amlocal` (job YAML, registre, endpoint, bleu/vert, coûts simulés) | `F1 = 0,8636`, trafic 90/10 mesuré sur 200 requêtes (186 / 14), retour arrière en `0,70 s`, coût simulé `0,0579 $`, tout supprimé | [Markdown](./TP12-azure-machine-learning/README.md) · [PDF](./TP12-azure-machine-learning/Compte_Rendu_TP12_Amjad_AAYD.pdf) |

---

## Organisation du dépôt

Quelques règles suivies dans ce dépôt :

- **Les secrets sont lus dans des fichiers `.env` exclus de Git** : `TP10` et `TP11` fournissent des gabarits `.env.example` (`API_KEY`, `ORIGINES_WEB`, `DJANGO_SECRET_KEY`...). La clé de démonstration du sujet (`cle-app-mobile-tp11`) et une ancienne clé Django de développement restent visibles dans l'historique Git : elles ne doivent plus être utilisées.
- **Aucun environnement virtuel, cache ou base SQLite locale n'est inclus** : `.venv/`, `node_modules/`, `db.sqlite3`, `mlflow.db`, `mlartifacts/` et `__pycache__/` sont filtrés par [`.gitignore`](./.gitignore).
- **Pas de gros binaires** : `model.pkl` et `model.skops` ne sont pas versionnés, les scripts les recréent à partir des CSV (`data/transactions.csv`, `data/brut/medicaments.csv`). Exceptions : les workflows demandés par le TP05 (`fraude-tp5.ows`, `tp5-fraude.knwf`) et le TP08 (`explication-tp8.ows`).
- **Modèle non versionné** : [`outils/generer_modele.py`](./outils/generer_modele.py) recrée la forêt de référence attendue par les TP08 à TP11.
- **Historique** : les TP ont été faits dans un dépôt de travail séparé, puis regroupés ici. L'historique Git de ce dépôt a été remis à plat le 23/12/2026, donc les dates de commit ne sont pas les dates des TP. Les commits cités dans les comptes rendus (`77db991`, `8dc03eb`, `0e3b3f8`) sont ceux du dépôt de travail.
- **Installation** : chaque TP a son `requirements.txt` (dans `fraude-api/`, `tp10-api/` et `api/` pour les TP09 à TP11), avec les versions utilisées. Python 3.12, sauf le TP12 en Python 3.11 (version demandée dans `conda.yml`).
- **Relances du 23/12/2026** : plusieurs étapes ont été rejouées ce jour-là. Leurs captures et journaux portent la mention « relance ». Les messages d'information de MLflow sont retirés de deux journaux (TP06 et TP08).
- **Captures** : elles sont dans `captures/` et reprises dans les `README.md` et les PDF.

---

## Guide rapide de reproduction

### 1. Prérequis généraux

- **Python 3.12** avec `venv` et `pip` (Python 3.11 pour le TP12)
- **Git** et **DVC** (`pip install dvc`) pour les TP01, TP04 et TP07
- **Docker Desktop** et **kind / kubectl** pour les TP09, TP10 et TP11
- **Java 17** pour H2O-3 (TP06 et TP08)
- **Node.js 20+** pour Node-RED (TP07) et l'application mobile Expo / React Native (TP11)
- **`amlocal`**, la plateforme fournie par le professeur, pour le TP12 (elle n'est pas copiée dans ce dépôt)

### 2. Créer un environnement virtuel Python (Windows PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
```

### 3. Reproduire un TP spécifique

Chaque dossier dispose dans son propre `README.md` des commandes exactes d'installation, d'entraînement, de lancement et de vérification. Par exemple :

- **Entraînement et registre MLflow (TP03)** :
  ```powershell
  cd TP03-enregistrer-modeles-et-artefacts-mlflow
  mlflow server --host 127.0.0.1 --port 5000
  mkdir data
  Copy-Item ../TP02-pipeline-mlops-simple/data/transactions.csv data/
  python src/train_complet.py 500 16   # dans un second terminal
  ```
- **API REST sécurisée FastAPI + tests Pytest (TP10)** :
  ```powershell
  cd TP10-api-rest-et-securite/tp10-api
  Copy-Item .env.example .env
  pip install -r requirements-dev.txt
  python ../../outils/generer_modele.py .
  python -m pytest -q
  ```
- **Architecture complète Web + Mobile + Docker (TP11)** :
  ```powershell
  cd TP11-applications-web-et-mobile/api
  Copy-Item .env.example .env
  python ../../outils/generer_modele.py .
  docker build -t fraude-api:tp11 .
  docker run -d --name fraude-tp11 -p 8000:8000 --env-file .env fraude-api:tp11
  ```

---

## Notes de lecture

Points à connaître pour relire ou relancer les TP :

- Les questions des sujets TP01 à TP12 et du projet de synthèse ont toutes une réponse dans le `README.md` du dossier et dans le PDF.
- Aucun certificat privé, aucune base locale et aucun fichier temporaire n'est versionné.
- Le même dossier test sert du modèle local jusqu'aux clients Flask, Django et Android. **Mme Benali** : `montant=1800`, `anciennete=30`, `freq_24h=4`, `nuit=1` -> **`0,8899`**. Le TP08 utilise les données v2 (montants x 1,30) : à 1 800 MAD elle y obtient `0,6738`, et à 2 340 MAD on retrouve `0,8899`.
