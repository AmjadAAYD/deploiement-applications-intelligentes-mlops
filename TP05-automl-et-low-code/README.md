# TP 05 : Explorer les plateformes AutoML et low-code (FLAML, Orange, KNIME)

**Module :** Deploiement d'applications intelligentes (MLOps)  
**Auteur :** Amjad AAYD (5IASD1, EMSI Rabat, travail individuel)  
**Compte rendu PDF :** [Compte_Rendu_TP05_Amjad_AAYD.pdf](./Compte_Rendu_TP05_Amjad_AAYD.pdf)

---

## 1. Objectif et protocole

Ce TP compare quatre facons de construire un modele de detection de fraude sur le meme fichier `transactions.csv` (v1 originale, 5 000 lignes, 568 fraudes soit 11,36 %, MD5 `cf9f6f86c141e7df32c61715c493483f`) :

1. **Reference Python et reglage manuel (TP 03)** : Logistic Regression (`F1 = 0,7407`) et Random Forest regle (`F1 = 0,8669`).
2. **AutoML local en Python (FLAML 2.7.0)** : trois budgets croissants (10 s, 60 s, 120 s) journalises dans MLflow (`tp5-automl`) avec historique `reports/flaml.log`.
3. **Low-code visuel (Orange Data Mining)** : 5 modeles compares avant/apres normalisation de kNN et passage a 100 arbres, matrice de confusion, ROC, sauvegarde `.ows` et `.pkcls`.
4. **Low-code analytique (KNIME Analytics Platform)** : workflow a 3 modeles (Logistic Regression, Random Forest, Gradient Boosted Trees) + composant AutoML du KNIME Hub et export de deploiement `.knwf`.

---

## 2. Contenu du dossier

```text
TP05-automl-et-low-code/
├── src/
│   ├── reference.py                    # Modele de reference (LogisticRegression)
│   └── automl.py                       # Recherche FLAML + suivi MLflow
├── workflows/
│   ├── fraude-tp5.ows                  # Workflow Orange complet
│   ├── tp5-fraude.knwf                 # Archive KNIME d'origine avec resultats
│   └── tp5-fraude-rf-corrige.knwf      # Meme workflow, Random Forest corrige et reexecute
├── models/
│   └── fraude-gb.pkcls                 # Modele Gradient Boosting exporte d'Orange
├── requirements.txt
├── reports/
│   ├── comparatif.md                   # Tableau comparatif des approches
│   └── flaml.log                       # Journal JSON des essais FLAML
├── captures/                           # 12 captures (MLflow, Orange, KNIME, AutoML)
└── Compte_Rendu_TP05_Amjad_AAYD.pdf    # Compte rendu avec captures (12 pages)
```

Les scripts lisent `data/transactions.csv`, a copier depuis le TP 02 :

```powershell
python -m pip install -r requirements.txt
mkdir data
Copy-Item ../TP02-pipeline-mlops-simple/data/transactions.csv data/
python src/reference.py
```

---

## 3. Resultats mesures et tableau comparatif

### Budgets FLAML (experience MLflow `tp5-automl`)

| Budget | Modele retenu | F1 test | Duree enregistree | Gain de F1 |
| :---: | :--- | :---: | :---: | :---: |
| 10 s | XGBoost | 0,8359 | 10,1 s | Reference AutoML |
| 60 s | XGBoost | 0,8550 | 60,5 s | +0,0191 |
| 120 s | LightGBM | **0,8636** | 120,2 s | +0,0086 (rendement decroissant) |

### Orange (Test and Score sur 1 250 transactions, classe cible 1)

| Modele | F1 initial | F1 apres amelioration | Remarque |
| :--- | :---: | :---: | :--- |
| Logistic Regression | 0,781 | 0,781 | Reference lineaire |
| kNN | 0,478 | **0,780** | +0,302 grace a `Normalize Features` |
| Tree | 0,756 | 0,756 | Arbre simple |
| Random Forest | 0,813 (10 arbres) | **0,833** (100 arbres) | `Replicable training` coche |
| **Gradient Boosting** | **0,837** | **0,837** | **Meilleur modele Orange (AUC 0,989, 29 FN, 15 FP)** |

### KNIME (hors AutoML et composant AutoML 4-fold CV)

| Modele KNIME | Precision (cl. 1) | Rappel (cl. 1) | F1 (cl. 1) |
| :--- | :---: | :---: | :---: |
| Logistic Regression (IRLS) | 0,8727 | 0,6761 | 0,7619 |
| Gradient Boosted Trees (prof. 4) | 0,9434 | 0,7042 | 0,8065 |
| Random Forest (corrige le 23/12/2026) | 0,8672 | 0,7817 | **0,8222** |
| **Composant AutoML : XGBoost Trees** | - | - | **0,8426** (1er sur 8 modeles) |

**Correction du Random Forest.** Dans le premier workflow, le F1 tombait a 0,0676 (5 fraudes trouvees sur 142). Cause : l'option `Use different set of attributes for each tree node` etait decochee ; avec un echantillonnage en racine carree, chaque arbre ne voyait que 2 colonnes sur 4, fixees pour tout l'arbre. Une fois l'option cochee, avec la meme partition et la meme graine : 111 fraudes trouvees, 17 fausses alertes, 31 oubliees, soit F1 = 0,8222. Workflow corrige : `workflows/tp5-fraude-rf-corrige.knwf` ; le premier est conserve, car le PDF le commente.

### Synthese comparative

Temps humain et temps machine : voir [comparatif.md](reports/comparatif.md), avec la source de chaque valeur.

| Approche | F1 classe 1 | Cout licence | Explicabilite | Export / Deploiement |
| :--- | :---: | :---: | :--- | :--- |
| Manuel (TP 03, RF 500/16) | **0,8669** | 0 MAD | Totale (code) | MLflow (`MLmodel` + HTTP) |
| FLAML 120 s (LightGBM) | **0,8636** | 0 MAD | Bonne | Python / MLflow |
| Orange (Gradient Boosting) | 0,837 | 0 MAD | Visuelle (matrice, ROC) | `.ows` + `.pkcls` |
| KNIME hors AutoML (Random Forest corrige) | 0,8222 | 0 MAD | Visuelle (noeuds explicites) | `.knwf` |
| KNIME AutoML (XGBoost) | 0,8426 | 0 MAD | Classement + parametres | Workflow de deploiement |

---

## 4. Captures d'execution

### Suivi FLAML dans MLflow

![Executions FLAML dans MLflow](captures/01_mlflow.png)

### Orange : scores avant/apres amelioration, matrice de confusion et courbe ROC

![Orange scores avant amelioration](captures/02_orange_avant.png)

![Orange scores apres normalisation et 100 arbres](captures/03_orange_apres.png)

![Matrice de confusion Gradient Boosting Orange](captures/04_orange_matrice.png)

![Courbe ROC classe 1 Orange](captures/05_orange_roc.png)

### KNIME : Scorers, classement AutoML et export du workflow

![KNIME Scorer Logistic Regression](captures/06_knime_logistique.png)

![KNIME Scorer Gradient Boosted Trees](captures/07_knime_gb.png)

![KNIME composant AutoML classement](captures/08_automl_classement.png)

![KNIME selection XGBoost exportee](captures/11_export_selection.png)

![Fichiers de deploiement exportes par KNIME](captures/10_export_fichiers.png)

---

## 5. Reponses aux sept questions du compte rendu

1. **Pourquoi kNN a-t-il 0,904 d'exactitude (CA) mais seulement 0,478 de F1, et pourquoi la normalisation le fait-elle passer a 0,780 ?**  
   Avec seulement 11,36 % de fraudes, predire majoritairement 0 assure une exactitude elevee tout en manquant la majorite des fraudes (rappel = 0,387). Comme kNN repose sur des distances euclidiennes, `montant` (en milliers de MAD) ecrase `nuit` (0/1) et `freq_24h`. La normalisation remet toutes les variables sur une echelle comparable, faisant bondir le rappel a 0,761 et le F1 a 0,780.

2. **Pourquoi la non-reproductibilite sans `Replicable training` est-elle un probleme en MLOps ? Equivalents KNIME / Python :**  
   Si le F1 varie a chaque execution sur le meme code, il devient impossible de diagnostiquer une regression ou de comparer objectivement deux versions. Les equivalents sont `Use static random seed` dans KNIME, `random_state` dans scikit-learn et `seed` dans FLAML (un budget en temps pur reste toutefois sensible a la charge machine).

3. **Matrice Orange (29 fraudes manquees, 15 fausses alertes) : laquelle coute le plus cher, et quel reglage deplacer ?**  
   Une fraude manquee (FN) entraine une perte financiere directe, tandis qu'une fausse alerte (FP) genere un cout de traitement humain et de friction client. Selon le ratio de cout bancaire, abaisser le seuil de decision de probabilite augmente le rappel (moins de fraudes manquees) au prix de davantage de fausses alertes ; ce seuil doit etre calibre sur un jeu de validation separe.

4. **Pourquoi KNIME exige-t-il `Number to String`, quel est l'equivalent dans Orange et que se passe-t-il en cas d'oubli ?**  
   Les Learners de classification de KNIME attendent une cible nominale (chaine de caracteres) plutot qu'un entier 0/1. Dans Orange, le geste equivalent consiste a definir `fraude` en `categorical` et `target` dans le widget File. Sans cela, la colonne est ignoree comme cible de classification ou traitee en regression.

5. **Comparaison KNIME AutoML vs FLAML : ce qui est automatise, ce qui reste humain et les traces produites :**  
   Les deux automatisent la selection d'algorithmes et la recherche d'hyperparametres. FLAML opere par code Python avec budget temporel, trace MLflow et `flaml.log` ; KNIME AutoML integre pretraitement, validation croisee visuelle et export de workflow. Dans les deux cas, la qualite des donnees, le choix de la cible, la metrique metier, la detection des fuites et la decision de mise en production restent humains.

6. **Versionnement de `.ows`, `.knwf` et `.pkcls`, et ce qui manque pour la production :**  
   Le fichier leger `.ows` se versionne directement dans Git ; les archives volumineuses `.knwf` (avec donnees executees) et le modele binaire `.pkcls` se versionnent avec DVC (pointeurs dans Git, contenu en stockage distant). Orange ne dispose pas d'un serveur d'inference natif (il faut du code Python/API), et KNIME Analytics Platform seul ne fournit ni exposition REST ni planification serveur (qui relevent de KNIME Business Hub).

7. **Des scores legerement inferieurs remettent-ils en cause l'interet du low-code ?**  
   Non. Les ecarts de quelques centiemes de F1 s'expliquent aussi par des protocoles de partage differents. Orange excelle pour l'exploration rapide et l'enseignement visuel, KNIME pour des analystes construisant des flux visuels auditables, et FLAML pour des equipes Python voulant explorer rapidement plusieurs familles de modeles avant industrialisation.
