# DeepAudit doit trouver les données mises à jour mais ignorées par les calculs

- **Proposé par** : dr-spook
- **Date** : 2026-12-07
- **Type** : besoin
- **Lien** : —

## Pourquoi

C'est le bug le plus grave et le plus invisible : l'écran et la base montrent la bonne valeur, mais les montants sont faux. Aucun linter ne le voit.

## Exemple concret

La puissance souscrite d'un client passe de 6 à 9 kVA. La base et l'historique sont à jour, mais la facture se calcule toujours sur 6 kVA, parce que le calcul lit une copie faite à la création du contrat. DeepAudit doit dire : « le calcul de facture lit `contrat.puissance_initiale` (fichier:ligne) alors que la modification écrit `abonnement.puissance` (fichier:ligne) ».
