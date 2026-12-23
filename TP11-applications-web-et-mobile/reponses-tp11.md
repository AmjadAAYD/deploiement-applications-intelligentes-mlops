# TP 11 - Reponses aux questions du compte rendu

1. **Flask v1 avec montant = -5 :**
   Un modele de machine learning (scikit-learn) ne connait que des nombres flottants et applique une formule mathematique sans connaitre le sens metier d'un montant en MAD. Dans le projet final, les donnees sont verifiees dans :
   - l'API FastAPI via les bornes Pydantic (`Transaction`),
   - Flask v2 via le dictionnaire `BORNES`,
   - Django via le formulaire `TransactionForm` (et les attributs HTML5 du navigateur).

2. **Flask (charge `model.pkl`) vs Django (appelle l'API) :**
   Si une nouvelle version du modele est livree, l'approche Flask oblige a copier le nouveau `model.pkl`, synchroniser les regles de validation et redeployer chaque application cliente. Avec l'approche Django + API, on met a jour uniquement le conteneur de l'API : toutes les applications clientes beneficient immediatement du nouveau modele sans modification tant que le contrat reste stable.

3. **Roles des fichiers Django et difference base / journal API :**
   - `models.py` : definit la table `Verification` dans SQLite.
   - `forms.py` : definit et valide les champs saisis et leurs bornes.
   - `views.py` : recoit la requete HTTP, valide le formulaire, appelle l'API avec `timeout=5` et enregistre le resultat en base.
   - `urls.py` : associe les routes (`""` et `"admin/"`) aux vues.
   - `admin.py` : expose l'historique des verifications dans l'interface d'administration.
   La base du site conserve les donnees metier saisies (`montant`, `anciennete`, `freq_24h`, `nuit`) pour l'historique metier et l'audit interne, tandis que le journal technique de l'API ne conserve aucune donnee personnelle (seulement `id_requete`, version, probabilite et duree) par confidentialite (RGPD / minimisation). Le champ `id_requete` permet de relier les deux si necessaire.

4. **Pourquoi CORS dans le navigateur (8081/8082) mais pas pour Django ni sur telephone ?**
   CORS est une politique de securite appliquee uniquement par les navigateurs web lorsqu'une page (`localhost:8081` ou `8082`) appelle une autre origine (`localhost:8000`). Django effectue l'appel de serveur Python a serveur Python, et une application mobile native (Expo Go / APK / emulateur) n'est pas soumise a la politique Same-Origin d'un navigateur. Si une nouvelle page web tourne sur le port `8090`, il faut ajouter `http://localhost:8090` a `ORIGINES_WEB` dans `api/.env` puis redemarrer l'API.

5. **`localhost` et `10.0.2.2` dans l'emulateur Android, `kIsWeb`, et telephone reel :**
   - Dans l'emulateur Android, `localhost` (`127.0.0.1`) designe le telephone virtuel lui-meme (sa propre interface loopback), pas le PC hote.
   - `10.0.2.2` est une adresse routeur virtuelle propre au reseau interne de l'emulateur Android qui redirige vers l'interface loopback du PC hote ; dans Chrome sur le PC, `10.0.2.2` n'existe pas et finit en delai depasse (timeout).
   - `kIsWeb` (en Flutter) ou la detection de `document` (en JS) choisit automatiquement `http://localhost:8000` dans un navigateur et `http://10.0.2.2:8000` sur l'emulateur.
   - Pour un vrai telephone sur le meme Wi-Fi, on met l'adresse IP locale du poste sur le reseau Wi-Fi (ex. `http://192.168.x.x:8000`).

6. **Pourquoi tester la couche service sans ecran (etape 12) et role du delai d'attente au cas 5 ?**
   Tester sans ecran isole la logique reseau et la traduction des erreurs (200, 422, 401, connexion refusee, serveur muet) rapidement et de maniere reproductible avant d'ecrire l'interface graphique. Sans delai d'attente (`timeout` / `AbortController`), au cas 5 (serveur muet qui accepte la connexion TCP sans jamais repondre), l'appel attendrait indefiniment et figerait le bouton de chargement.

7. **Les quatre etats de l'ecran et desactivation du bouton :**
   Les quatre etats sont : (1) formulaire initial, (2) chargement (`enCours = true`), (3) resultat affiche (`resultat != null`), (4) erreur affichee (`erreur != null`). Desactiver le bouton pendant l'appel empeche les doubles clics (envois multiples inutiles, facturation/debit API consomme et reponses concurrentes).

8. **Passage d'`uvicorn` a Docker sans modifier les applications (etape 15) :**
   Cela est possible grace au respect du **contrat d'API** : meme port (`8000`), meme route (`POST /v1/predict`), meme en-tete (`X-API-Key`), meme format JSON d'entree/sortie et memes origines CORS passees via `.env`. L'implementation et le mode d'execution serveur sont decouples des clients.

9. **Secret de `cle-app-mobile-tp11` (Django vs mobile) et application grand public :**
   Dans Django, la cle reste secrete car elle est lue dans `.env` cote serveur et jamais envoyee au navigateur. Dans une application mobile ou web front-end, la cle est embarquee dans le binaire ou le bundle JS : tout utilisateur peut l'extraire (elle identifie l'application mais n'est pas un secret). Pour une application grand public, il faut authentifier chaque utilisateur individuellement (ex. OAuth2 / OpenID Connect avec jetons JWT a duree limitee emis apres connexion) et passer par un backend / passerelle API qui applique des quotas par utilisateur.

10. **Refus du HTTP en clair sur Android en production :**
    - Cote API : deployer l'API derriere un certificat TLS valide en **HTTPS** (`https://...`) via un reverse proxy ou un service cloud, sans exposer de HTTP non chiffre.
    - Cote application : remplacer l'URL de configuration par l'adresse `https://...` de production et retirer `android:usesCleartextTraffic="true"` du `AndroidManifest.xml` afin de conserver le blocage par defaut du trafic en clair.
