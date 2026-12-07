# DeepAudit doit vérifier la justesse des calculs : argent, arrondis, dates, cas limites, états impossibles

- **Proposé par** : dr-spook
- **Date** : 2026-12-07
- **Type** : besoin
- **Lien** : —

## Pourquoi

Un calcul faux passe tous les tests de surface et coûte de l'argent réel. C'est le cœur de la logique métier, au-delà de la donnée ignorée.

## Exemple concret

Un total en euros calculé en nombres à virgule donne 0,30000000000000004. DeepAudit le signale : « montant monétaire en float (`cart.js:12`), utiliser des centimes entiers ou un type décimal ».
