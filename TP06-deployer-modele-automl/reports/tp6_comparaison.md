# TP6 - Amjad AAYD - 5IASD1

| Critere | Manuel TP3 | H2O AutoML | FLAML |
|---|---|---|---|
| F1 test | 0.8669 (historique, non recalcule) | 0.8623 | 0.8359 |
| Modele | RF 500, profondeur 16 (historique) | Stacked Ensemble | LightGBM |
| Mediane HTTP | Non mesuree | 492.84 ms (reprise sur 8102) | 11.21 ms |
| p95 HTTP | Non mesure | 526.78 ms | 30.21 ms |
| Package MLflow | Non mesure | 5356725 octets | 46226 octets |
| Dependances | Python et bibliotheques | Python, Java, serveur H2O | Python et bibliotheques |
| Sans serveur H2O | Sans dependance H2O | HTTP 400 | HTTP 200 |

Les tailles comparent les packages MLflow complets. Les latences proviennent de 50 appels reussis. Une autre serie de reprise sur 8100 donne 252.8 ms de mediane et 459.8 ms de p95. Les mesures fluctuent avec la charge. Le meilleur F1 ne suffit pas a choisir un modele de production.
