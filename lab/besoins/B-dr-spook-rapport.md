# DeepAudit doit rendre un rapport qui explique chaque anomalie, avec sa gravité et sa preuve

- **Proposé par** : dr-spook
- **Date** : 2026-12-07
- **Type** : besoin
- **Lien** : —

## Pourquoi

Une liste brute ne sert à rien : il faut savoir quoi corriger d'abord et pouvoir vérifier chaque point soi-même.

## Exemple concret

« CRITIQUE · Le total TTC ignore la remise modifiée · `cart.js:88` lit `remiseInitiale` · Correctif proposé : lire `panier.remise` (1 ligne) ».
