# TP 09 : Conteneuriser un modele avec Docker et le deployer sur Kubernetes

**Module :** Deploiement d'applications intelligentes (MLOps)  
**Auteur :** Amjad AAYD (5IASD1, EMSI Rabat, travail individuel)  
**Compte rendu PDF :** [Compte_Rendu_TP09_Amjad_AAYD.pdf](./Compte_Rendu_TP09_Amjad_AAYD.pdf)

---

## 1. Objectif et architecture

Ce TP met en pratique la conteneurisation et l'orchestration de l'API FastAPI de detection de fraude :

- **Partie A (Docker) :** organisation du service `fraude-api`, ecriture de l'API (`/health`, `/predict`) avec validation Pydantic, figement des dependances (`scikit-learn==1.9.1`), redaction du `Dockerfile` optimise et du `.dockerignore`, mesure de l'impact du cache des couches, transport de l'image sans registre (`docker save` / `docker load`).
- **Partie B (Kubernetes via `kind`) :** deploiement sur un cluster local (`Deployment` + `Service`, `readinessProbe`, `preStop`), verification du score identique (`0,8899` pour Mme Benali), repartition de charge sur 2 puis 4 pods, auto-reparation apres suppression d'un pod, mise a jour progressive vers `v2.0` sans erreur, deploiement volontaire d'une `v2.1` en panne (`CrashLoopBackOff`) puis `kubectl rollout undo` sans aucune interruption client.

---

## 2. Contenu du dossier

```text
TP09-docker-et-kubernetes/
├── fraude-api/
│   ├── Dockerfile                      # Image Python 3.12 optimisee pour le cache
│   ├── .dockerignore
│   ├── requirements.txt                # Versions figees (scikit-learn==1.9.1)
│   ├── api/
│   │   ├── main.py                     # Service FastAPI (/health, /predict)
│   │   └── client.py                   # Client de test continu dans le cluster
│   ├── k8s/
│   │   ├── deployment.yaml             # Deployment + readinessProbe + preStop
│   │   └── service.yaml                # Service ClusterIP selector app: fraude-api
│   └── models/README.md                # Instruction de placement de model.pkl
├── preuves/                            # Journaux bruts (etapes 9, 10, 15, 16, 18, 19)
├── captures/                           # 5 captures (Docker 200/422, K8s 200, Pods avant/apres)
└── Compte_Rendu_TP09_Amjad_AAYD.pdf    # Compte rendu avec captures
```

---

## 3. Resultats mesures

### Partie A : Docker, cache et portabilite

| Controle | Resultat mesure |
| :--- | :--- |
| Image et base | `fraude-api:1.0` (`python:3.12-slim`, `scikit-learn==1.9.1`) |
| Requete Mme Benali (Docker) | HTTP 200, `fraude=true`, `probabilite=0,8899` |
| Requete sans `nuit` (Docker) | HTTP 422 (`Field required`) |
| Memoire conteneur (`docker stats`) | 148,4 Mio |
| Rebuild apres modif de `api/main.py` | **1,71 s** (Dockerfile optimise) vs **226,29 s** (`Dockerfile.mauvais`, x132) |
| Transport `docker save` / `load` | Archive 504 405 504 octets, meme ID d'image avant et apres chargement |
| Reconstruction sans cache (23/12/2026) | 77 s, 488 Mo ; `/predict` : 200 et 0,8899 pour Mme Benali, 422 si un champ manque |

### Partie B : Kubernetes (`kind`), scalabilite, mise a jour et retour arriere

| Experience Kubernetes | Resultat mesure |
| :--- | :--- |
| Appel via `port-forward` (Etape 14) | HTTP 200, `probabilite=0,8899`, hote `fraude-api-7c4cc77476-bmpmn` |
| Repartition initiale (Etape 15) | 114 reponses, **0 erreur**, 2 pods repondants |
| Montee en charge a 4 replicas (Etape 16) | 68 reponses, **0 erreur**, 4 pods repondants |
| Auto-reparation (Etape 17) | Suppression de `...9bxpd` -> remplace automatiquement par `...7s5j8` (4/4 Running) |
| Mise a jour `v1.0 -> v2.0` (Etape 18) | 448 reponses (`v1.0: 236`, `v2.0: 212`), **0 erreur** |
| Panne `v2.1` + `rollout undo` (Etape 19) | Pod `v2.1` en `CrashLoopBackOff` (`FileNotFoundError`), `v2.0` maintient 566 reponses, **0 erreur** |

### Tableau Avantage / Mesure obtenue (Question 8)

| Avantage | Mesure observee |
| :--- | :--- |
| **Coherence** | Probabilite strictement identique (`0,8899`) en local, dans Docker et dans Kubernetes |
| **Portabilite** | Meme identifiant d'image apres export `docker save` (504 Mo) et import `docker load` |
| **Evolutivite et resilience** | Passage de 2 a 4 pods, auto-reparation d'un pod detruit et 0 erreur pendant rollout et rollback |

---

## 4. Captures d'execution

### Predictions Docker (HTTP 200 et validation HTTP 422)

![Reponse Docker HTTP 200 Mme Benali 0.8899](captures/TP09_Docker_200.png)

![Validation Docker HTTP 422 champ nuit manquant](captures/TP09_Docker_422.png)

### Prediction Kubernetes et auto-reparation des pods (Etapes 14 et 17)

Les deux captures de pods viennent de l'etape 17 rejouee le 23/12/2026 sur le meme cluster : `...wzfbm` est supprime, `...jskww` le remplace, 4/4 Running. Les noms different donc du tableau, qui garde les mesures du TP.

![Reponse Kubernetes HTTP 200 avec nom du pod](captures/TP09_Kubernetes_200.png)

![kubectl get pods avant suppression](captures/TP09_Pods_Before.png)

![kubectl get pods apres auto-reparation](captures/TP09_Pods_After.png)

---

## 5. Reponses aux huit questions du compte rendu

1. **Difference entre image et conteneur ; que faire apres une modification de `api/main.py` ?**  
   L'image est un modele en lecture seule regroupant code, modele et dependances ; le conteneur est une instance en execution creee a partir de cette image. Apres modification de `api/main.py`, il faut reconstruire l'image (`docker build`) puis recreeer le conteneur (`docker rm -f` puis `docker run`).

2. **Pourquoi `requirements.txt` utilise-t-il `==` ? Risque avec `scikit-learn` sans version :**  
   L'operateur `==` garantit une construction deterministe et identique partout. Le fichier `model.pkl` ayant ete serialise avec `scikit-learn 1.9.1`, installer une autre version expose a une erreur de deserialisation ou a des predictions silencieusement alterees.

3. **Durees de reconstruction de l'etape 9 et role des couches/cache :**  
   La reconstruction a pris **1,71 s** avec le `Dockerfile` optimise contre **226,29 s** avec `Dockerfile.mauvais`. Copier `requirements.txt` et lancer `pip install` avant `COPY . .` permet a Docker de reutiliser la couche des dependances en cache lorsque seul le code change ; l'ordre inverse invalide le cache et reinstalle tous les paquets.

4. **Difference entre `RUN` et `CMD`, pourquoi `--host 0.0.0.0`, et role de `EXPOSE 8000` :**  
   `RUN` s'execute au moment du `docker build` (construction de couche) ; `CMD` definit la commande lancee au demarrage du conteneur. `--host 0.0.0.0` permet a Uvicorn d'ecouter sur l'interface reseau du conteneur (et non seulement sur `127.0.0.1` interne). `EXPOSE 8000` est purement documentaire : c'est `-p 8000:8000` qui publie effectivement le port vers l'hote.

5. **Role du `Deployment`, du `Service` et du label `app: fraude-api` ; effet d'un selector `app: fraude` :**  
   Le `Deployment` maintient le nombre de replicas et orchestre les mises a jour ; le `Service` expose une adresse reseau stable repartissant le trafic vers les pods selectionnes par `app: fraude-api`. Si le `selector` indiquait `app: fraude`, aucun pod ne correspondrait et le Service ne routerait aucune requete.

6. **Pourquoi les pods passent par `0/1` avant `1/1`, et effet sans `readinessProbe` lors de la `v2.1` :**  
   Le conteneur demarre avant que FastAPI n'ait charge `model.pkl` ; il passe a `1/1` des que `readinessProbe` sur `/health` reussit. Sans cette sonde, Kubernetes aurait envoye du trafic vers le pod `v2.1` en `CrashLoopBackOff`, provoquant des erreurs client pendant le deploiement.

7. **Nombre d'erreurs pendant la mise a jour `v2.0` et role du hook `preStop` :**  
   Le client a enregistre **0 erreur sur 448 requetes** (`v1.0: 236`, `v2.0: 212`). Le hook `preStop` (`sleep 5`) laisse le temps au controleur reseau Kubernetes de retirer le pod du Service et aux requetes en cours de se terminer avant l'arret du processus.

8. **Tableau Avantage / Mesure :** voir section 3 ci-dessus (coherence `0,8899` partout, portabilite meme ID apres `save`/`load`, evolutivite 2 -> 4 pods et auto-reparation sans erreur).
