# TP 07 : Automatiser les workflows MLOps (Prefect et Node-RED)

**Module :** Deploiement d'applications intelligentes (MLOps)  
**Auteur :** Amjad AAYD (5IASD1, EMSI Rabat, travail individuel)  
**Compte rendu PDF :** [Compte_Rendu_TP07_Amjad_AAYD.pdf](./Compte_Rendu_TP07_Amjad_AAYD.pdf)

---

## 1. Objectif et architecture

Ce TP transforme le pipeline DVC du TP 04 en workflow automatise, observable, planifie et connecte a une surveillance low-code en local :

1. **Orchestration Python (Prefect 3.9.0)** : encapsulation de `dvc repro`, lecture de `reports/metrics.json`, validation contre `seuil_f1: 0.82` et notification dans un flow `reentrainement-fraude` a quatre taches (`rejouer_pipeline` avec 2 reessais, `lire_metriques`, `valider` sans reessai, `notifier`). Deploiement planifie `hebdomadaire` chaque lundi a 06:00 (`Africa/Casablanca`) execute par un worker local (`pool-tp`).
2. **Automatisation evenementielle low-code (Node-RED 5.0.9)** :
   - **Flux 1 (`Reentrainer d'un clic`)** : bouton d'injection appelant l'API Prefect (`POST /api/deployments/{id}/create_flow_run`) et affichant le resume du run cree.
   - **Flux 2 (`Surveiller le modele`)** : sonde toutes les 10 secondes sur `http://127.0.0.1:8101/invocations` (transaction 8 500 MAD la nuit), routage explicite `prediction == 1` / `prediction == 0` (sans branche `otherwise`), et capture des pannes (`catch` -> horodatage JSONata -> console Debug + journal disque `reports/alertes.log`).

---

## 2. Contenu du dossier

```text
TP07-automatiser-workflows-mlops/
├── flow_mlops.py                       # Workflow Prefect (4 taches + retries + garde-fou)
├── src/                                # preparer, entrainer, evaluer (scripts du TP 04)
├── data/transactions.csv               # Donnees v2 lues par le pipeline
├── dvc.yaml                            # Pipeline DVC appele par rejouer_pipeline
├── params.yaml                         # Parametres et seuil_f1 = 0.82
├── nodered/
│   └── flows.json                      # Export JSON versionne des deux flux Node-RED
├── reports/
│   ├── alertes.log                     # Journal horodate des alertes ECONNREFUSED
│   ├── alertes_relance.log             # Alertes de la relance du 23/12/2026 (une toutes les 10 s)
│   ├── journal_prefect_relance.txt     # Journal Prefect de la relance
│   └── tp7_synthese.md                 # Synthese comparative et reponses
├── captures/                           # 6 captures (Prefect runs/deploy + Node-RED)
│   └── relance/                        # 7 captures de la relance du 23/12/2026
└── Compte_Rendu_TP07_Amjad_AAYD.pdf    # Compte rendu avec captures
```

Lancer le workflow seul, depuis ce dossier :

```powershell
pip install "prefect>=3.9" "dvc>=3.60" scikit-learn pandas joblib pyyaml matplotlib
python flow_mlops.py
```

Pour le deploiement planifie, demarrer `prefect server start` puis `prefect worker start --pool pool-tp`. Dans Node-RED, importer `nodered/flows.json` et adapter l'identifiant du deploiement et le chemin du journal.

---

## 3. Resultats observes

| Test / Scenario | Parametres / declencheur | Resultat observe | Etat final |
| :--- | :--- | :--- | :--- |
| Execution de reference (`elated-marmoset`) | `n_estimators=300`, `max_depth=12` | `F1 = 0,8636 >= 0,82` | **Completed** (4 taches) |
| Garde-fou qualite (`handsome-jacamar`) | `max_depth=2` | `F1 = 0,2013 < 0,82` (`ValueError`) | **Failed** (`notifier` bloquee) |
| Restauration (`towering-pogona`) | `max_depth=12` restaure | `F1 = 0,8636 >= 0,82` | **Completed** (4 taches) |
| Deploiement `hebdomadaire` (`quantum-wolverine`) | Execution manuelle par worker `pool-tp` | Planifie lundi 06:00 `Africa/Casablanca` | **Completed** |
| Declenchement Node-RED Flux 1 (`independent-mink`) | Clic sur `Lancer le reentrainement` | Creation run Prefect + execution 4 s | **Completed** (4 taches) |
| Surveillance Node-RED Flux 2 (normal) | Sonde 10 s sur `127.0.0.1:8101` | Prediction `1` -> `"Transaction suspecte : 8500 MAD la nuit"` | **Alerte fraude** |
| Surveillance Node-RED Flux 2 (panne) | Arret du service port 8101 | `ECONNREFUSED` capture par `catch`, ajoute a `reports/alertes.log` | **Alerte service + log** |

### Relance du 23/12/2026

| Test | Run | Resultat |
| :--- | :--- | :--- |
| Reference | `optimistic-catfish` | F1 0,8636, **Completed** |
| Garde-fou (`max_depth=2`) | `rugged-jellyfish` | F1 0,2013 < 0,82, **Failed** |
| Restauration | `fearless-caracara` | F1 0,8636, **Completed** |
| Deploiement `hebdomadaire` par le worker | `prophetic-poodle` | **Completed**, prochain run le 28/12/2026 a 06:00 |
| Bouton Node-RED | `serious-gaur` | **Completed** |
| Service arrete | - | `ECONNREFUSED` toutes les 10 s dans `reports/alertes_relance.log` |

### Tableau comparatif des trois approches d'automatisation

| Outil | Declenchement | Qui peut modifier ? | Gestion des echecs | Versionnement | Usage adapte |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Prefect** | Planification cron, UI web ou API | Developpeur Python ayant acces au depot | Etats `Failed`, logs par tache, reessais configures | Code Python + config dans Git | Orchestration de pipelines Python et ML recurrents |
| **Node-RED** | Bouton, minuterie, message, evenement | Utilisateur ayant acces a l'editeur visuel | Noeud `catch`, branche d'erreur, debug, journal disque | Export JSON (`flows.json`) dans Git | Connexion de services et surveillance evenementielle low-code |
| **CI/CD (GitHub Actions / GitLab CI)** | Push, pull request, tag ou calendrier | Equipe ayant acces aux workflows du depot | Echec du job, logs, blocage de fusion, alertes | Fichiers YAML dans Git | Validation du code, tests automatises, build et deploiement |

---

## 4. Captures d'execution

### Prefect : execution reussie (`independent-mink`) et execution refusee par le garde-fou (`handsome-jacamar`)

![Prefect execution reussie independent-mink](captures/01_prefect_run_completed.png)

![Prefect execution echouee handsome-jacamar sur valider](captures/02_prefect_run_failed.png)

### Prefect : deploiement `hebdomadaire` planifie (lundi 06:00)

![Deploiement Prefect hebdomadaire](captures/03_prefect_deployment_hebdomadaire.png)

### Node-RED : Flux 1 (reentrainement en un clic)

![Node-RED Flux 1 reentrainement](captures/04_nodered_flux1_reentrainement.png)

### Node-RED : Flux 2 (surveillance normale et detection de panne `ECONNREFUSED`)

![Node-RED Flux 2 fonctionnement normal](captures/05_nodered_flux2_normal.png)

![Node-RED Flux 2 pendant la panne ECONNREFUSED](captures/06_nodered_flux2_panne.png)

### Relance du 23/12/2026

![Runs Prefect](captures/relance/00_prefect_runs.png)

![Run du deploiement hebdomadaire termine](captures/relance/01_prefect_completed.png)

![Run refuse par valider](captures/relance/02_prefect_failed.png)

![Deploiement pret, planifie le lundi a 06:00](captures/relance/03_prefect_deploiement.png)

![Bouton Node-RED : run serious-gaur cree](captures/relance/04_nodered_flux1.png)

![Surveillance normale, une prediction toutes les 10 s](captures/relance/05_nodered_flux2_normal.png)

![Panne : ECONNREFUSED toutes les 10 s](captures/relance/06_nodered_flux2_panne.png)

---

## 5. Reponses aux sept questions du compte rendu

1. **Difference entre orchestrateur (Prefect), outil low-code (Node-RED) et integration continue (CI) :**  
   Prefect orchestre l'ordre, les reessais et l'observabilite des traitements Python. Node-RED connecte des services et declenche des actions sur evenements (clic, minuterie, panne) de maniere visuelle. Une chaine CI valide le code, execute les tests et construit les livrables a chaque commit. Ces trois outils sont complementaires.

2. **Le workflow echoue a 6 h du matin un lundi : comment l'equipe l'apprend-elle et que doit-elle trouver ?**  
   Dans l'etat de base, l'echec apparait dans l'interface Prefect (etat `Failed`, horodatage, logs), car `notifier` n'est pas appelee en cas d'exception. Pour alerter activement l'equipe, on ajoute une automatisation Prefect sur l'etat `Failed` ou une surveillance Node-RED reliee a Slack/courriel. L'alerte doit contenir le nom du run, la tache fautive, le message d'erreur, les metriques obtenues et les parametres utilises.

3. **Pourquoi deux reessais sur `rejouer_pipeline`, mais aucun sur `valider` ?**  
   Un echec de pipeline peut provenir d'une erreur transitoire (acces disque, verrou temporaire, reseau) qu'un reessai peut resoudre. En revanche, un F1 inferieur au seuil (0,2013 < 0,82) est un resultat deterministe de qualite : relancer la validation sur les memes metriques echouerait a l'identique ; il faut corriger les donnees ou le modele.

4. **Risques du bouton de reentrainement (Flux 1) et protections a ajouter :**  
   Sans protection, des clics repetes ou non autorises peuvent saturer le CPU, accumuler les runs et provoquer des acces concurrents aux fichiers DVC. Il faut securiser l'editeur Node-RED et l'API Prefect par authentification/droits d'acces, configurer une limite de concurrence (1 seul run actif), une limitation de debit (cooldown), une journalisation de l'emetteur et une confirmation explicite.

5. **Expliquez l'incident de la regle `otherwise` (Etape 8) et la lecon a en tirer :**  
   Lors d'une panne du service de modele, le noeud `http request` transmet un message d'erreur sans champ `predictions[0]`. Une branche `otherwise` attraperait ce message et afficherait `"Transaction normale"` alors qu'aucune prediction valide n'a ete calculee. Il faut toujours tester explicitement les cas valides (`== 1` et `== 0`) et traiter les erreurs dans une branche dediee (`catch`).

6. **Avantages et risques d'une interface graphique par rapport a un fichier versionne ; l'export JSON suffit-il ?**  
   L'editeur visuel accelere la conception, le prototypage et la lecture des flux reliant plusieurs services. Ses risques incluent les modifications oubliees non exportees, les chemins locaux codes en dur et les diffs JSON peu lisibles en revue de code. L'export `flows.json` permet le suivi Git mais ne capture pas les dependances npm/Python, les secrets ni l'etat des services externes.

7. **Quel autre evenement pourrait declencher le reentrainement, et comment le detecter ?**  
   L'arrivee d'un nouveau lot de transactions (ou une baisse du rappel en production) peut declencher le workflow. On la detecte via une surveillance de dossier/stockage objet, un message dans une file (Kafka/RabbitMQ) ou un webhook appelant l'API du deploiement Prefect, apres verification du schema, de la completude et de l'identifiant du lot pour eviter les doublons.
