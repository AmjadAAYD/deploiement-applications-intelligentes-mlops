# TP 04 : Versionner donnees et experimentations avec DVC

**Module :** Deploiement d'applications intelligentes (MLOps)  
**Auteur :** Amjad AAYD (5IASD1, EMSI Rabat, travail individuel)  
**Compte rendu PDF :** [Compte_Rendu_TP04_Amjad_AAYD.pdf](./Compte_Rendu_TP04_Amjad_AAYD.pdf)

---

## 1. Objectif et protocole

Ce TP met les donnees et le pipeline d'entrainement du projet de detection de fraude sous controle de version avec **DVC (Data Version Control)** en complement de Git :

- Mesurer l'impact d'un fichier volumineux (`gros.csv`, 32,8 Mo) sur la taille permanente de `.git` (35,1 Mo pendant le TP ; 13,2 Mo lors de la relance dans un depot neuf). Dans les deux cas, la taille ne redescend pas apres suppression.
- Versionner `data/transactions.csv` en deux versions (`v1` initiale et `v2` avec montants augmentes de 30 %), les pousser vers le stockage distant `C:\dvcstore` et prouver le retour arriere complet `git checkout` + `dvc checkout`.
- Declarer le pipeline a trois etapes dans `dvc.yaml` (`preparer -> entrainer -> evaluer`), observer le cache DVC et le declenchement cible lors d'une modification de `max_depth`.
- Comparer trois experimentations sans polluer l'historique Git via `dvc exp run` et `dvc exp show`.
- Simuler le travail en equipe via `git clone` + `dvc pull` et verifier l'identite stricte des empreintes MD5.

---

## 2. Contenu du dossier et reproduction

```text
TP04-versioning-donnees-dvc/
├── dvc.yaml                            # Definition du pipeline (deps, params, outs, metrics)
├── dvc.lock                            # Empreintes figees de la derniere execution
├── requirements.txt
├── params.yaml                         # Parametres de preparation, entrainement et validation
├── .dvcignore
├── data/
│   └── transactions.csv.dvc            # Pointeur DVC (102 octets) ; le CSV est recupere par dvc pull
├── dvcstore/                           # Stockage DVC joint au depot (donnees v2, 86 374 octets)
├── src/
│   ├── preparer.py
│   ├── entrainer.py
│   └── evaluer.py
├── reports/metrics.json                # Metriques suivies dans Git (cache: false)
├── preuves/                            # Sorties reelles (repro, cache, exp, MD5 clone)
├── captures/relance/                   # 5 captures de fenetres PowerShell (23/12/2026)
└── Compte_Rendu_TP04_Amjad_AAYD.pdf    # Compte rendu avec captures
```

Commandes principales :

```powershell
dvc pull data/transactions.csv.dvc
dvc dag
dvc repro
dvc exp show --only-changed
```

Pendant le TP, le stockage distant etait `C:\dvcstore`. Pour que `dvc pull` marche apres un simple `git clone`, la version v2 des donnees est jointe dans `dvcstore/` et `.dvc/config` pointe dessus. Les modeles ne sont pas joints : `dvc repro` les recalcule.

---

## 3. Resultats mesures

### Versions de donnees et retour arriere complet (Etapes 2 a 4)

| Version | Tag Git | Taille CSV | Empreinte MD5 | 1re ligne observee | Controle |
| :--- | :---: | :---: | :--- | :--- | :--- |
| **v1** | `v1` | 85 902 octets | `cf9f6f86c141e7df32c61715c493483f` | `493.42,4,3,0,0` | Restauree par `git checkout v1; dvc checkout` |
| **v2** | `v2` / `master` | 86 374 octets | `21e203794a21e494f757ce4d886c6265` | `641.45,4,3,0,0` | `493.42 x 1,30 = 641.45` (verifie) |

### Pipeline DVC, cache et declenchement cible (Etapes 5 et 6)

| Execution | Etapes executees | Etapes sautees (cache) | F1 mesure |
| :--- | :--- | :--- | :---: |
| `dvc repro` #1 (initial) | `preparer`, `entrainer`, `evaluer` | `transactions.csv.dvc` | 0,8417 |
| `dvc repro` #2 (sans changement) | Aucune | `preparer`, `entrainer`, `evaluer` | 0,8417 |
| `dvc repro` #3 (`max_depth: 12 -> 6`) | `entrainer`, `evaluer` | `preparer` | 0,8259 |

### Comparaison d'experimentations sans commit Git (`dvc exp run`, Etape 7)

| Experimentation | `n_estimators` | `max_depth` | F1 | Precision | Rappel | MD5 `models/model.pkl` |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| `master` (reference `max_depth=6`) | 60 | 6 | 0,8259 | 0,9027 | 0,7612 | `7f24dc09...` |
| **`depth8`** (`047dd08`) | **60** | **8** | **0,8638** | **0,9024** | **0,8284** | `8e375159...` |
| `depth16` (`620cb8b`) | 60 | 16 | 0,8626 | 0,8828 | 0,8433 | `cc2de8c7...` |
| `trees600_depth20` (`cc8b022`) | 600 | 20 | 0,8593 | 0,8760 | 0,8433 | `7a918c34...` |

### Travail en equipe : `git clone` + `dvc pull` (Etape 8)

- Depot clone dans `collegue_tp4_final` : seul `data/transactions.csv.dvc` est present avant `dvc pull`.
- Apres `dvc pull` : `4 files added`, MD5 identique au depot d'origine (`21e203794a21e494f757ce4d886c6265`, 86 374 octets), `dvc status` up to date, `dvc repro` saute toutes les etapes.

---

## 4. Captures d'execution

### Relance complete du 23/12/2026 (fenetres PowerShell)

Toutes les etapes ont ete rejouees dans un depot neuf. Les F1, les MD5 des deux versions de donnees et les MD5 des quatre modeles sont identiques au tableau ci-dessus ; seuls les identifiants de commit et d'experience changent. Sorties texte : [etat_final.txt](preuves/relance/etat_final.txt).

![Gros fichier : .git garde le poids apres suppression](captures/relance/00_gros_fichier_git.png)

![Versions v1 et v2, retour arriere](captures/relance/01_versions_et_retour_arriere.png)

![Cache, declenchement cible et dvc dag](captures/relance/02_repro_cache_et_dag.png)

![Trois experimentations sans commit](captures/relance/03_exp_show.png)

![Clone d'un collegue et dvc pull](captures/relance/04_clone_et_pull.png)

---

## 5. Reponses aux cinq questions du compte rendu

1. **Pourquoi la taille du depot `.git` ne redescend-elle pas apres suppression du gros fichier ?**  
   Git conserve dans sa base d'objets (`.git/objects`) tous les blobs necessaires a l'historique des commits passes. Supprimer un fichier dans un commit ulterieur retire seulement sa reference dans l'arbre courant, et meme un `git reset --hard` laisse les objets accessibles via le reflog jusqu'a une collecte explicite (`git gc`). Tout clone du depot herite donc de ce poids.

2. **Que contient le fichier `.dvc`, et ou se trouvent reellement les donnees ?**  
   `data/transactions.csv.dvc` est un fichier YAML d'une centaine d'octets contenant le chemin relatif, la taille en octets, l'algorithme de hachage et l'empreinte MD5 du jeu de donnees. Les donnees reelles se trouvent dans l'espace de travail local, le cache `.dvc/cache` et le stockage distant configure (`C:\dvcstore`, ou S3/MinIO/Azure Blob en production).

3. **Un collegue lance `git checkout v1` mais oublie `dvc checkout` : que risque-t-il concretement ?**  
   `git checkout v1` restaure le code, `params.yaml` et le pointeur `.dvc` de la version 1, mais laisse sur disque le fichier `data/transactions.csv` de la version 2. Toute execution melangerait alors ancien code et nouvelles donnees, faussant les metriques sans erreur apparente. `dvc status` signale cette derive et `dvc checkout` retablit la coherence.

4. **On modifie uniquement `max_depth` : pourquoi l'etape `preparer` n'est-elle pas rejouee ?**  
   Dans `dvc.yaml`, `entrainement.max_depth` est declare uniquement dans les `params` de l'etape `entrainer`. Les dependances et parametres de `preparer` (`src/preparer.py`, `data/transactions.csv`, `preparation.test_size`) ayant des empreintes identiques dans `dvc.lock`, DVC saute `preparer` et ne rejoue que `entrainer` puis `evaluer` (dont l'entree `models/model.pkl` a change).

5. **DVC et MLflow se recouvrent-ils ? Que apporte chacun et pourquoi utiliser les deux ?**  
   Ils partagent l'affichage de parametres et de metriques, mais repondent a deux besoins distincts et complementaires. **DVC** versionne les donnees et artefacts lourds en synchronisation avec Git, decrit un graphe de pipeline reproductible avec cache et lance des essais locaux legers (`dvc exp`). **MLflow** centralise le suivi collaboratif des runs, le packaging standardise des modeles (`MLmodel` + signature), le registre d'alias et le service HTTP. Les combiner relie chaque modele servi a son commit Git et a l'empreinte exacte de ses donnees.
