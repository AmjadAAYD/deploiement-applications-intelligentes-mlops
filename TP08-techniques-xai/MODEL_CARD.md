# Fiche modele - detection-fraude (foret du TP 3)

## Usage prevu
Signaler une transaction pour verification humaine. Le client recoit une raison et un contrefactuel.

## Usages exclus
Blocage definitif sans revue humaine (loi 09-08, art. 11). Octroi de credit.

## Donnees
transactions.csv, 5 000 lignes, 11,4 % de fraudes, version DVC du TP 4.

## Performances (test, 1 250 transactions)
F1 0.8636 - precision 0.8769 - rappel 0.8507.

## Explicabilite
SHAP (TreeExplainer) par decision ; graphiques globaux journalises dans MLflow.
Variables les plus influentes : montant, puis anciennete, nuit, freq_24h.

## Equite (groupe A/B fictif du TP)
Fausses alertes : A 1,08 % ; B 2,13 %. Variable proxy identifiee : anciennete.

## Alternatives interpretables mesurees
Logistique + log(montant) : F1 0.8593. EBM : F1 0.8538.

## Limites connues
- Donnees limitees : 5 000 transactions, 4 variables, ~570 fraudes ; aucune validation sur des donnees reelles ni apres derive.
- Le groupe A/B est fictif : l'ecart de fausses alertes (1,08 % contre 2,13 %) est une demonstration, pas un audit d'equite reel. Le modele ne voit pas le groupe, mais `anciennete` agit comme variable proxy.
- Les explications locales ne sont pas toutes stables : LIME change de signe pour anciennete et freq_24h selon la graine ; seules les contributions montant et nuit sont communicables au client.
- Un contrefactuel n'est pas toujours actionnable : on ne peut pas changer l'heure d'un paiement deja fait ni acquerir 92 mois d'anciennete.
- Le seuil du montant (~1 300 dans l'echelle de ce CSV) depend de l'echelle des donnees : le fichier de cette machine donne des montants 1,3 fois ceux du support (voir compte rendu).
- Ne detecte pas une fuite de donnees par lui-meme : le garde-fou Prefect (etape 14) controle les variables autorisees et la part de la variable en tete.
- Les explications sont journalisees pour la version actuelle du modele ; tout reentrainement impose de les regenerer.

## Revue
Auteurs : Amjad AAYD - revue prevue dans 6 mois.
