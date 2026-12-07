# DeepAudit doit signaler les problèmes de performance qui casseront à l'échelle

- **Proposé par** : dr-spook
- **Date** : 2026-12-07
- **Type** : besoin
- **Lien** : —

## Pourquoi

Un projet rapide avec 10 lignes de test peut devenir inutilisable avec 10 000 clients.

## Exemple concret

La liste des clients lance une requête par client pour afficher son dernier contrat : 1 001 requêtes pour 1 000 clients.
