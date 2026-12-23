# TP7 - Automatiser les workflows MLOps

## Comparaison des outils

| Outil | Declenchement | Qui peut modifier le workflow ? | Gestion des echecs | Versionnement | Usage adapte |
|---|---|---|---|---|---|
| Prefect | Planification, interface web ou API | Personne maitrisant Python et ayant acces au projet | Etats Failed, journaux par tache et reessais configures | Code Python et configuration dans Git | Orchestration de traitements Python recurrents, notamment les pipelines ML |
| Node-RED | Bouton, minuterie, message ou evenement | Personne ayant acces a l'editeur et comprenant les noeuds | Noeud catch, branche de traitement d'erreur, debug et journal sur disque | Export des flux en JSON dans Git | Connexion de services et automatisation evenementielle low-code |
| Integration continue : GitHub Actions / GitLab CI | Push, pull request ou autres evenements configures | Personne ayant acces aux fichiers de configuration du depot | Echec du job, journaux et notifications selon configuration | Configuration YAML dans Git | Validation du code, tests, construction et deploiement |

Prefect orchestre les traitements Python. Node-RED les connecte a des
evenements et surveille des services. La CI valide le code lors des
modifications. Ces outils sont complementaires.

## Resultats observes

- Workflow Prefect compose de quatre taches :
  rejouer_pipeline, lire_metriques, valider et notifier.
- Modele de reference : n_estimators=300, max_depth=12.
- Execution de reference : F1=0.8636, seuil=0.82, etat Completed.
- Test avec max_depth=2 : F1=0.2013, rejet par valider, etat Failed.
- Restauration de max_depth=12 : F1=0.8636, etat Completed.
- Deploiement hebdomadaire : lundi a 06:00, fuseau Africa/Casablanca.
- Execution manuelle du deploiement par le worker : Completed.
- Declenchement depuis Node-RED : execution independent-mink, Completed.
- Surveillance du modele : prediction 1 pour la transaction de 8500 MAD.
- Apres arret du service : alertes ECONNREFUSED sur 127.0.0.1:8101,
  horodatees et ajoutees a reports/alertes.log toutes les 10 secondes.
- Les deux flux Node-RED et le workflow Python ont ete commites :
  8dc03eb.

## Limites de verification

- La planification est configuree ; une execution automatique un lundi
  a 06:00 n'a pas ete observee.
- Retour a la normale observe apres la panne : les predictions de fraude reprennent toutes les 10 secondes et les nouvelles alertes de panne cessent.
- La tache notifier produit un message de journal ; elle n'envoie pas
  de courriel ni de notification externe.
- L'erreur du scheduler a ete corrigee en remplacant SQLAlchemy 2.1.6
  par 2.0.49. Apres redemarrage, Prefect a cree automatiquement le run
  little-kagu pour le lundi 2 novembre 2026 a 06:00. Le worker est Ready.
  L'execution future de ce run n'a pas encore ete observee.

## Reponses aux questions

### 1. Difference entre orchestrateur, low-code et integration continue

Prefect gere l'ordre, l'execution et l'observabilite des taches Python.
Node-RED relie des evenements et des services avec des noeuds visuels.
Une chaine CI verifie le code et construit les livrables lors des
modifications. Leurs roles se completent.

### 2. Comment apprendre un echec le lundi a 06:00 ?

Dans notre implementation, l'echec est visible dans Prefect avec son
etat, son horodatage et ses journaux. Aucune alerte externe n'est
configuree. La tache notifier n'est pas executee si valider echoue.

Pour avertir automatiquement l'equipe, il faudrait une automatisation
sur l'etat Failed ou une surveillance via Node-RED, reliee a un canal
de notification. L'equipe doit retrouver le nom du run, la tache
fautive, l'erreur, les metriques et les parametres utilises.

### 3. Pourquoi deux reessais sur le pipeline et aucun sur la validation ?

Une erreur de pipeline peut etre temporaire : fichier momentanement
indisponible ou probleme d'acces. Deux reessais peuvent la resoudre.

Une F1 inferieure au seuil est un resultat de qualite. Refaire la meme
validation sur les memes metriques ne change pas ce resultat.
Il faut corriger le modele ou examiner les donnees.

### 4. Risques du bouton de reentrainement et protections

Des clics repetes peuvent saturer la machine, multiplier les runs
et provoquer des acces concurrents aux memes fichiers du pipeline.

Les protections possibles comprennent l'authentification, les droits
d'acces, une limite de concurrence, une limitation de frequence,
la journalisation des demandes et une confirmation si necessaire.
L'acces a l'editeur Node-RED et aux API doit etre controle.

### 5. Incident de la regle otherwise

Lors d'une panne, la reponse peut contenir une erreur au lieu d'une
prediction. Une branche otherwise peut alors afficher une transaction
normale alors qu'aucune prediction valide n'existe.

On utilise deux conditions explicites, prediction == 1 et prediction
== 0. Les erreurs sont traitees separement. Une absence de resultat
valide ne doit pas etre assimilee a un fonctionnement normal.

### 6. Avantages et risques d'une interface graphique

L'interface facilite la construction, la lecture et l'experimentation
des flux. Elle permet de connecter rapidement plusieurs services.

Les risques comprennent les modifications non exportees, les erreurs
de connexion, les configurations locales et des differences JSON
difficiles a relire.

L'export JSON permet le versionnement mais ne capture pas a lui seul
toutes les dependances, les secrets, l'environnement et les services
externes. Il ne remplace ni les tests ni la revue des modifications.

### 7. Autre evenement declencheur du reentrainement

L'arrivee d'un nouveau lot de transactions peut declencher le workflow.
On peut la detecter par surveillance d'un dossier, message de file
d'attente ou webhook, puis appeler l'API du deploiement Prefect.

Avant le declenchement, il faut verifier le schema, la completude du
lot et son identifiant pour eviter les doublons.


