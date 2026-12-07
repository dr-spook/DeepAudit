# DeepAudit doit vérifier la cohérence entre modèles, migrations, base et front

- **Proposé par** : dr-spook
- **Date** : 2026-12-07
- **Type** : besoin
- **Lien** : —

## Pourquoi

Quand le schéma de la base, les modèles et les listes de valeurs du front divergent, l'application accepte des données fausses sans erreur visible.

## Exemple concret

Le front propose le statut « annulée », que le back ne connaît pas : la commande est enregistrée avec un statut vide.
