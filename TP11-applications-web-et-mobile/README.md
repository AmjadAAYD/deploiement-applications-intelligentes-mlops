# TP 11 : Applications web (Flask, Django) et mobile (React Native) pour le modele

**Module :** Deploiement d'applications intelligentes (MLOps)  
**Auteur :** Amjad AAYD (5IASD1, EMSI Rabat, travail individuel)  
**Compte rendu PDF :** [Compte_Rendu_TP11_Amjad_AAYD.pdf](./Compte_Rendu_TP11_Amjad_AAYD.pdf)  
**Bilan et reponses brutes :** [bilan-tp11.md](./bilan-tp11.md) | [reponses-tp11.md](./reponses-tp11.md)

---

## 1. Objectif et architecture globale

Ce TP connecte des interfaces utilisateur web et mobile reelles au modele de detection de fraude (fil rouge **Mme Benali** : `1 800 MAD`, `30 mois`, `4 operations/24 h`, `nuit=1` -> probabilite constante **0,8899**) :

- **Partie A (API preparee pour clients web/mobile) :** ajout du middleware CORS lu dans `ORIGINES_WEB` (`.env`), verification automatisee par `verifier_cors.py` (ports `8081` et `8082` autorises, `9999` refuse), contrat d'API formalise et ecoute reseau `--host 0.0.0.0`.
- **Partie B (Applications Web) :**
  - **Flask (`web_flask/`)** : charge `model.pkl` directement dans l'application ; demonstration de la faille v1 (`montant = -5` -> verdict absurde `0.0011`) puis correction v2 avec dictionnaire `BORNES`.
  - **Django (`web_django/`)** : delegue la prediction a l'API FastAPI (`timeout=5`, cle `X-API-Key` lue dans `.env`), valide le formulaire cote serveur (`TransactionForm`) et persiste chaque verification avec son `id_requete` dans SQLite, consultable dans l'interface `/admin/`.
- **Partie C (Application Mobile, parcours React Native / Expo) :** architecture en trois fichiers (`src/config.js`, `src/service.js`, `App.js`), tests sans ecran dans 5 situations (`node essai.mjs`), puis ecran a **quatre etats** (formulaire initial, chargement avec bouton desactive, resultat, erreur) sur navigateur web et emulateur Android (`10.0.2.2`).
- **Partie D (Integration Docker, trace de bout en bout et plan de tests) :** conteneurisation de l'API (`fraude-api:tp11`), correlation des `id_requete` entre client mobile, Django et `docker logs fraude-tp11`, et execution integrale des **8 scenarios du plan de tests** (y compris mode avion sur emulateur Android).

---

## 2. Contenu du dossier

```text
TP11-applications-web-et-mobile/
├── api/
│   ├── api/main.py                     # API FastAPI avec CORS lu dans .env et journal id_requete
│   ├── Dockerfile / .dockerignore / requirements.txt
│   ├── .env.example                    # Gabarit API_KEY + ORIGINES_WEB (.env exclu de Git)
│   ├── appel.py / verifier_cors.py
│   └── models/README.md
├── web_flask/
│   ├── app.py                          # Application Flask v2 (validation BORNES + modele local)
│   └── templates/verifier.html
├── web_django/
│   ├── manage.py
│   ├── banque/                         # settings.py, urls.py, wsgi.py, asgi.py
│   └── fraude/                         # models.py, forms.py, views.py, admin.py, tests.py, verifier.html
├── app_mobile/                         # Parcours React Native (Expo)
│   ├── App.js                          # Ecran mobile a 4 etats
│   ├── package-lock.json               # Versions npm exactes (npm ci)
│   ├── essai.mjs                       # Tests sans ecran de la couche service (5 cas)
│   ├── src/config.js                   # Adresse et cle lues dans app_mobile/.env
│   └── src/service.js                  # Appel fetch + AbortController (timeout) + messages d'erreur
├── muet.py                             # Serveur TCP muet (test du delai d'attente)
├── bilan-tp11.md / reponses-tp11.md
├── preuves/                            # Console des tests 4 et 6, journal du conteneur (23/12/2026)
├── captures/                           # 17 captures (Flask, Django, Admin, Mobile, Android)
│   └── relance/                        # Terminaux et Android repris le 23/12/2026
└── Compte_Rendu_TP11_Amjad_AAYD.pdf    # Compte rendu avec captures
```

Preparation (PowerShell, depuis ce dossier) : copier les trois gabarits, puis mettre la meme cle dans `api/.env` (`API_KEY`) et `app_mobile/.env` (`EXPO_PUBLIC_API_KEY`), et une cle generee dans `web_django/.env`.

```powershell
Copy-Item api/.env.example api/.env
Copy-Item web_django/.env.example web_django/.env
Copy-Item app_mobile/.env.example app_mobile/.env
python ../outils/generer_modele.py api
```

Tests Django (4 tests, API simulee) : `python manage.py test` dans `web_django/`.

Essai de la couche service sans ecran : `node --env-file=.env essai.mjs` dans `app_mobile/`.

---

## 3. Contrat d'API, matrice Flask/Django et plan de tests

### Contrat d'API (`POST /v1/predict`, en-tete `X-API-Key`)

| Champ envoye | Type | Bornes | Champ renvoye | Type |
| :--- | :--- | :--- | :--- | :--- |
| `montant` | `float` | `> 0` et `<= 1 000 000` | `fraude` | `bool` |
| `anciennete` | `int` | `0 .. 600` | `probabilite` | `float` |
| `freq_24h` | `int` | `0 .. 500` | `version_modele` | `str` |
| `nuit` | `int` | `0 .. 1` | `id_requete` | `str` |

Codes HTTP : `200` (OK), `401` (cle absente/invalide), `422` (donnees hors bornes), `429` (limite de debit).

### Comparaison Flask v1, Flask v2 et Django

| Scenario | Flask v1 (sans bornes) | Flask v2 (avec `BORNES`) | Django (appel API + SQLite) |
| :--- | :--- | :--- | :--- |
| Mme Benali | `Fraude probable : probabilite 0.8899` | `Fraude probable : probabilite 0.8899` | `Fraude probable : probabilite 0,8899 - modele 1.0.0, reference ...` |
| `montant = -5` | `Transaction normale : probabilite 0.0011` | `Valeur hors bornes : montant` | Refuse (`>= 0.01`), 0 appel API, 0 ligne log |
| API arretee | Sans objet (modele local) | Sans objet (modele local) | `Service de prediction indisponible, reessayez plus tard.` |

### Plan de tests complet (Etape 17)

| # | Scenario | Message attendu | Resultat observe | Capture |
| :-: | :--- | :--- | :--- | :--- |
| 1 | Mme Benali | Verdict, `0.8899`, version, reference | `Fraude probable`, `0.8899`, `modele 1.0.0`, ref. | [Mobile Web](captures/09_mobile_etat3_benali.png) / [Android](captures/15_emulator_android_benali.png) |
| 2 | `montant = -5` | `Donnees saisies invalides.` | `Donnees saisies invalides.` | [Capture](captures/10_mobile_etat4_montant_negatif.png) |
| 3 | Mauvaise cle (`cle-perdue`) | `Application non autorisee.` | `Application non autorisee.` | [Capture](captures/11_mobile_test3_mauvaise_cle.png) |
| 4 | API / conteneur arrete | `Pas de connexion` / `Service indisponible` | Mobile + Django conformes | [Mobile](captures/13_mobile_test4_api_arretee.png) / [Android](captures/relance/android_test4_api_arretee.png) / [Django](captures/07_django_api_arretee.png) |
| 5 | API muette (`muet.py`) | `Le service ne repond pas, reessayez.` | Spinner actif puis timeout exact | [Chargement](captures/12a_mobile_etat2_chargement.png) / [Timeout](captures/12b_mobile_test5_api_muette.png) / [Android](captures/relance/android_test5_api_muette.png) |
| 6 | Sans CORS (web 8081) | `Pas de connexion au service.` | CORS bloque en console + message propre | [Capture](captures/14_mobile_test6_sans_cors.png) |
| 7 | Django `montant = -5` | Refuse, 0 ligne dans les logs API | Formulaire bloque (`>= 0.01`), 0 appel | [Capture](captures/05_django_montant_negatif.png) |
| 8 | Mode avion (Android) | `Pas de connexion au service.` | `Pas de connexion au service.` | [Capture](captures/16_emulator_android_mode_avion.png) |

Test 5 sur Android : la relance du 23/12/2026 affichait d'abord `Pas de connexion au service.`, car l'erreur d'annulation n'y porte pas le nom `AbortError`. `service.js` teste maintenant `controle.signal.aborted`, et le bon message s'affiche aussi sur Android.

Les captures des tests 4 et 6 dans le navigateur sont identiques : l'application affiche le meme message dans les deux cas. La difference se lit dans la console du navigateur (`ERR_CONNECTION_REFUSED` contre `blocked by CORS policy`) et dans le journal de l'API : voir [tests_4_et_6_relance.txt](preuves/tests_4_et_6_relance.txt).

La reference `id_requete` est generee a chaque appel : elle differe donc d'une execution a l'autre entre le bilan et les captures.

### Trace de bout en bout (Etape 16, image reconstruite le 23/12/2026)

```text
2026-12-23 08:25:11,465 INFO origines web autorisees (CORS) : ['http://localhost:8081', 'http://localhost:8082']
2026-12-23 08:26:00,485 INFO prediction id=5a5ebcad version=1.0.0 proba=0.8899 duree_ms=57.8  # essai.mjs
2026-12-23 08:35:28,952 INFO prediction id=cdce95f8 version=1.0.0 proba=0.8899 duree_ms=28.3  # application Android
2026-12-23 08:36:40,403 INFO prediction id=b264c9d0 version=1.0.0 proba=0.8899 duree_ms=23.4  # Django
```

Journal complet : [docker_logs_relance.txt](preuves/docker_logs_relance.txt). Le meme `id_requete` apparait sur l'ecran Android.

---

## 4. Captures d'execution

### Partie B : Applications Web Flask (v1/v2) et Django (formulaire, validation, panne API, Admin)

![Flask v2 Mme Benali](captures/01_flask_v2_benali.png)

![Flask v1 montant -5 absurde](captures/03_flask_v1_montant_negatif.png)

![Flask v2 montant -5 refuse](captures/02_flask_v2_montant_negatif.png)

![Django Mme Benali](captures/04_django_benali.png)

![Django montant -5 refuse cote serveur](captures/05_django_montant_negatif.png)

![Django API arretee](captures/07_django_api_arretee.png)

![Administration Django historique des verifications](captures/06_django_admin_historique.png)

### Parties C et D : Application mobile React Native (4 etats, plan de tests et emulateur Android)

![Mobile Etat 1 formulaire initial](captures/08_mobile_etat1_formulaire.png)

![Mobile Etat 2 chargement spinner](captures/12a_mobile_etat2_chargement.png)

![Mobile Etat 3 resultat Mme Benali](captures/09_mobile_etat3_benali.png)

![Mobile Etat 4 montant -5](captures/10_mobile_etat4_montant_negatif.png)

![Test 3 mauvaise cle 401](captures/11_mobile_test3_mauvaise_cle.png)

![Test 4 API arretee](captures/13_mobile_test4_api_arretee.png)

![Test 5 API muette timeout](captures/12b_mobile_test5_api_muette.png)

![Test 6 sans CORS](captures/14_mobile_test6_sans_cors.png)

![Emulateur Android Mme Benali via 10.0.2.2](captures/15_emulator_android_benali.png)

![Emulateur Android mode avion](captures/16_emulator_android_mode_avion.png)

### Verification CORS, tests sans ecran (`essai.mjs`) et trace API

![Origines CORS autorisees et refusee](captures/relance/cors_verifier.png)

![Cinq situations sans ecran](captures/relance/essai_service.png)

![Journal du conteneur](captures/relance/docker_logs.png)

### Android, relance du 23/12/2026 (React Native 0.88.2, Expo Go)

![Mme Benali](captures/relance/android_benali.png)

![Montant -5](captures/relance/android_montant_negatif.png)

![Mode avion](captures/relance/android_mode_avion.png)

![Test 4, API arretee](captures/relance/android_test4_api_arretee.png)

![Test 5, attente](captures/relance/android_test5_chargement.png)

![Test 5, API muette](captures/relance/android_test5_api_muette.png)

---

## 5. Reponses aux dix questions du compte rendu

1. **Pourquoi Flask v1 renvoie un verdict pour `montant = -5`, et ou verifie-t-on les donnees ?**  
   Un modele scikit-learn recoit des flottants et evalue ses arbres sans connaitre le sens metier d'un montant en MAD. Dans le projet final, les bornes sont verifiees dans l'API FastAPI (Pydantic `Transaction`), dans Flask v2 (dictionnaire `BORNES`) et dans Django (`TransactionForm` + validation HTML5).

2. **Flask (`model.pkl` local) vs Django (appel API) lors d'une nouvelle version du modele :**  
   Avec Flask, chaque nouvelle version impose de copier `model.pkl`, synchroniser les regles de validation et redeployer chaque client. Avec Django + API, on met a jour uniquement le conteneur de l'API : tous les clients web et mobile beneficient immediatement du nouveau modele tant que le contrat reste stable.

3. **Roles des fichiers Django et difference entre base du site et journal API :**  
   `models.py` definit la table SQLite `Verification`, `forms.py` valide les champs et bornes, `views.py` appelle l'API (`timeout=5`) et enregistre le resultat, `urls.py` mappe les routes, `admin.py` expose l'historique. La base Django garde les donnees metier saisies pour l'audit interne, tandis que le journal technique de l'API exclut les donnees personnelles (minimisation / RGPD) et conserve `id_requete`, version, probabilite et duree ; `id_requete` assure la correlation.

4. **Pourquoi CORS est necessaire pour le navigateur (8081/8082) mais pas pour Django ni sur telephone ?**  
   CORS est applique uniquement par les navigateurs web (politique Same-Origin entre `localhost:8081` et `localhost:8000`). Django effectue un appel serveur-a-serveur en Python et une application mobile native n'est pas soumise a CORS. Pour autoriser une page sur le port `8090`, on ajoute `http://localhost:8090` a `ORIGINES_WEB` dans `api/.env` et on redemarre l'API.

5. **`localhost` vs `10.0.2.2` dans l'emulateur Android, `kIsWeb` et telephone reel :**  
   Dans l'emulateur Android, `localhost` designe l'emulateur lui-meme ; `10.0.2.2` est l'adresse routeur virtuelle redirigeant vers la boucle locale du PC hote (inexistante dans Chrome sur le PC, d'ou un timeout). `kIsWeb` (Flutter) ou la detection de `document` (JS) choisit automatiquement `localhost` sur le poste et `10.0.2.2` / IP LAN sur mobile. Pour un vrai telephone sur le meme Wi-Fi, on utilise l'IP locale du PC (ex. `http://172.31.163.66:8000`).

6. **Pourquoi tester la couche service sans ecran (Etape 12), et effet sans delai d'attente au cas 5 ?**  
   Isoler `service.js` permet de valider rapidement et de facon reproductible les 5 scenarios reseau (200, 422, 401, connexion refusee, serveur muet) avant l'UI. Sans `AbortController` / `timeout`, le serveur muet (qui accepte la connexion TCP sans jamais repondre) bloquerait indefiniment le spinner.

7. **Les quatre etats de l'ecran et desactivation du bouton pendant l'appel :**  
   (1) Formulaire initial, (2) Chargement (`enCours = true`), (3) Resultat affiche, (4) Erreur affichee. Desactiver le bouton pendant l'appel evite les doubles clics, les requetes concurrentes et la consommation inutile du quota API.

8. **Passage d'`uvicorn` a Docker sans modifier les applications (Etape 15) :**  
   Possible grace au respect strict du **contrat d'API** : meme port (`8000`), meme route (`POST /v1/predict`), meme en-tete (`X-API-Key`), meme schema JSON et memes origines CORS configurees via `.env`.

9. **Secret de `cle-app-mobile-tp11` (Django vs mobile) et architecture grand public :**  
   La cle reste secrete dans Django car elle vit cote serveur dans `.env`. Dans une application mobile ou SPA front-end, elle est embarquee dans le binaire/bundle JS et peut etre extraite (elle identifie l'application mais n'est pas un secret). Pour le grand public, il faut authentifier chaque utilisateur (OAuth2/OIDC + jetons JWT a courte duree) derriere un backend / passerelle API gerant les quotas par utilisateur.

10. **Refus du HTTP en clair sur Android en production :**  
    Cote API : deployer derriere un certificat TLS valide en **HTTPS** (`https://...`) via reverse proxy ou hebergeur cloud. Cote mobile : pointer la configuration vers l'URL `https://...` et supprimer `android:usesCleartextTraffic="true"` du `AndroidManifest.xml`.
