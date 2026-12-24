# TP 12 : Creer et deployer un modele dans Azure Machine Learning

**Module :** Deploiement d'applications intelligentes (MLOps)  
**Auteur :** Amjad AAYD (5IASD1, EMSI Rabat, travail individuel)  
**Compte rendu PDF :** [Compte_Rendu_TP12_Amjad_AAYD.pdf](./Compte_Rendu_TP12_Amjad_AAYD.pdf)  
**Seance :** 24/12/2026, de 18 h 59 a 19 h 06 (Windows PowerShell)

---

## 1. Objectif et plateforme utilisee

Refaire sur une plateforme managee ce qui a ete construit a la main dans les TP 1 a 11 : donnees et environnement versionnes, entrainement decrit en YAML, modele au registre, point de terminaison, bascule progressive du trafic, puis suppression de tout.

**Ce TP n'a pas ete execute sur un vrai abonnement Azure.** Il utilise `amlocal` (Studio ML local), la plateforme locale fournie avec le sujet. Les commandes sont celles de la fiche, avec `amlocal` a la place de `az`. L'entrainement, le registre, les appels HTTP et la repartition du trafic s'executent vraiment, sur mon PC. Les machines `Standard_DS3_v2` et les couts sont simules a partir des prix du catalogue.

| Point | Azure | Ici |
| :--- | :--- | :--- |
| Installation | `az login` et abonnement | `amlocal login`, sans compte ([capture](captures/00_diagnostic.png)) |
| Demarrage d'un noeud | plusieurs minutes | 8 s, simule |
| Execution du job | conteneur construit avec `conda.yml` | processus Python 3.11 du poste, memes versions que `conda.yml` |
| Adresse d'appel | URL publique en HTTPS | `http://127.0.0.1:8800/endpoints/endpoint-fraude-tp/score` |
| Surveillance | portail, Azure Monitor | page Surveillance du studio (`az monitor` n'existe pas dans `amlocal`) |
| Cout | facture | simule, rien n'est facture |

Pour verifier que les fichiers restent valables pour Azure, je les ai charges avec le SDK officiel `azure-ai-ml` : les 6 YAML sont acceptes ([journal](preuves/03_verification_yaml.txt)). Cela verifie leur format, pas un deploiement reel.

---

## 2. Contenu du dossier

```text
TP12-azure-machine-learning/
├── compute.yml            # cluster-cpu : 0 a 2 noeuds, liberes apres 120 s
├── conda.yml / env.yml    # environnement sklearn-tp:1
├── job.yml                # entrainement (300 arbres, profondeur 12)
├── endpoint.yml           # endpoint-fraude-tp, authentification par cle
├── deploy-bleu.yml        # detection-fraude:1
├── deploy-vert.yml        # detection-fraude:2
├── requete.json           # transaction a classer
├── requirements.txt       # versions pour lancer le script sans la plateforme
├── data/transactions.csv  # meme jeu de donnees que le TP 1
├── src/
│   ├── pipeline_azure.py  # script d'entrainement du sujet
│   ├── repartition.py     # ajout : compte quel deploiement repond a chaque requete
│   └── verifier_yaml.py   # ajout : controle les YAML avec azure-ai-ml
├── captures/              # PowerShell et studio
├── preuves/               # texte des memes commandes, etape par etape
└── Compte_Rendu_TP12_Amjad_AAYD.pdf
```

Trois details different de la fiche et viennent des fichiers fournis avec la plateforme :

- `mlflow==3.15.0` est fige dans `conda.yml`, car `azureml-mlflow` n'accepte pas encore la version 3.16 ;
- `log_model` recoit `skops_trusted_types`, car MLflow enregistre maintenant le modele au format `skops` ;
- `requete.json` contient `8500.0` au lieu de `8500`, car la colonne `montant` est de type `double` dans la signature du modele.

---

## 3. Refaire le TP

La plateforme vient du professeur et n'est pas copiee dans ce depot. Une fois installee, `amlocal start` tourne dans un premier terminal. Dans le second, depuis ce dossier :

```powershell
# Etapes 1 et 2 : ressources
amlocal group create -n rg-tp-mlops -l westeurope
amlocal ml workspace create -n mlw-tp -g rg-tp-mlops
amlocal ml compute create -n cluster-cpu --type AmlCompute --min-instances 0 --max-instances 2 --size Standard_DS3_v2 -w mlw-tp -g rg-tp-mlops
amlocal configure --defaults workspace=mlw-tp group=rg-tp-mlops
amlocal ml data create -n transactions -v 1 --type uri_file --path data/transactions.csv
amlocal ml environment create -f env.yml

# Etapes 4 et 5 : job et modele
amlocal ml job create -f job.yml --stream
$JOB = amlocal ml job list --query "[0].name" -o tsv
amlocal ml model create -n detection-fraude --type mlflow_model --path "azureml://jobs/$JOB/outputs/artifacts/model"

# Etapes 6 et 7 : endpoint et appel
amlocal ml online-endpoint create -f endpoint.yml
amlocal ml online-deployment create -f deploy-bleu.yml --all-traffic
amlocal ml online-endpoint invoke -n endpoint-fraude-tp -r requete.json

# Etape 8 : version 2, bascule et retour arriere
amlocal ml job create -f job.yml --set inputs.max_depth=8 --stream
$JOB2 = amlocal ml job list --query "[0].name" -o tsv
amlocal ml model create -n detection-fraude --type mlflow_model --path "azureml://jobs/$JOB2/outputs/artifacts/model"
amlocal ml online-deployment create -f deploy-vert.yml
amlocal ml online-endpoint update -n endpoint-fraude-tp --traffic 'bleu=90 vert=10'
$URI = amlocal ml online-endpoint show -n endpoint-fraude-tp --query scoring_uri -o tsv
$CLE = amlocal ml online-endpoint get-credentials -n endpoint-fraude-tp --query primaryKey -o tsv
python src/repartition.py --uri $URI --cle $CLE -n 200 --detail 15
amlocal ml online-endpoint update -n endpoint-fraude-tp --traffic 'bleu=100 vert=0'

# Etapes 9 et 10 : journaux, cout, suppression
amlocal ml online-deployment get-logs -n bleu --endpoint endpoint-fraude-tp --lines 30
amlocal costs
amlocal ml online-endpoint delete -n endpoint-fraude-tp --yes
amlocal group delete -n rg-tp-mlops --yes --no-wait
amlocal group list -o table
```

Sans la plateforme, on peut tester le script seul avec Python 3.11 :

```powershell
pip install -r requirements.txt
python src/pipeline_azure.py --data data/transactions.csv
```

Resultat de ce test : `F1 = 0.8636`, comme sur le cluster ([journal](preuves/03_test_local.txt)).

---

## 4. Resultats

| Mesure | Resultat | Attendu dans la fiche |
| :--- | :--- | :--- |
| Job 1 (`max_depth=12`) | **F1 = 0.8636**, termine en 58 s | F1 = 0.8636 |
| Job 2 (`max_depth=8`) | F1 = 0.8594 | pas de valeur |
| Appel de l'endpoint | HTTP 200, `[1]` | `[1]` |
| Appel avec une mauvaise cle | HTTP 401 | non demande |
| Trafic 90/10 sur 200 requetes | bleu 186 (93.0 %), vert 14 (7.0 %) | 90 / 10 |
| Retour arriere | **0,70 s**, puis 200 requetes sur 200 vers bleu | immediat |
| Surveillance | bleu 388 requetes, vert 14, 0 erreur | a relever |
| Cout simule de la seance | **0,0579 $**, puis 0 $/h apres suppression | a relever |

### Livrables demandes

| Livrable | Ou le trouver |
| :--- | :--- |
| `job.yml`, `env.yml`, `conda.yml`, `endpoint.yml`, `deploy-bleu.yml` | a la racine de ce dossier |
| Job termine avec ses metriques | [04_job_studio.png](captures/04_job_studio.png) |
| Reponse de l'appel et repartition du trafic | [07_appel.png](captures/07_appel.png), [08_bascule_90_10.png](captures/08_bascule_90_10.png) |
| Supervision avec latence et nombre de requetes | [09_surveillance.png](captures/09_surveillance.png) |
| Suppression et cout total | [10_suppression.png](captures/10_suppression.png), [10_couts_final.png](captures/10_couts_final.png) |

### Etape 1 : groupe, espace de travail et cluster

![Etape 1 : creation du groupe, de l'espace de travail et du cluster](captures/01_ressources.png)

Le cluster a 0 noeud a la creation : `list-nodes` ne renvoie rien et il ne coute rien.

### Etape 2 : donnees et environnement versionnes

![Etape 2 : transactions:1 et sklearn-tp:1](captures/02_donnees_environnement.png)

### Etapes 3 et 4 : entrainement sur le cluster

![Etape 4 : etats du job et F1](captures/04_job.png)

![Etape 4 : job termine et metriques dans le studio](captures/04_job_studio.png)

Le job passe par `Queued`, `Starting`, `Preparing`, `Running`, `Finalizing` puis `Completed`. Precision 0.8769, rappel 0.8507. MLflow a aussi enregistre tous les parametres du modele ([capture](captures/04_job_metriques_studio.png)).

### Etape 5 : modele au registre

![Etape 5 : detection-fraude version 1, reliee a son job](captures/05_modele.png)

### Etape 6 : endpoint et deploiement bleu

![Etape 6 : deploiement bleu avec 100 % du trafic](captures/06_endpoint.png)

Le deploiement a pris 22 s. La fiche annonce 5 a 15 minutes sur Azure, ou il faut construire une image et demarrer une machine.

### Etape 7 : appel

![Etape 7 : reponse 1, code 200, puis 401 avec une mauvaise cle](captures/07_appel.png)

La transaction (8 500 MAD, compte de 3 mois, 9 operations en 24 h, de nuit) est classee comme fraude. L'en-tete `azureml-model-deployment: bleu` indique quel deploiement a repondu.

### Etape 8 : bascule et retour arriere

![Etape 8 : les deux jobs et leurs metriques](captures/08_jobs_compares.png)

![Etape 8 : version 2 et deploiement vert sans trafic](captures/08_version2_vert.png)

![Etape 8 : 90/10 mesure sur 200 requetes](captures/08_bascule_90_10.png)

![Etape 8 : repartition 90/10 dans le studio](captures/08_bascule_studio.png)

![Etape 8 : retour arriere a 100/0](captures/08_retour_arriere.png)

| Version | F1 | Precision | Rappel | Fraudes trouvees (sur 134) | Fausses alertes |
| :--- | :---: | :---: | :---: | :---: | :---: |
| 1, bleu (`max_depth=12`) | **0.8636** | 0.8769 | **0.8507** | **114** | 16 |
| 2, vert (`max_depth=8`) | 0.8594 | 0.9016 | 0.8209 | 110 | 12 |

La version 2 donne 4 fausses alertes de moins, mais laisse passer 4 fraudes de plus. Pour detecter des fraudes, je garde donc la version 1 : le retour arriere est aussi le bon choix ici, pas seulement une demonstration.

Le changement de trafic ne supprime pas le deploiement vert. A 0 % de trafic, il coute encore 0,272 $ par heure tant qu'il existe.

### Etape 9 : surveillance et cout

![Etape 9 : journaux du deploiement bleu](captures/09_journaux.png)

![Etape 9 : requetes, latence et erreurs par deploiement](captures/09_surveillance.png)

![Etape 9 : cout par ressource avant suppression](captures/09_couts.png)

Les deux appels de l'etape 7 et les 400 requetes de l'etape 8 sont bien comptes. L'appel refuse en 401 n'apparait pas dans les erreurs : il est rejete avant d'atteindre un deploiement.

**Comparaison avec le TP 10** (200 requetes, 1 client, mesure cote client) :

| API | Mediane | p95 |
| :--- | :---: | :---: |
| TP 10, FastAPI | 28,3 ms | 51,1 ms |
| TP 12, trafic 90/10 | 43,6 ms | 82,9 ms |
| TP 12, apres retour arriere | 32,8 ms | 69,0 ms |

L'endpoint du TP 12 est un peu plus lent dans les deux mesures. Chaque requete passe d'abord par la plateforme, qui verifie la cle et choisit le deploiement, puis par le serveur MLflow du modele ; au TP 10, l'API appelait directement le modele. Les mesures varient aussi avec la charge du PC, donc l'ecart est a prendre comme un ordre de grandeur. Le studio, lui, mesure 21,4 ms en moyenne pour bleu et 21,9 ms pour vert, car il ne compte pas le temps passe dans le client. Les deux API tournent sur le meme PC. Un vrai endpoint Azure ajouterait le trajet reseau jusqu'a la region `westeurope`.

### Etape 10 : suppression

![Etape 10 : groupe supprime et compteurs arretes](captures/10_suppression.png)

![Etape 10 : cout final, 0 $ par heure](captures/10_couts_final.png)

`group list` est vide, `group exists` repond `false` et toutes les ressources sont inactives. Cout total : **0,0579 $** simules pour une seance de 7 minutes. Sans cette suppression, les deux deploiements et l'espace de travail auraient continue a couter 0,551 $ par heure, soit 402,23 $ par mois, meme sans aucune requete ([page des couts avant suppression](captures/09_couts_studio.png)).

---

## 5. Reponses aux questions

**1. Associez chaque composant Azure ML a l'outil equivalent utilise dans les TP precedents.**

| Azure ML | Outil deja utilise | TP |
| :--- | :--- | :--- |
| Data asset `transactions:1` | DVC (version des donnees) | 1, 4 |
| Environment `sklearn-tp:1` | `requirements.txt` et image Docker | 9 |
| Job `job.yml` et ses metriques | `MLproject`, `params.yaml`, MLflow Tracking | 1, 2 |
| Registre de modeles | MLflow Model Registry | 1, 3 |
| Cluster de calcul | mon PC, et le cluster `kind` pour l'execution | 1 a 9 |
| Managed online endpoint | FastAPI et uvicorn dans Docker et Kubernetes | 9, 10 |
| Cle de l'endpoint | cle d'API de FastAPI (`X-API-Key`) | 10 |
| Trafic bleu/vert | alias `@production`, rollout et rollback Kubernetes | 3, 9 |
| Journaux et surveillance | logs de l'API et supervision Node-RED | 7, 10 |
| Automated ML et Designer | FLAML, H2O, KNIME et Orange | 5, 6 |
| Responsible AI | SHAP et Fairlearn | 8 |
| Planification de jobs | Prefect | 7 |

**2. Pourquoi `min-instances 0` sur le cluster change-t-il completement la facture ?**

Un noeud est facture tant qu'il est allume, meme s'il ne calcule rien. Avec 0, le cluster s'eteint 120 s apres le dernier job et je ne paie que les jobs et cette courte attente. Avec 1, un noeud reste allume 24 h sur 24 : 0,272 $ x 730 h = **198,56 $ par mois**. Pour 20 jobs de 30 minutes par mois, `min-instances 0` coute 10 h x 0,272 $ = **2,72 $**, soit 73 fois moins (sans compter l'attente de 120 s apres chaque job).

Je l'ai verifie avec un second cluster `cluster-chaud` a `min-instances 1`. Sans aucun job, il a un noeud allume et son compteur tourne (0,0046 $ en une minute environ). Pendant ce temps, `cluster-cpu` est redescendu a 0 noeud. En contrepartie, avec 0, le premier job attend le demarrage d'une machine.

![Question 2 : cluster a min-instances 1 compare a min-instances 0](captures/q2_min_instances.png)

**3. Quelle est la difference entre un endpoint en ligne et un endpoint par lots ? Un exemple pour chacun.**

- **En ligne :** l'API reste allumee et repond tout de suite a une requete. Exemple : accepter ou bloquer un paiement au moment ou le client paie.
- **Par lots :** on envoie un gros fichier, un cluster demarre, ecrit les predictions dans un fichier, puis s'arrete. Exemple : recalculer chaque nuit le score de toutes les transactions de la journee.

Le premier coute a l'heure, meme sans requete. Le second ne coute que pendant le calcul, mais la reponse n'est pas immediate.

**4. Expliquez ce qui se passe, requete par requete, avec une repartition `bleu=90 vert=10`.**

Le client appelle toujours la meme adresse, avec la meme cle. Pour chaque requete, l'endpoint tire au sort le deploiement : 90 % de chances pour bleu, 10 % pour vert. Un seul des deux repond et le client ne voit pas de difference, sauf l'en-tete `azureml-model-deployment`.

Ce n'est donc pas « 9 requetes bleu puis 1 vert ». Dans ma mesure, la premiere requete verte est la 13e et le total est de 14 sur 200, pas exactement 20. C'est normal : avec un tirage a 10 %, 200 requetes donnent le plus souvent entre 12 et 28 requetes vertes. Plus il y a de requetes, plus on se rapproche de 10 %. Le meme client peut aussi tomber sur bleu puis sur vert. Si vert a un probleme, environ 10 % des requetes sont touchees et il suffit de revenir a `bleu=100 vert=0`.

**5. Quels elements de votre projet resteraient reutilisables si vous quittiez Azure demain ?**

- **Reutilisables tels quels :** `pipeline_azure.py` (Python, scikit-learn, MLflow), `transactions.csv`, `conda.yml` sans la ligne `azureml-mlflow`, et le modele au format MLflow, qui se lance avec `mlflow models serve` comme au TP 3.
- **A adapter :** `requete.json` (le format `input_data` est propre a Azure, MLflow attend `dataframe_split`) et l'application cliente (adresse et en-tete de la cle).
- **A reecrire :** `job.yml`, `endpoint.yml`, `deploy-bleu.yml`, `deploy-vert.yml`, `compute.yml` et les commandes `az ml`. Leur role reste le meme avec Kubernetes, Prefect ou un autre cloud, mais pas leur syntaxe.

Ce TP le montre deja : le script d'entrainement donne le meme F1 au TP 2, seul sur mon PC et comme job de la plateforme.
