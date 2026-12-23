# TP 02 : Mettre en oeuvre un pipeline MLOps simple (et Defis 1 & 2)

**Module :** Deploiement d'applications intelligentes (MLOps)  
**Auteur :** Amjad AAYD (5IASD1, EMSI Rabat, travail individuel)  
**Compte rendu PDF :** [Compte_Rendu_TP02_Amjad_AAYD.pdf](./Compte_Rendu_TP02_Amjad_AAYD.pdf)

---

## 1. Objectif et architecture du pipeline

Ce TP decoupe le code monolithique du TP 01 en trois etapes independantes pilotees par `params.yaml`, orchestrees dans une execution parente MLflow avec trois executions enfants, un garde-fou automatique (`seuil_f1: 0.82`) et un point d'entree portable `MLproject`. Les Defis 1 (meilleur F1 sous contraintes de taille et de latence) et 2 (recherche du seuil minimisant le cout metier) ont egalement ete realises.

```text
params.yaml ---> [1. src/preparer.py] ---> data/prepare/{train,test}.csv
                         |
                         v
                 [2. src/entrainer.py] ---> models/model.pkl
                         |
                         v
                 [3. src/evaluer.py]   ---> reports/{metrics.json, confusion.png}
                         |
                         v
                 Validation F1 >= 0.82 ?
                  ├── Oui -> enregistrement dans MLflow Registry (fraude-tp2)
                  └── Non -> statut FAILED, tag statut=refuse, aucune version creee
```

---

## 2. Contenu du dossier et reproduction

```text
TP02-pipeline-mlops-simple/
├── params.yaml                         # Tous les parametres externalises
├── MLproject                           # Point d'entree portable MLflow
├── pipeline.py                         # Orchestrateur parent/enfants + garde-fou
├── pipeline_defi.py                    # Pipeline du Defi 1 (F1 + taille + latence)
├── run_defis.py                        # Execution reproductible des Defis 1 et 2
├── requirements.txt
├── src/
│   ├── preparer.py                     # Decoupage train/test (3 750 / 1 250)
│   ├── entrainer.py                    # Entrainement RandomForest
│   ├── evaluer.py                      # Calcul F1/precision/rappel + matrice
│   ├── mesurer.py                      # Mesure taille (Mo) et latence mediane (ms)
│   ├── seuil_cout.py                   # Optimisation du seuil de cout metier (Defi 2)
│   └── valider.py                      # Validation des donnees (Defi 3), premiere etape de pipeline.py
├── reports/                            # Metriques JSON et figures (confusion, cout)
├── captures/                           # Captures MLflow (parent/enfants, refus, registre, defis)
│   └── relance/                        # Pipeline a 4 etapes et validation (23/12/2026)
└── Compte_Rendu_TP02_Amjad_AAYD.pdf    # Compte rendu complet (22 pages, 23 preuves)
```

Commandes d'execution :

```powershell
python -m pip install -r requirements.txt
mlflow run . --env-manager local --experiment-name tp2-pipeline
python pipeline_defi.py amjad-local
python src/seuil_cout.py
```

---

## 3. Synthese des resultats observes

### Pipeline de base et garde-fou

| Execution | Configuration | F1 test | Statut MLflow | Effet sur le registre |
| :--- | :--- | :---: | :--- | :--- |
| TP2 accepte | 300 arbres, profondeur 12 | **0,8636** | `FINISHED` | Version 1 enregistree (`fraude-tp2`) |
| TP2 refuse (garde-fou) | 300 arbres, profondeur 2 | **0,2013** | `FAILED` (`statut=refuse`) | Aucune version enregistree |
| Relance `MLproject` | `mlflow run .` | **0,8636** | `FINISHED` (`source.type=PROJECT`) | Version 2 enregistree |

### Defi 1 : Meilleur F1 sous contraintes (<= 2 Mo et >= 3x plus rapide que la reference 49,605 ms, soit <= 16,535 ms)

| Arbres / profondeur | F1 test | Taille (Mo) | Latence mediane / 1 250 lignes | Acceleration | Contraintes |
| :--- | :---: | :---: | :---: | :---: | :---: |
| 300 / 12 (reference) | 0,8636 | 8,145 | 49,605 ms | 1,00x | NON |
| 60 / 14 | 0,8615 | 1,649 | 10,083 ms | 4,92x | OK |
| **50 / 16 (retenu)** | **0,8659** | **1,393** | **8,868 ms** | **5,59x** | **OK** |
| 40 / 12 | 0,8385 | 1,072 | 7,296 ms | 6,80x | OK |
| 60 / 12 | 0,8417 | 1,627 | 11,684 ms | 4,25x | OK |

### Defi 2 : Seuil minimisant le cout metier (`1 000 x FN + 50 x FP` MAD)

| Indicateur (sur modele 50 / 16) | Seuil 0,50 | Seuil optimal 0,07 | Ecart |
| :--- | :---: | :---: | :---: |
| Fraudes manquees (FN) | 21 | 5 | -16 |
| Fausses alertes (FP) | 15 | 105 | +90 |
| Fraudes detectees (TP) | 113 | 129 | +16 |
| Alertes totales a traiter (`TP + FP`) | 128 | 234 | +106 |
| **Cout total (MAD)** | **21 750 MAD** | **10 250 MAD** | **-11 500 MAD (-52,9 %)** |

Prix operationnel de cette economie : l'equipe fraude doit traiter 234 alertes au lieu de 128 (+90 fausses alertes).

---

## 4. Captures d'execution

### Execution parente et executions enfants (`preparer`, `entrainer`, `evaluer`)

![Parent et enfants dans MLflow](captures/01-parent-enfants.jpg)

### Demonstration du garde-fou (modele refuse a profondeur 2, F1 = 0,2013)

![Refus automatique du modele](captures/02-refus.jpg)

Relance du 23/12/2026 avec `valider` en tete du pipeline (Defi 3), F1 = 0,8659 comme pendant le TP :

- `valider.py` controle les colonnes, les valeurs manquantes, les montants, `nuit`, `freq_24h` et le taux de fraude (bornes dans `params.yaml`).
- Sur le fichier abime de l'enonce, il trouve les 25 valeurs manquantes, les 40 montants negatifs et les valeurs de `nuit` interdites.
- Le code de sortie 1 arrete `pipeline.py` avant la preparation : aucun modele n'est entraine sur ces donnees.

![Pipeline a quatre etapes : valider, preparer, entrainer, evaluer](captures/relance/pipeline_quatre_etapes.png)

![Fichier sain accepte, fichier corrompu refuse avec le code 1](captures/relance/valider_donnees.png)

### Registre MLflow (versions acceptees uniquement) et Defi 1 retenu

![Registre MLflow fraude-tp2](captures/03-registre.jpg)

![Defi 1 journalise dans MLflow](captures/04-defi1-mlflow.jpg)

### Courbe de cout metier selon le seuil de probabilite (Defi 2)

![Courbe du cout selon le seuil](reports/cout_seuil.png)

---

## 5. Reponses aux six questions du compte rendu

1. **Pourquoi l'etape d'entrainement ne doit-elle jamais refaire elle-meme le decoupage train/test ?**  
   La preparation fixe une fois pour toutes les lignes d'entrainement (`train.csv`) et de test (`test.csv`). Si l'entrainement redecoupait les donnees, les differents essais ne seraient plus evalues sur les memes observations, rendant les comparaisons invalides et exposant le pipeline a des fuites de donnees.

2. **Quel interet y a-t-il a structurer les executions en parent et enfants plutot qu'en une seule ?**  
   Le run parent synthetise l'execution complete (parametres, metriques globales, matrice de confusion, statut d'acceptation), tandis que les runs enfants tracent chaque etape individuellement (statut, duree, erreurs). En cas d'echec ou de lenteur, on identifie immediatement l'etape responsable.

3. **Le seuil de validation est fixe a 0,82 : comment le choisir dans un vrai projet ?**  
   On le definit a partir des exigences metier, du niveau de la reference deja en production et d'une evaluation sur un jeu de validation representatif. En detection de fraude, le cout des faux negatifs, le rappel minimal et la capacite de traitement des alertes priment souvent sur un simple F1 global.

4. **Que se passe-t-il si deux developpeurs lancent le pipeline avec des `params.yaml` differents sans le versionner ?**  
   Les modeles et scores divergent sans qu'il soit possible de retrouver quel fichier de parametres a produit quel artefact. Il faut donc versionner `params.yaml` dans Git et le journaliser en artefact MLflow a chaque run.

5. **Quelle etape du pipeline serait la plus couteuse sur un vrai jeu de donnees, et qu'est-ce que cela implique ?**  
   L'entrainement domine souvent sur de grands modeles, mais la preparation peut etre la plus longue en cas de jointures massives ou d'entrees/sorties lourdes. Il faut mesurer la duree reelle de chaque etape afin de mettre en cache les etapes inchangees (comme DVC au TP 04) et dimensionner correctement les ressources.

6. **Avec `stratify=df['fraude']`, le F1 passe de 0,8636 a 0,7849 : le modele est-il devenu moins bon ? Que mesure-t-on reellement ?**  
   Non : la stratification change les lignes qui tombent dans le jeu d'entrainement et dans le jeu de test. On evalue donc un autre modele ajuste sur un autre echantillon de test. Une comparaison fiable exige de conserver exactement le meme split (ou une validation croisee multi-plis avec dispersion).
