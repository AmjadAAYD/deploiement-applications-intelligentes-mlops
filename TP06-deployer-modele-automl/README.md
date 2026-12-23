# TP 06 : Creer et deployer un modele via une plateforme AutoML (H2O-3 et FLAML)

**Module :** Deploiement d'applications intelligentes (MLOps)  
**Auteur :** Amjad AAYD (5IASD1, EMSI Rabat, travail individuel)  
**Compte rendu PDF :** [Compte_Rendu_TP06_Amjad_AAYD.pdf](./Compte_Rendu_TP06_Amjad_AAYD.pdf)

---

## 1. Objectif et environnement

Ce TP deploie un cycle AutoML complet en local avec des outils open source, sans compte cloud :

1. Demarrer la plateforme **H2O-3 (3.46.0.12, Java 17.0.20)** et son interface web **H2O Flow** (`http://127.0.0.1:54321`), lancer une recherche AutoML bornee (`max_models=10`, `seed=42`, Deep Learning exclu), explorer le leaderboard et l'importance des variables, puis enregistrer le leader (`StackedEnsemble_AllModels`) dans MLflow (`fraude-h2o@production`) et le servir en HTTP.
2. Reproduire la meme chaine avec **FLAML (2.7.0, 25 essais, graine 42)**, serialiser l'estimateur Python autonome avec `cloudpickle` (`fraude-flaml@production`) et mesurer la latence HTTP sur 50 appels apres chauffe.
3. Provoquer une **panne controlee** en arretant le serveur H2O pour observer la difference d'architecture entre un wrapper dependant d'un serveur Java (HTTP 400 `H2OKeyNotFoundArgumentException`) et un modele Python autonome (HTTP 200 maintenu).

---

## 2. Contenu du dossier

```text
TP06-deployer-modele-automl/
├── src/
│   ├── h2o_automl.py                   # Recherche H2O-3, suivi et enregistrement MLflow
│   ├── flaml_automl.py                 # Recherche FLAML autonome + cloudpickle
│   ├── client.py                       # Client HTTP de controle et mesure de latence (50 appels)
│   └── sonde.py                        # Sonde de sante : une vraie prediction par service
├── reports/
│   └── tp6_comparaison.md              # Tableau comparatif Manuel vs H2O vs FLAML
├── preuves/                            # Leaderboard CSV, journaux HTTP, panne/reprise JSON/TXT
├── captures/                           # 7 captures (H2O Flow, MLflow Registry, client, panne)
│   └── relance/                        # 3 captures PowerShell (23/12/2026)
└── Compte_Rendu_TP06_Amjad_AAYD.pdf    # Compte rendu avec captures
```

---

## 3. Resultats mesures

### Comparaison multi-axes (Manuel TP 03 vs H2O AutoML vs FLAML)

| Critere | Manuel (TP 03) | H2O-3 AutoML | FLAML |
| :--- | :--- | :--- | :--- |
| F1 sur le jeu test | 0,8669 (historique) | **0,8623** (AUC CV 0,9870) | **0,8359** |
| Modele retenu | RandomForest 500/16 | `StackedEnsemble_AllModels` | `LightGBM` |
| Latence mediane HTTP (50 appels) | Non mesuree ici | 252,8 ms (port 8100) / 492,8 ms (8102) | **11,21 ms** (11,4 ms sans H2O) |
| Latence p95 HTTP | Non mesuree ici | 459,8 ms (8100) / 526,8 ms (8102) | **30,21 ms** (27,2 ms sans H2O) |
| Taille du package MLflow | Non mesuree ici | 5,36 Mo (`5 356 725` octets) | **46,2 Ko** (`46 226` octets) |
| Dependances en production | Python + libs | Python + **Java 17 + serveur H2O** | Python + libs |
| Comportement sans serveur H2O | Independant | **HTTP 400 (`Object ... not found`)** | **HTTP 200 (`fraude=1`)** |

### Analyse du meilleur modele simple H2O (`GBM_1`)

Sous Windows, le backend `XGBoost` d'H2O n'est pas disponible ; le meilleur modele simple observe est `GBM_1` :

| Variable (`GBM_1`) | `montant` | `freq_24h` | `anciennete` | `nuit` |
| :--- | :---: | :---: | :---: | :---: |
| Importance relative normalisee | 49,53 % | 19,77 % | 16,86 % | 13,84 % |

Matrices de confusion `GBM_1` :
- **Entrainement (seuil 0,4148) :** VN = 3 266, FP = 50, FN = 24, VP = 410 (plus optimiste car evalue sur donnees vues).
- **Validation croisee 5 plis (seuil 0,4125) :** VN = 3 238, FP = 78, FN = 77, VP = 357.

### Relance complete du 23/12/2026

| Mesure | Pendant le TP | Relance |
| :--- | :---: | :---: |
| H2O, modele retenu | `StackedEnsemble_AllModels` | `StackedEnsemble_AllModels` |
| H2O, F1 test | 0,8623 | 0,8613 (identique sur 2 relances) |
| H2O, AUC validation croisee | 0,9870 | 0,9870 |
| FLAML, modele et F1 test | LightGBM, 0,8359 | LightGBM, 0,8359 |
| Latence mediane H2O / FLAML | 252,8 ms / 11,21 ms | 69,9 ms / 17,8 ms |
| H2O arrete, puis redemarre vide | HTTP 400 | HTTP 400, puis 400 `Object ... not found` |
| FLAML pendant la panne | HTTP 200 | HTTP 200 |

Meme modele et meme classement en tete, mais le F1 d'H2O bouge de 0,001 : la graine ne garantit pas un score strictement identique d'une session a l'autre. FLAML, lui, redonne exactement le meme score. Les latences dependent de la charge du poste ; l'ordre reste le meme. Installation FLAML : `pip install "flaml[automl]==2.7.0"` (sans l'extra, `AutoML` ne s'importe pas). Sorties : [entrainements.txt](preuves/relance/entrainements.txt).

---

## 4. Captures d'execution

### Relance du 23/12/2026 : latences, H2O arrete, H2O redemarre vide

![Latences H2O et FLAML](captures/relance/01_latences_h2o_flaml.png)

![H2O arrete : 400, FLAML : 200](captures/relance/02_h2o_arrete.png)

![H2O redemarre vide : modele introuvable](captures/relance/03_h2o_redemarre_vide.png)

### H2O Flow : configuration AutoML, liste des 12 modeles et importance des variables (`GBM_1`)

![Formulaire Run AutoML de H2O Flow (la recherche est lancee par h2o_automl.py)](captures/01_h2o_flow_automl_config.png)

![Classement getModels des 12 modeles H2O](captures/02_h2o_flow_getmodels_leaderboard.png)

![Importance des variables et matrice GBM_1 dans H2O Flow](captures/03_h2o_flow_variable_importance.png)

### MLflow Tracking et Model Registry (`fraude-h2o@production` et `fraude-flaml@production`)

![Runs MLflow H2O et FLAML](captures/04_mlflow_runs_h2o_flaml.png)

![Registre MLflow fraude-h2o et fraude-flaml avec alias production](captures/05_mlflow_registry_aliases.png)

### Mesures client HTTP et panne controlee H2O (Etapes 5 et 7)

![Mesures de latence HTTP sur H2O](captures/06_client_h2o_latence.png)

![Panne controlee H2OKeyNotFoundArgumentException et reprise](captures/07_panne_controlee_h2o.png)

---

## 5. Reponses aux six questions du compte rendu

1. **Qu'est-ce qu'un Stacked Ensemble, et qu'est-ce que cela change pour expliquer un blocage de carte a un client ?**  
   Un Stacked Ensemble combine les predictions de plusieurs modeles de base (GBM, DRF, GLM, XRT) via un meta-modele. La decision finale dependant de cette superposition, l'importance globale d'un modele simple ne suffit plus : il est plus difficile de fournir une justification locale directe et transparente au client.

2. **Pourquoi fixer `max_models`, `seed` et exclure Deep Learning ? Qu'aurait-on perdu avec `max_runtime_secs=60` ?**  
   Fixer le nombre de modeles et la graine donne le meme espace de recherche quelle que soit la vitesse du poste, et exclure Deep Learning elimine un algorithme non deterministe par defaut dans H2O. Avec `max_runtime_secs=60`, le nombre de modeles entraines varie selon la charge CPU et le materiel, ce qui casse la reproductibilite. Le score reste tout de meme a verifier : a la relance du 23/12/2026, le meme modele arrive en tete mais son F1 passe de 0,8623 a 0,8613.

3. **D'ou vient l'ecart de latence (~20 a 45x) entre H2O et FLAML ? Quel modele choisir pour un paiement temps reel ?**  
   Pour H2O, chaque requete traverse `Client HTTP -> MLflow -> wrapper Python -> serialisation/appel reseau vers la JVM H2O -> reconversion`, alors que FLAML execute directement un arbre LightGBM en memoire Python (~11 ms). Pour autoriser un paiement en temps reel sous budget de latence strict, FLAML est beaucoup plus adapte, sous reserve d'ajuster son seuil pour compenser l'ecart de F1.

4. **A l'etape 7, que revele `Object ... not found` sur l'architecture H2O, et comment detecter cette panne automatiquement ?**  
   Ce message prouve que le modele vit dans la memoire volatile du serveur Java H2O separe, et non dans le processus HTTP MLflow : si H2O redemarre, le serveur HTTP repond encore mais echoue en 400 sur toute prediction. Une sonde de sante (ou un flux Node-RED au TP 07) doit donc tester une prediction synthetique reelle et verifier le code 200 et le format JSON, pas seulement l'ouverture du port TCP.

5. **Le reglage manuel du TP 03 a le meilleur F1 : quel modele deployer en production, et sur quels criteres ?**  
   Le F1 seul ne suffit pas : il faut arbitrer latence p95, rappel sur la fraude, taille memoire, simplicite d'exploitation (aucune JVM externe), cout de maintenance et explicabilite. Dans un service temps reel critique, un modele Python leger (FLAML LightGBM ou foret compacte du TP 02/03) evite la dependance lourde a un serveur H2O separe.

6. **Que conserver pour reconstruire a l'identique le modele H2O dans deux ans ?**  
   Comme le format binaire H2O n'est lisible que par la meme version exacte d'H2O (et l'export MOJO autonome est reserve a l'edition commerciale Secure), il faut archiver le script `h2o_automl.py`, les donnees versionnees (DVC + MD5), la graine (`42`), les parametres de split et les versions exactes de Python, Java 17, H2O (`3.46.0.12`) et MLflow (`3.17.2`).
