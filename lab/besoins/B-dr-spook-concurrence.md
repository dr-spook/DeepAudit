# DeepAudit doit repérer les problèmes de concurrence et d'intégrité

- **Proposé par** : dr-spook
- **Date** : 2026-12-07
- **Type** : besoin
- **Lien** : —

## Pourquoi

Ces bugs n'apparaissent qu'en production, quand deux actions arrivent en même temps, et ils sont presque impossibles à reproduire après coup.

## Exemple concret

Le bouton « Payer » n'est pas protégé : un double clic crée deux paiements. DeepAudit le signale et propose une clé d'idempotence ou une contrainte d'unicité.
