# DeepAudit doit évaluer la qualité réelle des tests

- **Proposé par** : dr-spook
- **Date** : 2026-12-07
- **Type** : besoin
- **Lien** : —

## Pourquoi

Des tests qui passent toujours donnent une fausse confiance pire que l'absence de tests.

## Exemple concret

Un test du calcul de facture vérifie seulement que la fonction renvoie « quelque chose » : DeepAudit le signale comme test sans assertion utile.
