# Comparatif TP5

Amjad AAYD | 5IASD1 | 22 octobre 2026

| Approche | F1 classe 1 | Temps humain | Temps machine | Coût logiciel local | Explicabilité | Export ou trace |
|---|---:|---|---|---|---|---|
| Manuel TP3 Random Forest | 0,8669 | ≈ 2 h (a) | 19,3 s (b) | 0 MAD | Réglages explicites, modèle d’ensemble | Modèle MLflow enregistré au TP3 |
| FLAML 60 s XGBoost | 0,8550 | 5 min (a) | 60,5 s | 0 MAD | Configuration lisible, recherche automatique | Paramètres et métriques MLflow, journal local séparé |
| Orange Gradient Boosting | 0,837 | 22 min au plus (c) | ≈ 0,5 s (d) | 0 MAD | Workflow lisible, erreurs visualisées | fraude-gb.pkcls et fraude-tp5.ows |
| KNIME Gradient Boosted Trees | 0,8065 | 29 min (e) | 1 s + 2 s (e) | 0 MAD | Nœuds séparés et Scorer | tp5-fraude.knwf |
| KNIME Random Forest, corrigé le 23 décembre 2026 (meilleur hors AutoML) | 0,8222 | Même session (e) | 1 s (f) | 0 MAD | Nœuds séparés et Scorer | tp5-fraude-rf-corrige.knwf |
| KNIME AutoML XGBoost Trees | 0,8426 | 4 min (e) | 28 à 34 s (e) | 0 MAD | Classement, paramètres et workflow capturé | models/data preparation |

Les coûts ne comprennent ni matériel ni électricité ni hébergement. D'où viennent les temps :

- (a) valeur donnée dans l'énoncé du TP (étape 11) ; je ne l'ai pas chronométrée.
- (b) durée du run `rf-500-16` dans MLflow, relancé le 23/12/2026, journalisation comprise.
- (c) temps écoulé entre la fin de `flaml.log` (15:54) et l'enregistrement de `fraude-tp5.ows` (16:16). C'est un maximum, pas un temps de travail mesuré.
- (d) une évaluation 75/25 du Gradient Boosting avec les mêmes réglages dans Orange 3.40, relancée le 23/12/2026.
- (e) journal de KNIME du 22/10/2026 : 17:19 à 17:48 pour le workflow à trois modèles, 17:48 à 17:52 jusqu'au premier résultat AutoML ; durées des nœuds (apprentissage + prédiction, puis trois exécutions du composant AutoML).
- (f) nœud Random Forest Learner du workflow corrigé, journal KNIME du 23/12/2026.

Les temps humains de KNIME sont donc du temps de session écoulé, lecture de l'énoncé comprise.

Les partitions diffèrent : FLAML 75/25 non stratifié, Orange et KNIME manuel 75/25 stratifiés,
AutoML KNIME 80/20 et validation croisée 4 plis. Ce tableau ne prouve pas un classement général des outils.

1. Manuel : contrôle fin de la préparation, des paramètres et de la mise en service ; plus de code à maintenir.
2. FLAML : recherche rapide pour une équipe Python ; le choix des données et l’évaluation restent à sa charge.
3. Orange : apprentissage et exploration visuelle ; servir le modèle exige un développement supplémentaire.
4. KNIME manuel : processus explicite et répétable pour les analystes ; les réglages et extensions demandent de l’attention.
5. KNIME AutoML : comparaison visuelle automatisée ; vérifier les métriques, la classe positive et le workflow exporté.
