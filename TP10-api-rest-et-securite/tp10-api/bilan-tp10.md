# TP 10 - Bilan

## Mesures (etapes 6 et 7)

| Mesure                         | req/s | mediane  | p95      |
|--------------------------------|-------|----------|----------|
| Modele charge une seule fois   | 28    | 28.3 ms  | 51.1 ms  |
| Modele recharge a chaque appel | 9     | 111.2 ms | 135.8 ms |
| 1 processus, 20 clients        | 27    | 729.5 ms | 900.2 ms |
| 2 processus, 20 clients        | 44    | 439.4 ms | 846.5 ms |

## Securite (etapes 9 a 16)

| Pratique            | Attaque            | Brouillon                                                                             | Version securisee                                                                   |
|---------------------|--------------------|---------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------|
| 1 HTTPS             | espion             | Cle X-API-Key: admin et JSON (287 octets) lus en clair sur port 9001                  | Octets TLS chiffres (517, 80, 286, 83 octets) sur port 9443, reponse 200 OK         |
| 2 Cle d'API         | dictionnaire       | Cle 'admin' trouvee au 11e essai (HTTP 200)                                           | 14 essais tous refuses (401); cle aleatoire 43 car. + compare_digest                |
| 3 Secrets           | docker history     | CLE_API="admin" dans brouillon.py; ENV API_KEY=k3y-ex3mple-2026 fuite dans history/printenv | os.environ["API_KEY"] via --env-file .env; aucune fuite dans docker history/printenv (exit 1) |
| 4 Validation        | entrees piegees    | 200 sur montant=-5000, nuit=7, role=admin; 500 sur texte/manquant/1e300               | Toutes les 6 entrees refusees en 422 par schema Transaction (Field, extra="forbid") |
| 5 Limite de debit   | 100 requetes       | 100 HTTP 200 en 3.2 s, aucune limitation                                              | 60 HTTP 200 puis 40 HTTP 429 en 1.9 s (appel suivant: 429 Too Many Requests)        |
| 6 Erreurs discretes | montant = abc      | HTTP 500 avec 6884 car. de traceback (chemin, ligne 22, libs); 21 car. si debug=False | HTTP 422 JSON concis (151 car.) sans traceback ni chemin serveur                    |
| 7 Sans privileges   | touch dans models/ | Conteneur mauvais (whoami=root): touch models/modele_pirate.pkl reussit (root:root)   | Conteneur securisee (USER app, whoami=app): touch -> Permission denied sur models/  |
| 8 Journal           | lecture des logs   | Fuite de cle=admin et donnees={...} sur 111 lignes + traces completes                 | prediction id=..., version, proba, duree_ms sans secret ni PII + alertes 401/422/429|
