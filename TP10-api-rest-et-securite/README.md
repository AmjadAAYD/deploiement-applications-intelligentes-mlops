# TP 10 : Construire, deployer et securiser l'API REST du modele

**Module :** Deploiement d'applications intelligentes (MLOps)  
**Auteur :** Amjad AAYD (5IASD1, EMSI Rabat, travail individuel)  
**Compte rendu PDF :** [Compte_Rendu_TP10_Amjad_AAYD.pdf](./Compte_Rendu_TP10_Amjad_AAYD.pdf)  
**Bilan structure :** [bilan-tp10.md](./bilan-tp10.md)

---

## 1. Objectif et deroulement

Ce TP met en oeuvre la conception, les tests, les performances et la securisation d'une API REST ML en local :

- **Partie A :** comparaison directe de Flask (`:5000`) et FastAPI (`:8000`) sur une entree invalide (`montant=abc` -> HTTP 500 HTML vs HTTP 422 JSON explicite).
- **Partie B :** construction de l'API en six etapes (chargement unique, schemas Pydantic d'entree/sortie avec `extra="forbid"`, routes versionnees `/health`, `/v1/model-info`, `/v1/predict`, journalisation, tests automatiques `pytest`), puis benchmarks comparant chargement unique vs rechargement par appel et 1 worker vs 2 workers.
- **Partie C (Audit offensif / defensif) :** confrontation de huit scripts d'attaque entre un brouillon volontairement vulnerable (`api/brouillon.py`, port 8001 HTTP, image `fraude-api:mauvais`) et l'API securisee (`api/main_securisee.py`, port 8443 HTTPS/TLS, image `fraude-api:securisee` non privilegiee).

---

## 2. Contenu du dossier

```text
TP10-api-rest-et-securite/
├── bilan-tp10.md                       # Mesures de performance et matrice des 8 pratiques
├── tp10-api/
│   ├── .env.example                    # Modele de configuration (.env et certs exclus de Git)
│   ├── .dockerignore
│   ├── Dockerfile                      # Image securisee (USER app sans privileges)
│   ├── Dockerfile.mauvais              # Contre-exemple vulnerable (ENV secret, root)
│   ├── requirements.txt / requirements-dev.txt
│   ├── flask_app.py / fastapi_app.py   # Comparaison Partie A
│   ├── appel.py                        # Client universel de verification
│   ├── api/
│   │   ├── main.py                     # API structuree en 6 etapes
│   │   ├── main_lent.py                # Contre-exemple rechargeant model.pkl a chaque appel
│   │   ├── brouillon.py                # Version vulnerable (Partie C)
│   │   └── main_securisee.py           # Version durcie (cle 43 car., Pydantic, rate limit, logs)
│   ├── tests/
│   │   ├── test_api.py                 # 5 tests unitaires Pytest (TestClient)
│   │   └── charge.py                   # Benchmark debit / mediane / p95
│   └── attaques/                       # espion, deviner_cle, entrees_piegees, inonder, provoquer_erreur
├── preuves/                            # Journaux bruts des etapes 2, 4, 5 et 6
├── captures/                           # 9 captures reelles (Etapes 2 a 16)
└── Compte_Rendu_TP10_Amjad_AAYD.pdf    # Compte rendu avec captures
```

Lancer les tests (PowerShell, depuis `tp10-api/`) :

```powershell
pip install -r requirements-dev.txt
python ../../outils/generer_modele.py .
python -m pytest -q
```

Pour la version securisee (cle et certificat locaux, jamais dans Git) :

```powershell
python -c "import secrets; open('.env', 'w').write('API_KEY=' + secrets.token_urlsafe(32))"
New-Item -ItemType Directory -Force certs | Out-Null
python -m trustme -d certs
uvicorn api.main_securisee:app --port 8443 --env-file .env --ssl-certfile certs/server.pem --ssl-keyfile certs/server.key
```

---

## 3. Resultats mesures

### Parties A et B : Tests unitaires et benchmarks (Etapes 5, 6 et 7)

- **Pytest (Etape 5) :** `5 passed` en 4,99 s (`test_health`, `test_prediction_benali`, `test_montant_negatif`, `test_champ_manquant`, `test_champ_inconnu`).
- **Fil rouge Mme Benali :** probabilite constante **0,8899** (`fraude = true`).

| Scenario de mesure | Debit (req/s) | Mediane | p95 | Observation |
| :--- | :---: | :---: | :---: | :--- |
| Modele charge une fois (`api.main`, 200 req, 1 client) | **28** | **28,3 ms** | 51,1 ms | Reference |
| Modele recharge a chaque appel (`main_lent`, 200 req) | 9 | 111,2 ms | 135,8 ms | **3,93x plus lent** |
| 1 processus (`uvicorn`, 400 req, 20 clients) | 27 | 729,5 ms | 900,2 ms | Contention CPU |
| 2 processus (`--workers 2`, 400 req, 20 clients) | **44** | **439,4 ms** | 846,5 ms | Debit +63 %, mediane -40 % |

### Partie C : Matrice des 8 pratiques de securite

| # | Pratique | Script d'attaque | Brouillon vulnerable (`:8001`) | Version securisee (`:8443` / `USER app`) |
| :-: | :--- | :--- | :--- | :--- |
| 1 | **HTTPS / TLS** | `espion.py` | Cle `X-API-Key: admin` et JSON (287 o) lus en clair | Octets TLS chiffres uniquement, HTTP 200 (0,8899) |
| 2 | **Cle d'API forte** | `deviner_cle.py` (14 cles) | Cle `admin` trouvee au 11e essai (HTTP 200) | 14/14 rejetes en **401** ; cle 43 car. + `compare_digest` |
| 3 | **Secrets hors code/image** | `docker history` / `printenv` | `ENV API_KEY=k3y-ex3mple-2026` visible dans l'image | `os.environ["API_KEY"]` via `--env-file .env`, 0 fuite |
| 4 | **Validation stricte** | `entrees_piegees.py` (6 cas) | 3 scores aberrants en 200 (`-5000`, `nuit=7`, `role`) + 3x 500 | **6/6 rejetes en 422** par Pydantic (`extra="forbid"`) |
| 5 | **Limite de debit** | `inonder.py` (100 POST) | 100/100 acceptes en HTTP 200 (3,2 s) | **60x HTTP 200** puis **40x HTTP 429** Too Many Requests |
| 6 | **Erreurs discretes** | `provoquer_erreur.py` | HTTP 500 (6 884 car. de traceback avec `debug=True`) | HTTP 422 JSON concis (151 car.) sans trace interne |
| 7 | **Conteneur non privilegie** | `docker exec` (`whoami`, `touch`) | `root` : creation de `models/modele_pirate.pkl` reussie | `USER app` : `touch` -> **Permission denied** |
| 8 | **Journalisation propre** | Lecture logs serveur | Divulgue `cle=admin` et toutes les donnees client | Trace `id_requete`, version, proba, duree + codes 401/422/429 |

---

## 4. Captures d'execution

Image reconstruite sans cache le 23/12/2026 (79 s) : 401 sans cle, 200 et 0,8899 avec la cle, utilisateur `app`, aucun `.env` ni cle dans l'image, 5 tests sur 5.

### Parties A et B : Flask vs FastAPI, Swagger 422, Pytest et performances

![Comparaison Flask vs FastAPI](captures/TP10_Etape02_Flask_vs_FastAPI.png)

![Swagger validation 422](captures/TP10_Etape04_Swagger_422.png)

![Routes API et 5 tests Pytest](captures/TP10_Etape04_05_API_et_Pytest.png)

![Benchmarks chargement unique et multi-workers](captures/TP10_Etape06_07_Performances.png)

### Partie C : Les huit attaques et protections

![Espion reseau HTTP vs HTTPS](captures/TP10_Etape09_Espion_HTTP_vs_HTTPS.png)

![Attaque par dictionnaire sur la cle d'API](captures/TP10_Etape10_Dictionnaire_Cle.png)

![Secrets, entrees piegees, inondation 429 et erreurs discretes](captures/TP10_Etape11_12_13_14_Attaques.png)

![Conteneur root vs USER app](captures/TP10_Etape15_Conteneurs_Privileges.png)

![Comparaison des journaux serveur](captures/TP10_Etape16_Journaux.png)

### Attaques relancees le 23/12/2026 (fenetres PowerShell completes)

Memes resultats que pendant le TP. Seule difference : la trace d'erreur du brouillon fait 5 252 caracteres au lieu de 6 884, car elle contient les chemins et les bibliotheques du poste.

![Etape 9 : espion en HTTP puis en HTTPS](captures/relance/09_espion.png)

![Etape 10 : cle trouvee au 11e essai, puis 14 refus](captures/relance/10_dictionnaire.png)

![Etape 11 : cle visible dans l'image du brouillon, absente de l'image securisee](captures/relance/11_secrets.png)

![Etape 12 : entrees piegees](captures/relance/12_entrees_piegees.png)

![Etape 13 : 100 acceptees, puis 60 acceptees et 40 refusees](captures/relance/13_inondation.png)

![Etape 14 : trace complete, puis erreur 422 courte](captures/relance/14_erreurs.png)

![Etape 15 : root contre app](captures/relance/15_privileges.png)

Journaux complets de cette relance : [brouillon](preuves/etape16_journal_brouillon_relance.txt) et [version securisee](preuves/etape16_journal_securisee_relance.txt).

---

## 5. Reponses aux neuf questions du compte rendu

1. **Flask (500) vs FastAPI (422) sur `montant=abc` : lequel aide le client ?**  
   FastAPI. Flask renvoie une page HTML 500 generique suggerant un crash serveur, alors que FastAPI valide le JSON via Pydantic avant le modele et retourne un code 422 structure precisant l'erreur (`float_parsing`) et le champ exact (`["body", "montant"]`).

2. **Difference entre les codes HTTP 404, 405 et 422 (Etape 4) :**  
   - **404 Not Found** (`POST /predict`) : la route n'existe pas (deplacee vers `/v1/predict`).  
   - **405 Method Not Allowed** (`GET /v1/predict`) : la route existe mais refuse la methode GET.  
   - **422 Unprocessable Entity** (`POST /v1/predict` avec `montant=-5` ou `pays=MA`) : route et methode valides, mais le JSON viole le schema Pydantic.

3. **Medianes de l'etape 6, passage des tests unitaires et test manquant :**  
   28,3 ms (chargement unique) vs 111,2 ms (rechargement), soit **3,93x plus lent**. Les 5 tests Pytest passent quand meme car ils ne testent que la justesse fonctionnelle sans budget de temps ; seul un test de charge / non-regression de latence (SLO sur mediane et p95) detecte ce defaut.

4. **Debits de l'etape 7 et effet de `--workers 2` sur la limite de 60 req/min :**  
   Le debit passe de 27 a 44 req/s (mediane de 729,5 a 439,4 ms). Avec `--workers 2`, le compteur `defaultdict(deque)` etant en memoire locale de chaque worker independant, un client peut atteindre ~120 req/min (60 par processus). En production, on partage le compteur dans **Redis** ou dans une passerelle API.

5. **Une cle aleatoire de 43 caracteres serait-elle protegee en HTTP ?**  
   Non : meme avec 256 bits d'entropie, elle circule en clair dans l'en-tete `X-API-Key` des la premiere requete et est interceptee par tout relais reseau (`espion.py`). Il faut toujours combiner **cle forte** (authentification) et **HTTPS/TLS** (chiffrement du transport).

6. **Etape 10 : pourquoi les 401 permettent le brute-force et quelle protection ajouter ?**  
   `verifier_cle` renvoie 401 avant que `limiter_debit` (indexe par cle valide) ne s'execute. Il faut ajouter une limite de debit par **adresse IP** en amont de l'authentification (middleware, Nginx `limit_req`, WAF ou blocage temporaire type `fail2ban`) et alerter sur les pics de 401.

7. **Pourquoi `.env` figure a la fois dans `.gitignore` et `.dockerignore`, et ou placer la cle en production ?**  
   `.gitignore` empeche la fuite dans l'historique Git ; `.dockerignore` empeche `COPY . .` d'embarquer `.env` dans une couche Docker lisible via `docker save`/`history`. En production, les secrets resident dans un coffre (HashiCorp Vault, Cloud Secrets Manager, Kubernetes Secrets) et sont injectes uniquement a l'execution.

8. **Pourquoi `nuit = 7` renvoyant HTTP 200 est plus dangereux qu'une erreur 500 ?**  
   Une erreur 500 est bruyante et stoppe le traitement. Un HTTP 200 sur `nuit = 7` est une **defaillance silencieuse** : le modele extrapole hors de son domaine `{0, 1}` et renvoie une probabilite plausible mais invalide qui sera consommee sans alerte en aval.

9. **Repartition des 8 pratiques entre code de l'API et deploiement :**  
   - **Code de l'API (5) :** cle d'API + `compare_digest`, validation Pydantic, limite de debit applicative, erreurs discretes (`debug=False`), journalisation sans secret ni donnees personnelles.  
   - **Deploiement (3) :** HTTPS/TLS (serveur/proxy), gestion des secrets hors code/image (`.gitignore`, `.dockerignore`, `--env-file`/coffre), conteneur sans privileges (`USER app`).
