# TP 01 : Decouvrir la boite a outils MLOps

**Module :** Deploiement d'applications intelligentes (MLOps)  
**Auteur :** Amjad AAYD (5IASD1, EMSI Rabat, travail individuel)  
**Compte rendu PDF :** [Compte_Rendu_TP01_Amjad_AAYD.pdf](./Compte_Rendu_TP01_Amjad_AAYD.pdf) (une page)  
**Annexe :** [Annexe_TP01_version_detaillee.pdf](./Annexe_TP01_version_detaillee.pdf) (6 pages, avec les captures)

---

## 1. Objectif et contexte

Ce premier TP met en place la chaine d'outils MLOps reutilisee tout au long du module sur un cas fil rouge de detection de fraude bancaire (5 000 transactions synthetiques, dont 568 fraudes soit 11,36 %, variables `montant`, `anciennete`, `freq_24h`, `nuit`, cible binaire `fraude`). Les trois fonctions pratiques couvertes sont :

1. **Suivi des experimentations (MLflow Tracking)** : comparaison de cinq configurations de foret aleatoire (`n_estimators` et `max_depth`).
2. **Registre de modeles et alias (MLflow Model Registry)** : enregistrement de la meilleure execution sous `fraude-tp1` (version 1), attribution de l'alias `production` et rechargement via `models:/fraude-tp1@production`.
3. **Versionnement des donnees (DVC) et automatisation** : creation du pointeur `data/transactions.csv.dvc` (102 octets dans Git) et automatisation de l'execution par `run_tp1.ps1`.

---

## 2. Contenu du dossier et reproduction

```text
TP01-decouverte-boite-a-outils-mlops/
├── donnees.py                           # Generation du jeu synthetique (seed 7)
├── src/train.py                         # Entrainement instrumente avec MLflow autolog
├── run_tp1.ps1                          # Script PowerShell rejouant le TP complet
├── data/
│   ├── transactions.csv                 # Jeu de 5 000 transactions (85 902 octets)
│   └── transactions.csv.dvc             # Pointeur DVC (102 octets, MD5 cf9f6f86...)
├── captures/                            # Captures MLflow (comparaison, F1, registre)
├── requirements.txt
├── Compte_Rendu_TP01_Amjad_AAYD.pdf     # Compte rendu d'une page : les cinq reponses
└── Annexe_TP01_version_detaillee.pdf    # Version longue avec captures et references
```

Dans le depot de travail, le CSV etait ignore par Git et seul le pointeur `.dvc` etait suivi. Il est ajoute ici, avec ses octets d'origine, pour pouvoir relancer le TP sans acces au stockage DVC local.

Commandes principales (Windows PowerShell, serveur MLflow actif sur `http://127.0.0.1:5000`) :

```powershell
python -m pip install -r requirements.txt
mlflow server --host 127.0.0.1 --port 5000
.\run_tp1.ps1
```

---

## 3. Resultats mesures

Experience MLflow : `tp1-decouverte` (decoupage 75 % / 25 %, `random_state=42`, Python 3.12.10, MLflow 3.16.1, DVC 3.67.1).

| Run | `n_estimators` | `max_depth` | F1 test | Duree du run | Statut |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `rf-100-4` | 100 | 4 | 0,6634 | 10,512 s | Compare |
| `rf-200-8` | 200 | 8 | 0,8549 | 11,969 s | Compare |
| `rf-300-12` | 300 | 12 | 0,8636 | 12,921 s | Compare |
| **`rf-500-16`** | **500** | **16** | **0,8669** | **14,481 s** | **Retenu (`fraude-tp1` v1, `@production`)** |
| `rf-600-24` | 600 | 24 | 0,8636 | 15,083 s | Compare |

Test de rechargement par alias (`models:/fraude-tp1@production`) sur la transaction `montant=8500.0, anciennete=3, freq_24h=9, nuit=1` : prediction `[1]` (transaction suspecte).

---

## 4. Captures d'execution

### Comparaison des cinq executions dans MLflow

![Comparaison des cinq executions MLflow](captures/01_mlflow_comparison_overview.png)

### Visualisation comparative du score F1

![Visualisation F1 dans MLflow](captures/02_mlflow_f1_visualization.png)

### Registre MLflow (`fraude-tp1` version 1 et alias `production`)

![Registre MLflow fraude-tp1 alias production](captures/03_mlflow_model_registry.png)

---

## 5. Reponses aux questions du compte rendu

1. **Difference entre un parametre et une metrique dans MLflow (avec exemple) :**  
   Un parametre est un reglage choisi avant l'entrainement (exemple : `n_estimators=500`, `max_depth=16`). Une metrique est un resultat mesure pendant ou apres l'entrainement (exemple : `f1_test=0.8669`). MLflow enregistre les deux dans un meme run pour relier chaque score a la configuration qui l'a produit.

2. **Deux executions ont un F1 tres proche mais des durees tres differentes : laquelle promouvoir ?**  
   A qualite quasi identique et sans autre critere defavorable, on choisit le modele le moins couteux. Ici, `rf-300-12` et `rf-600-24` obtiennent le meme F1 arrondi (0,8636), mais durent respectivement 12,921 s et 15,083 s : `rf-300-12` est donc preferable entre ces deux essais. Dans le TP, `rf-500-16` a ete retenu pour son F1 maximal (0,8669). La duree MLflow couvre le run complet (y compris la journalisation) et ne mesure pas directement la latence d'inference.

3. **A quoi sert l'alias `production` plutot que le numero de version dans le code du service d'inference ?**  
   En utilisant l'URI `models:/fraude-tp1@production`, le service d'inference reste decouple du numero de version. Promouvoir une nouvelle version ou effectuer un retour arriere consiste a deplacer l'alias dans le registre sans modifier le code client.

4. **Que contient le fichier `.dvc`, et pourquoi Git ne doit-il pas suivre le CSV lui-meme ?**  
   `data/transactions.csv.dvc` (102 octets) stocke uniquement les metadonnees du fichier : empreinte MD5 (`cf9f6f86c141e7df32c61715c493483f`), taille (`85902` octets), algorithme de hachage et chemin relatif. Git versionne ce pointeur leger tandis que DVC gere le fichier de donnees reel, ce qui evite de gonfler durablement l'historique Git a chaque nouvelle version du jeu de donnees.

5. **Deux informations supplementaires a journaliser pour garantir une vraie reproductibilite :**  
   Il faut journaliser le **commit Git exact** du code execute (ici `77db991`), les **versions exactes des dependances** (Python 3.12.10, MLflow 3.16.1, DVC 3.67.1, scikit-learn, pandas), ainsi que la **reference de version des donnees** (empreinte MD5/.dvc) et les **graines aleatoires** (7 pour la generation, 42 pour le split et la foret).
