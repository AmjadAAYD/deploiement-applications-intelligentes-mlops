# Comparatif TP5

Amjad AAYD | 5IASD1 | 22 octobre 2026

| Approche | F1 classe 1 | Temps humain | Temps machine | Coût logiciel local | Explicabilité | Export ou trace |
|---|---:|---|---|---|---|---|
| Manuel TP3 Random Forest | 0,8669 | Non chronométré | Non relevé | 0 MAD | Réglages explicites, modèle d’ensemble | Modèle MLflow enregistré au TP3 |
| FLAML 60 s XGBoost | 0,8550 | Non chronométré | 60,5 s | 0 MAD | Configuration lisible, recherche automatique | Paramètres et métriques MLflow, journal local séparé |
| Orange Gradient Boosting | 0,837 | Non chronométré | Non relevé | 0 MAD | Workflow lisible, erreurs visualisées | fraude-gb.pkcls et fraude-tp5.ows |
| KNIME Gradient Boosted Trees | 0,8065 | Non chronométré | Non relevé | 0 MAD | Nœuds séparés et Scorer | tp5-fraude.knwf |
| KNIME Random Forest, corrigé le 23 décembre 2026 (meilleur hors AutoML) | 0,8222 | Non chronométré | Non relevé | 0 MAD | Nœuds séparés et Scorer | tp5-fraude-rf-corrige.knwf |
| KNIME AutoML XGBoost Trees | 0,8426 | Non chronométré | Non relevé | 0 MAD | Classement, paramètres et workflow capturé | models/data preparation |

Les coûts ne comprennent ni matériel ni électricité ni hébergement. Les temps non relevés sont indiqués comme tels.
Les partitions diffèrent : FLAML 75/25 non stratifié, Orange et KNIME manuel 75/25 stratifiés,
AutoML KNIME 80/20 et validation croisée 4 plis. Ce tableau ne prouve pas un classement général des outils.

1. Manuel : contrôle fin de la préparation, des paramètres et de la mise en service ; plus de code à maintenir.
2. FLAML : recherche rapide pour une équipe Python ; le choix des données et l’évaluation restent à sa charge.
3. Orange : apprentissage et exploration visuelle ; servir le modèle exige un développement supplémentaire.
4. KNIME manuel : processus explicite et répétable pour les analystes ; les réglages et extensions demandent de l’attention.
5. KNIME AutoML : comparaison visuelle automatisée ; vérifier les métriques, la classe positive et le workflow exporté.
