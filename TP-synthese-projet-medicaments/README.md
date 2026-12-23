# TP de Synthese : Projet Medicaments (Referentiel CNOPS)

**Module :** Deploiement d'applications intelligentes (MLOps, synthese des TP 1, 2 et 3)  
**Auteur :** Amjad AAYD (5IASD1, EMSI Rabat, travail individuel)  
**Compte rendu PDF :** [Compte_Rendu_Projet_Medicaments_Amjad_AAYD.pdf](./Compte_Rendu_Projet_Medicaments_Amjad_AAYD.pdf)

---

## 1. Contexte et cahier des charges

Ce projet de synthese applique de bout en bout les acquis des TP 1, 2 et 3 sur un jeu de donnees reel publie sur le portail Open Data du Maroc (`data.gov.ma`, referentiel des medicaments CNOPS 2014, licence ODbL) : **5 917 presentations**, **1 134 molecules (DCI)**, **3 031 princeps (classe 0)** et **2 886 generiques (classe 1)**.

L'objectif est de predire si une presentation est un generique ou un princeps a partir des variables de prix (`ppv`, `ph`, `prix_br`), dosage (`dosage1`), remboursement (`taux`), ratios (`ratio_hopital`, `ratio_remboursement`) et concurrence par molecule (`nombre_presentations_dci`), sans utiliser `RandomForestClassifier` ni `LightGBM`, avec un seuil d'acceptation `F1 >= 0,75` lu dans `params.yaml`.

---

## 2. Contenu du dossier et reproduction

```text
TP-synthese-projet-medicaments/
├── ATTRIBUTION_DONNEES.md                        # Licence ODbL et provenance CNOPS
├── MLproject                                     # Point d'entree MLflow
├── params.yaml                                   # Parametres et seuil f1_min = 0.75
├── pipeline.py                                   # Orchestrateur parent/enfants + refus code 2
├── requirements.txt
├── configs/                                      # production.yaml, simple.yaml, faible.yaml
├── data/brut/
│   ├── medicaments.csv                           # Export CSV du XLSX officiel (MD5 e0dd4adc...)
│   ├── ref-des-medicaments-cnops-2014.xlsx       # Fichier officiel d'origine (530 243 octets, MD5 68a57c72...)
│   └── source_metadata.json
├── src/                                          # common, auditer_source, explorer, comparer,
│                                                 # preparer, entrainer, evaluer, registre, test_http
├── reports/                                      # Metriques JSON, matrices de confusion, model_package/
│   └── traces/                                   # Journaux complets des executions du 10/10/2026
├── Annexe_Code.html                              # Code complet commente (cite dans le PDF)
├── captures/                                     # 12 captures Phases A-D + 4 figures analytiques
│   └── relance/                                  # Fenetre PowerShell du 23/12/2026
└── Compte_Rendu_Projet_Medicaments_Amjad_AAYD.pdf
```

Reproduction en trois commandes :

```powershell
python -m pip install -r requirements.txt
python -m mlflow server --backend-store-uri sqlite:///mlflow.db --serve-artifacts --artifacts-destination ./mlartifacts --host 127.0.0.1 --port 5000 --workers 1
python pipeline.py
```

Testees le 23/12/2026 dans un environnement vierge (Python 3.12, `pip`) : F1 = 0,794674 accepte ; avec `configs/faible.yaml`, F1 = 0,736766 refuse, code de sortie 2.

---

## 3. Resultats mesures (Phases A a D et bonus)

### Phase B : Comparaison de cinq algorithmes sur quatre familles (8 variables, split 75 % / 25 %, graine 42)

| Algorithme | Famille | F1 test | Precision | Rappel | Duree fit (s) |
| :--- | :--- | :---: | :---: | :---: | :---: |
| Logistic Regression | Lineaire | 0,7368 | 0,7571 | 0,7175 | 0,0268 |
| KNN | Voisinage | 0,7673 | 0,7463 | 0,7895 | 0,0217 |
| Decision Tree | Arbre seul | 0,7646 | 0,7375 | 0,7938 | 0,0362 |
| **Gradient Boosting (retenu)** | **Boosting** | **0,7947** | **0,7886** | **0,8008** | **2,2183** |
| HistGradientBoosting | Boosting | 0,7900 | 0,7781 | 0,8023 | 0,4255 |

### Bonus : Ablation et evaluation honnete par molecule (`GroupShuffleSplit`)

- Sans `nombre_presentations_dci`, le meilleur F1 plafonne a **0,7112** (gain net de la variable construite sur Gradient Boosting : **+0,0835**).
- Sur le split aleatoire, 250 / 1 480 lignes de test ont un doublon exact hors `CODE` dans le train et 1 341 / 1 480 partagent leur DCI avec le train.
- Avec `GroupShuffleSplit` par DCI (molecules inedites en test) : F1 tombe a **0,6515** sans proxy DCI (et **0,0201** si le compte inconnu est mis a 0), ce qui met en evidence la rupture de contexte sur des molecules totalement nouvelles.

### Phases C et D : Garde-fou, registre, rollback et service HTTP

- **Refus automatique :** `python pipeline.py logistique` renvoie `F1 = 0,7368 < 0,75`, tag `validation=refuse`, code de sortie `2` (`FAILED`), aucune version enregistree.
- **Registre `medicament-generique` :** version 1 (`Gradient 200 arbres`, F1 = 0,7947, alias `production`), version 2 (`Gradient 100 arbres`, F1 = 0,7903, alias `staging`).
- **Rollback demontre :** `models:/medicament-generique@production` bascule de v1 vers v2 puis revient a v1 sans modifier le code client.
- **Service HTTP (`127.0.0.1:8000/invocations`) :**
  - Requete valide (ZADRYL generique + URO princeps) -> **HTTP 200** `{"predictions": [1, 0]}`.
  - Requete invalide (`dosage1` omis) -> **HTTP 400** `SCHEMA_ENFORCEMENT_FAILED : Model is missing inputs ['dosage1']`.

---

## 4. Captures et figures analytiques

### Exploration des donnees et comparaison des algorithmes (Phases A & B)

![Distribution des classes et des prix CNOPS](captures/figures/donnees.png)

![Runs MLflow Phase B](captures/B_runs.jpg)

![Comparaison des 5 algorithmes avec et sans compte DCI](captures/figures/comparaison.png)

![Ablation et generalisation GroupShuffleSplit](captures/figures/generalisation.png)

### Pipeline parent/enfants, refus automatique et registre (Phases C & D)

![Run parent accepte dans MLflow, relance du 23/12/2026](captures/C_parent.jpg)

![Run logistique refuse par le garde-fou](captures/C_refused.jpg)

Relance du 23/12/2026 : memes F1, code de sortie 0 pour le modele accepte et 2 pour le refus. Le journal du refus d'origine est dans [refus.txt](reports/traces/refus.txt).

![Pipeline accepte puis refuse dans PowerShell](captures/relance/01_pipeline_accepte_et_refuse.png)

![Version 1 avec alias production](captures/D_production.jpg)

![Journal HTTP valide 200 et invalide 400](captures/D_journal_browser.jpg)

---

## 5. Reponses aux six questions de reflexion

1. **Pourquoi la regression logistique reste-t-elle sous le seuil alors que les methodes a base d'arbres reussissent ?**  
   La regression logistique impose une frontiere de decision lineaire dans l'espace des variables, alors que les prix (fortement asymetriques), les ratios de remboursement et le nombre de presentations par DCI interagissent via des seuils non lineaires que les arbres partitionnent naturellement (0,7947 pour Gradient Boosting contre 0,7368 pour la logistique).

2. **La meilleure variable construite (`nombre_presentations_dci`) est-elle disponible pour un medicament entierement nouveau ?**  
   Non si la molecule (DCI) n'apparait dans aucun referentiel connu au moment de la prediction : son compte dans le jeu d'entrainement vaut 0 et le modele sort de son domaine appris. En production, il faut soit actualiser le referentiel de contexte, soit prevoir un modele de repli sans proxy de concurrence.

3. **Quel risque font courir les lignes presque identiques a un decoupage aleatoire, et comment le mesurer ?**  
   Des presentations quasi identiques (differentes uniquement par le code-barres) peuvent se retrouver simultanement dans l'entrainement et dans le test, ce qui gonfle artificiellement le F1. On le mesure en comptant les doublons hors `CODE` (250/1 480) et en evaluant un split groupe par molecule via `GroupShuffleSplit` (F1 = 0,6515 sans proxy).

4. **Que se serait-il passe dans une chaine automatisee si le pipeline refuse avait termine avec le code de sortie 0 ?**  
   L'orchestrateur (CI/CD ou Prefect) aurait interprete l'execution comme un succes et poursuivi les etapes suivantes (promotion ou deploiement). Renvoyer un code non nul (`SystemExit(2)`) et le statut `FAILED` garantit l'arret automatique de la chaine.

5. **Lors du retour arriere, qu'est-ce qui a change cote serveur et qu'est-ce qui n'a pas change cote application ?**  
   Cote registre, seul l'alias `production` a ete deplace vers la version cible (v2 puis v1). Cote application cliente, ni le code ni l'URI (`models:/medicament-generique@production`) ni le format JSON des requetes n'ont change (un serveur HTTP deja lance doit toutefois recharger le modele pour prendre en compte la nouvelle version).

6. **Deux raisons pour lesquelles un modele base sur 2014 se degraderait aujourd'hui, et comment le detecter :**  
   D'une part, les prix publics, tarifs de reference et politiques de remboursement evoluent (concept drift / covariate drift). D'autre part, de nouvelles molecules apparaissent et d'anciens princeps tombent dans le domaine public, modifiant la distribution de `nombre_presentations_dci`. On le detecte en surveillant la part de DCI inconnues, la derive des distributions de prix/ratios et le F1/rappel sur des echantillons recents etiquetes.
