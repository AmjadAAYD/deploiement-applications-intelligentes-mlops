# TP 11 - Bilan
Parcours mobile : React Native    Appareil : navigateur + emulateur Android (10.0.2.2)

## Contrat (etape 3)
| Champ envoye | Type  | Bornes          | | Champ renvoye  | Type  |
|--------------|-------|-----------------|---|----------------|-------|
| montant      | float | > 0, <= 1000000 | | fraude         | bool  |
| anciennete   | int   | 0 .. 600        | | probabilite    | float |
| freq_24h     | int   | 0 .. 500        | | version_modele | str   |
| nuit         | int   | 0 .. 1          | | id_requete     | str   |

Codes HTTP : 200 (OK), 401 (cle d'API absente ou invalide), 422 (donnees hors bornes ou invalides), 429 (trop de requetes par minute).

## Flask et Django (etapes 4 a 9)
| Test         | Flask v1                                 | Flask v2                     | Django                                                       |
|--------------|------------------------------------------|------------------------------|--------------------------------------------------------------|
| Mme Benali   | Fraude probable : probabilite 0.8899     | Fraude probable : 0.8899     | Fraude probable : probabilite 0,8899 - modele 1.0.0, ref ... |
| montant = -5 | Transaction normale : probabilite 0.0011 | Valeur hors bornes : montant | Refuse (>= 0.01), aucun appel API                            |
| API arretee  | (sans objet : modele local)              | (sans objet : modele local)  | Service de prediction indisponible, reessayez plus tard.     |

## Plan de tests (etape 17)
| # | Test               | Message attendu                         | Obtenu                                                 | Capture |
|---|--------------------|-----------------------------------------|--------------------------------------------------------|---------|
| 1 | Mme Benali         | verdict, 0.8899, version, reference     | Fraude probable, 0.8899, modele 1.0.0, ref. 1149346b   | ok      |
| 2 | montant = -5       | Donnees saisies invalides.              | Donnees saisies invalides.                             | ok      |
| 3 | mauvaise cle       | Application non autorisee.              | Application non autorisee.                             | ok      |
| 4 | conteneur arrete   | Pas de connexion / Service indisponible | Pas de connexion au service. / Service indisponible... | ok      |
| 5 | API muette         | Le service ne repond pas, reessayez.    | Le service ne repond pas, reessayez.                   | ok      |
| 6 | sans CORS (web)    | Pas de connexion au service.            | Pas de connexion au service. (CORS bloque en console)  | ok      |
| 7 | Django, montant -5 | refuse, aucune ligne dans le journal    | Refuse par le formulaire, 0 ligne dans docker logs     | ok      |
| 8 | mode avion (emul.) | Pas de connexion au service.            | Pas de connexion au service.                           | ok      |

## Trace (etape 16)
Reference application : da20807a    Reference Django : 9e17850b
Lignes du journal :
2026-12-03 16:43:42,431 INFO prediction id=da20807a version=1.0.0 proba=0.8899 duree_ms=55.2
2026-12-03 16:43:44,517 INFO prediction id=9e17850b version=1.0.0 proba=0.8899 duree_ms=21.8
