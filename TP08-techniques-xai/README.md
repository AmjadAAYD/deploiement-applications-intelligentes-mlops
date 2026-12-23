# TP 08 : Appliquer des techniques d'explicabilite (XAI)

**Module :** Deploiement d'applications intelligentes (MLOps)  
**Auteur :** Amjad AAYD (5IASD1, EMSI Rabat, travail individuel)  
**Compte rendu PDF :** [Compte_Rendu_TP08_Amjad_AAYD.pdf](./Compte_Rendu_TP08_Amjad_AAYD.pdf)  
**Fiche modele :** [MODEL_CARD.md](./MODEL_CARD.md)

---

## 1. Objectif et protocole

Ce TP applique l'ensemble des techniques XAI du cours au modele de detection de fraude (`RandomForestClassifier`, 300 arbres, profondeur 12, `F1 = 0,8636`) autour du dossier de **Mme Benali** (paiement de nuit, 30 mois d'anciennete, 4 operations sur 24 h ; 1 800 MAD en valeur litterale du support et 2 340 MAD en valeur equivalente dans l'echelle v2 x1,3 du TP 04, ou `P(fraude) = 0,8899`) :

- **Partie A (Python) :** importance MDI vs permutation, courbes PDP/ICE, SHAP local et global (`TreeExplainer`), LIME et test de stabilite sur 5 graines, recherche de contrefactuels actionnables, detection d'une fuite de donnees (`statut_enquete`), modeles intrinsequement interpretables (logistique + `log(montant)`, arbre profondeur 3, EBM, contraintes de monotonie, substitut), audit d'equite Fairlearn, journalisation MLflow et redaction de `MODEL_CARD.md`.
- **Partie B (outils des TP 5 a 7) :** explications sans code avec l'add-on **Explain d'Orange**, contributions SHAP log-cote avec **H2O-3**, et **garde-fou automatique d'explicabilite dans Prefect** (`controle-explicabilite`).

---

## 2. Contenu du dossier

```text
TP08-techniques-xai/
├── requirements.txt
├── MODEL_CARD.md                       # Fiche modele complete (usage, limites, equite)
├── src/                                # 14 scripts Python (xai_commun, importance, pdp,
│                                       # local, global, lime, contrefactuel, fuite, lisibles,
│                                       # ebm_monotonie, equite, journaliser, h2o_xai, flow_xai)
├── orange/
│   ├── benali.csv                      # Dossier Mme Benali (cas equivalent)
│   └── explication-tp8.ows             # Workflow Orange Explain complet
├── sorties/                            # 22 journaux texte bruts des executions
├── captures/
│   ├── *.png                           # 9 captures (Orange Explain, Prefect ; MLflow repris le 23/12/2026)
│   └── figures/*.png                   # 7 figures (SHAP, PDP/ICE, monotonie, H2O SHAP)
└── Compte_Rendu_TP08_Amjad_AAYD.pdf    # Compte rendu avec captures
```

Les scripts lisent `data/transactions.csv` (version v2) et `models/model.pkl`. Pour les recreer, depuis la racine du depot :

```powershell
python outils/generer_modele.py TP08-techniques-xai --donnees v2 --copier-csv
cd TP08-techniques-xai
python src/xai_importance.py
```

---

## 3. Synthese des resultats cles

### Phrase client et contrefactuel pour Mme Benali

- **Explication client :** *"Votre paiement a ete mis en attente principalement parce qu'il a ete effectue la nuit et que son montant est eleve ; votre anciennete a peu pese dans la decision."*
- **Contrefactuel actionnable :** *"Un paiement d'un montant inferieur ou egal a 530 MAD (690 MAD dans l'echelle v2) aurait ete accepte sans verification (probabilite 0,43 < 0,50)."*

### Synthese comparative : le meme dossier dans cinq outils (Etape 15)

| Outil | Prediction | Deux causes principales | Forme de l'explication | Exact / approche | Niveau de code |
| :--- | :---: | :--- | :--- | :--- | :--- |
| Forêt + SHAP (Python, cas equiv.) | 0,890 | `nuit` (+0,37), `montant` (+0,36) | Probabilite | Exact (arbres) | Python |
| Foret + LIME (Python, graine 0) | 0,890 | `montant` (+0,46), `nuit` (+0,24) | Regle locale | Approche (instable sur faibles variables) | Python |
| Arbre profondeur 3 | 0,983 | `montant > 1 957,4` et `nuit = 1` | Regle directe | Exact (modele lisible) | Python |
| EBM (InterpretML) | 0,984 | `montant` (+5,69), `nuit` (+4,37) | Log-cote | Exact (additif) | Python |
| Orange (add-on Explain) | 0,91 | `montant` (+0,38), `nuit` (+0,35 = 0,18+0,17) | Probabilite additive | Approche / echantillonne | Sans code |
| H2O GBM (remplacement Windows) | 0,968 | `montant` (+4,41), `nuit` (+3,65) | Log-cote | Exact (arbres) | Python + serveur H2O |

### Modeles interpretables, fuite et equite

- **Performances :** Foret (F1 = 0,8636), Logistique + `log(montant)` (**F1 = 0,8593**, ecart de seulement 0,0043), EBM (**F1 = 0,8538**).
- **Fuite demasquee (Etape 7) :** ajout de `statut_enquete` -> F1 saute a **0,9323** ; l'importance par permutation place `statut_enquete` a **0,754** (63,6 % de la somme) devant `montant` (0,285).
- **Equite Fairlearn (Etape 10) :** taux de fausses alertes chez les clients honnetes de **2,13 %** pour le groupe B contre **1,08 %** pour le groupe A (ecart 1,05 point) via la variable proxy `anciennete`, tandis que le rappel reste quasi egal (0,855 pour B, 0,846 pour A).
- **Garde-fou Prefect (Etape 14) :** `accomplished-perch` (**Completed** : `montant` en tete a 44 %, toutes colonnes autorisees) vs `spirited-rattlesnake` (**Failed** : `ValueError("variables non autorisees : ['statut_enquete']")`).

---

## 4. Captures et figures

### SHAP local (Mme Benali), SHAP global, dependance, PDP/ICE et monotonie

![SHAP local Mme Benali](captures/figures/shap_benali_eq.png)

![SHAP global beeswarm](captures/figures/shap_global.png)

![Dependance SHAP montant et nuit](captures/figures/shap_montant.png)

![PDP et ICE montant et anciennete](captures/figures/pdp_ice.png)

![Contrainte de monotonie sur anciennete](captures/figures/monotonie.png)

### Partie B : Orange Explain, H2O SHAP, MLflow et garde-fou Prefect

![Workflow Orange Explain](captures/orange_workflow.png)

![Orange Explain Prediction classe 1 Mme Benali](captures/orange_explain_prediction_classe1.png)

![Orange Explain Model](captures/orange_explain_model.png)

![Orange ICE montant](captures/orange_ice_montant.png)

![H2O SHAP beeswarm](captures/figures/h2o_shap.png)

![MLflow experience TP8 et artefacts XAI](captures/mlflow_run_artefacts.png)

![Garde-fou d'explicabilite Prefect Completed et Failed](captures/prefect_runs.png)

---

## 5. Reponses aux neuf questions du compte rendu

1. **Phrase client, contrefactuel et pourquoi pas "ayez 92 mois d'anciennete" :**  
   Un contrefactuel doit etre **actionnable** : la cliente ne peut pas modifier son anciennete bancaire a la demande, alors qu'elle peut ajuster le montant ou effectuer son paiement en journee.

2. **Classement MDI vs permutation vs SHAP global ; pourquoi `nuit` vaut 0,093 en MDI et 0,193 en permutation ?**  
   Les classements different apres `montant` (toujours 1er). La MDI mesure la reduction d'impurete a l'entrainement et favorise les variables continues offrant de nombreux seuils, penalisant la variable binaire `nuit` (1 seule coupure possible). La permutation mesure la chute reelle du F1 sur le test : brouiller `nuit` perturbe fortement les decisions (0,193).

3. **Stabilite de LIME et regle avant communication au client :**  
   Sur 5 graines, `montant` (+0,38 a +0,50) et `nuit` (+0,18 a +0,25) restent stables, alors que `anciennete` (-0,007 a +0,060) et `freq_24h` (-0,037 a +0,012) changent de signe. Regle : repeter sur plusieurs graines avec un voisinage suffisant et ne communiquer que les facteurs de signe constant et d'amplitude significative.

4. **Quelle information a revele la fuite et pourquoi F1 = 0,93 aurait du alerter ?**  
   L'importance par permutation a expose `statut_enquete` (0,754) tres loin devant `montant` (0,285). Un bond soudain de 0,8636 a 0,9323 apres l'ajout d'une seule colonne est un signal classique de fuite de cible (information post-decision).

5. **Logistique + `log(montant)` (0,8593) vs Foret (0,8636) : quel modele en production ?**  
   Pour motiver des blocages de paiement soumis a revue humaine (loi 09-08, art. 11), la regression logistique avec `log(montant)` (ou l'EBM a 0,8538) offre une explicabilite exacte et auditable pour une perte de F1 minime (0,0043 sur un seul split), la foret restant un modele de reference interne.

6. **Pourquoi le groupe B subit-il deux fois plus de fausses alertes, et quelle metrique d'equite choisir ?**  
   Le modele ne voit pas l'attribut groupe, mais `anciennete` agit comme variable proxy (le groupe B compte davantage de comptes recents, plus risques). L'ecart porte sur le taux de fausses alertes chez les clients legitimes (2,13 % vs 1,08 %) : la metrique pertinente est donc l'ecart de faux positifs (egalite des chances sur les honnetes), pas la parite demographique qui degraderait la detection.

7. **Comment comparer honnetement des explications venant d'outils differents ?**  
   Verifier la nature de l'echelle (probabilite vs log-cote vs regle), regrouper les colonnes encodees (`nuit=0` + `nuit=1` dans Orange), rappeler que les modeles sous-jacents different, verifier l'additivite (`base + somme = sortie`) et comparer d'abord les signes et les rangs.

8. **Si la colonne fautive s'appelait `montant_verifie`, quel garde-fou la detecterait encore ?**  
   Le garde-fou 1 (liste blanche `AUTORISEES`) la bloquerait aussi par son nom. Meme ajoutee a la liste autorisee, le garde-fou 2 (concentration maximale 60 %) la rejette car sa part vaut `0,754 / (0,754 + 0,285 + 0,056 + 0,046 + 0,045) = 63,6 % > 60 %`.

9. **Quels elements permettent de reconstituer la decision de Mme Benali dans six mois ?**  
   Le commit Git et les scripts `src/`, le binaire `model.pkl` conserve dans DVC/MLflow, l'empreinte MD5 des donnees (`21e203794a21e494f757ce4d886c6265`), le decoupage et les graines, les valeurs d'entree exactes, les versions des bibliotheques (`shap 0.54.1`, `scikit-learn 1.9.1`), le run MLflow (`be14a5ed0bbb48e0adaf2065dbecad02`) et `MODEL_CARD.md`.
