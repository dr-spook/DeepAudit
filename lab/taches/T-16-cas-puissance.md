# T-16 · Cas de test : le bug de la puissance souscrite

- **Statut** : fait
- **Preneur** : Adama_traore
- **Priorité** : haute
- **Besoins liés** : B-dr-spook-logique-metier
- **Profil** : le porteur décrit le bug, n'importe qui peut le coder

## La question

Reproduire en petit le bug réel du porteur, pour vérifier que DeepAudit le trouve.

## À livrer

Un dossier `cas/<pseudo>-puissance-souscrite/` (voir `cas/README.md`) : le mini-projet, au moins 2 anomalies de logique métier, 1 piège à faux positif et `attendus.md`.

## Pistes

- une petite app avec un modèle contrat, une modification de puissance et un calcul de facture ;
- le calcul lit une copie de la puissance faite à la création du contrat.

## Fini quand

- le cas se lit ou tourne sans dépendance exotique ;
- `attendus.md` est rempli.
