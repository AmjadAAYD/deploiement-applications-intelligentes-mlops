# TP 03 : Enregistrer modeles et artefacts dans MLflow

**Module :** Deploiement d'applications intelligentes (MLOps)  
**Auteur :** Amjad AAYD (5IASD1, EMSI Rabat, travail individuel)  
**Compte rendu PDF :** [Compte_Rendu_TP03_Amjad_AAYD.pdf](./Compte_Rendu_TP03_Amjad_AAYD.pdf)

---

## 1. Objectif et protocole

Ce TP traite le packaging complet d'un modele dans MLflow afin qu'il reste exploitable et auditable plusieurs mois apres son entrainement :

- Journalisation complete des parametres, metriques (`f1`, `precision`, `recall`, `roc_auc`), tags de tracabilite (`auteur`, `commit`, `jeu_de_donnees`) et artefacts (`confusion.png`, `importances.json`).
- Packaging du modele avec signature d'entree/sortie et specification d'environnement (`MLmodel`, `conda.yaml`, `python_env.yaml`, `requirements.txt`, exemples JSON).
- Enregistrement de trois versions dans le registre `fraude`, gestion du cycle de vie via les alias `production` et `staging`, demonstration du retour arriere sans modification de code.
- Exposition du modele promu en HTTP via `mlflow models serve` et verification de la protection offerte par la signature sur une requete invalide.

---

## 2. Contenu du dossier et reproduction

```text
TP03-enregistrer-modeles-et-artefacts-mlflow/
├── src/
│   ├── train_complet.py                # Entrainement + tags + artefacts + signature
│   ├── enregistrer_versions.py         # Enregistre les trois runs dans le registre fraude
│   └── rollback.py                     # Alias production : v1 -> v2 -> v1
├── artefacts/
│   ├── confusion.png                   # Matrice de confusion du run rf-500-16
│   └── importances.json                # Importances globales des variables
├── package_metadata/
│   ├── MLmodel                         # Flavors, signature et metadonnees
│   ├── conda.yaml
│   ├── python_env.yaml
│   ├── requirements.txt
│   ├── input_example.json
│   └── serving_input_example.json
├── preuves/
│   ├── preuves_mlflow.json             # Extraction complete des runs et alias
│   ├── trace_rollback_relance.txt      # Retour arriere v2 -> v1, rejoue le 23/12/2026
│   └── traces_http.txt                 # Reponses completes HTTP 200 et HTTP 400
├── requirements.txt
├── captures/                           # 7 captures (MLflow, registre, HTTP)
│   └── relance/                        # curl et retour arriere dans PowerShell (23/12/2026)
└── Compte_Rendu_TP03_Amjad_AAYD.pdf    # Compte rendu avec captures
```

Entrainement (deux arguments : nombre d'arbres et profondeur ; donnees v1 du TP 02) :

```powershell
python -m pip install -r requirements.txt
$env:MLFLOW_TRACKING_URI = "http://127.0.0.1:5000"
mkdir data
Copy-Item ../TP02-pipeline-mlops-simple/data/transactions.csv data/
python src/train_complet.py 500 16
python src/train_complet.py 300 12
python src/train_complet.py 200 8
python src/enregistrer_versions.py
python src/rollback.py
```

Commandes de service HTTP (serveur MLflow actif sur le port 5000) :

```powershell
$env:MLFLOW_TRACKING_URI = "http://127.0.0.1:5000"
mlflow models serve -m "models:/fraude@production" --host 127.0.0.1 -p 8000 --env-manager local
```

---

## 3. Resultats mesures

Experience MLflow : `tp3-registre` (`data/transactions.csv`, split 75 % / 25 %, `random_state=42`, commit `77db991`).

| Version | Run | Arbres / profondeur | F1 | Precision | Rappel | ROC AUC | Alias final |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **1** | `rf-500-16` | 500 / 16 | **0,866920** | 0,883721 | 0,850746 | 0,987191 | **`production`** |
| **2** | `rf-300-12` | 300 / 12 | 0,863636 | 0,876923 | 0,850746 | 0,988418 | **`staging`** |
| **3** | `rf-200-8` | 200 / 8 | 0,854902 | 0,900826 | 0,813433 | 0,988542 | Aucun |

### Importances globales des variables (`rf-500-16`)

| Variable | `montant` | `anciennete` | `freq_24h` | `nuit` |
| :--- | :---: | :---: | :---: | :---: |
| Importance | 0,4789 | 0,2370 | 0,1915 | 0,0926 |

### Retour arriere et tests HTTP (`/invocations`)

- **Rollback par alias :** deplacement de `production` de la version 1 vers la version 2 (`Before rollback - version: 2 -> [1]`), puis restauration vers la version 1 (`After rollback - version: 1 -> [1]`) sans modifier le code client. Rejoue le 23/12/2026 avec `src/rollback.py` : meme resultat, voir [la trace](preuves/trace_rollback_relance.txt).
- **Requete valide (HTTP 200) :** `{"dataframe_records": [{"montant": 8500.0, "anciennete": 3, "freq_24h": 9, "nuit": 1}]}` -> `{"predictions": [1]}`.
- **Requete invalide (HTTP 400) :** colonne `nuit` omise -> `INVALID_PARAMETER_VALUE` / `SCHEMA_ENFORCEMENT_FAILED` : `Model is missing inputs ['nuit']`.

---

## 4. Captures d'execution

### Metriques, tags et artefacts du run `rf-500-16`

![Metriques du run rf-500-16](captures/01_run_metrics.jpg)

![Artefacts confusion.png et importances.json](captures/02_artifacts_confusion.jpg)

### Modele package (`MLmodel` et signature)

![Paquet du modele MLflow](captures/04_model_package.jpg)

### Registre MLflow : trois versions et alias `production` / `staging`

![Registre MLflow et alias](captures/03_registry_aliases.jpg)

![Version 1 avec alias production](captures/06_production_v1.jpg)

![Version 2 avec alias staging](captures/07_staging_v2.jpg)

### Preuves des appels HTTP 200 et HTTP 400

![Reponses HTTP valide et invalide](captures/05_http_tests.jpg)

Les memes appels avec `curl.exe`, puis le retour arriere, relances le 23/12/2026 dans PowerShell :

![curl : 200 puis 400 SCHEMA_ENFORCEMENT_FAILED](captures/relance/appels_http.png)

![Retour arriere : version 1, 2, puis 1](captures/relance/rollback.png)

---

## 5. Reponses aux cinq questions du compte rendu

1. **Trois elements contenus dans le dossier `model` en plus du fichier serialise, et leur utilite :**  
   - `MLmodel` : decrit les flavors (`python_function`, `sklearn`), le chemin du binaire et la signature (noms et types des colonnes d'entree/sortie).  
   - `requirements.txt` : liste les paquets Python et leurs versions exactes pour reconstruire l'environnement.  
   - `python_env.yaml` (et `conda.yaml`) : fixe la version de Python et l'environnement d'execution compatible. Les fichiers `input_example.json` et `serving_input_example.json` documentent en plus le format de requete attendu.

2. **Difference entre une version et un alias, et interet de l'alias pour le service d'inference :**  
   Une version est un numero immuable (1, 2, 3) rattache a un run precis. Un alias (`production`, `staging`) est une etiquette mobile qui pointe vers une version. En consommant `models:/fraude@production`, le service n'a pas a changer son URI lors d'une promotion ou d'un retour arriere (il suffit de recharger le modele resolu par l'alias).

3. **Expliquer une decision prise six mois plus tot : quelles informations journalisees mobiliser ?**  
   On remonte de la version servie vers son run MLflow pour retrouver le modele serialise, ses hyperparametres, ses metriques d'evaluation, sa matrice de confusion, son commit Git et la version du jeu de donnees. Pour une decision individuelle precise, il faut en complement journaliser l'identifiant de requete, les valeurs d'entree et l'explication locale (ce qui sera approfondi au TP 08 et au TP 10).

4. **Pourquoi journaliser le commit Git et la version du jeu de donnees comme tags ?**  
   Ils relient chaque modele a son code source exact (`commit=77db991`) et au jeu de donnees utilise (`transactions v1`). En pratique, associer ce tag Git a un pointeur DVC (TP 04) garantit une tracabilite verifiable jusqu'a l'empreinte MD5 des donnees.

5. **Interet de la signature du modele pour l'equipe qui developpera l'API au TP 10 :**  
   La signature constitue un contrat formel partage entre l'equipe Data Science et l'equipe API : noms exacts des colonnes, types attendus (`double`, `long`) et caractere obligatoire. Elle permet de rejeter immediatement les requetes mal formees (HTTP 400/422) avant de lancer une prediction incoherente, tout en etant completee cote API par des bornes metier (Pydantic au TP 10).
