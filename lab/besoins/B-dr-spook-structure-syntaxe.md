# DeepAudit doit détecter les erreurs de structure, de syntaxe et de configuration

- **Proposé par** : dr-spook
- **Date** : 2026-12-07
- **Type** : besoin
- **Lien** : —

## Pourquoi

Ce sont les erreurs les plus simples, mais elles cassent une livraison : une balise non fermée, un fichier mal lié, une variable de configuration attendue mais jamais définie.

## Exemple concret

Le code lit `STRIPE_KEY`, mais elle n'apparaît ni dans `.env.example` ni dans la doc d'installation. DeepAudit le signale comme « oubli de configuration ».
