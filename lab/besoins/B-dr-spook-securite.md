# DeepAudit doit faire un contrôle de sécurité sérieux

- **Proposé par** : dr-spook
- **Date** : 2026-12-07
- **Type** : besoin
- **Lien** : —

## Pourquoi

Livrer un projet avec un secret commité ou une route sans contrôle d'accès, c'est livrer une fuite de données.

## Exemple concret

La route `/factures/<id>` ne vérifie pas que la facture appartient à l'utilisateur connecté : n'importe qui lit les factures des autres en changeant le numéro.
