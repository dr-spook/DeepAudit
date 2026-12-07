# DeepAudit doit utiliser Graphify ou Context7 s'ils sont installés, et marcher sans eux

- **Proposé par** : dr-spook
- **Date** : 2026-12-07
- **Type** : fonctionnalité
- **Lien** : —

## Pourquoi

Ces outils allègent le contexte et la vérification des API, mais tout le monde ne les a pas et leur configuration est pénible.

## Exemple concret

Avec Graphify installé, DeepAudit interroge la carte du code au lieu de lire 50 fichiers. Sans Graphify, il fait la même chose plus lentement, et il le dit en une ligne.
