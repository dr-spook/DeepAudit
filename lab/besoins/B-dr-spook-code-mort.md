# DeepAudit doit repérer le code mort et superflu

- **Proposé par** : dr-spook
- **Date** : 2026-12-07
- **Type** : besoin
- **Lien** : —

## Pourquoi

Routes, fonctions et imports inutiles alourdissent le projet, cachent les vrais chemins et trompent ceux qui reprennent le code.

## Exemple concret

Une route `/api/export-v1` est déclarée, mais aucune page, aucun appel et aucun test ne l'utilise. DeepAudit la liste comme « probablement morte », dit comment il l'a vérifié et prévient si un appel dynamique reste possible.
