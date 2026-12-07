# DeepAudit doit vérifier que le front et le back parlent le même langage

- **Proposé par** : dr-spook
- **Date** : 2026-12-07
- **Type** : besoin
- **Lien** : —

## Pourquoi

C'est l'inverse du code mort : du code qui appelle quelque chose qui n'existe plus ou a changé de forme.

## Exemple concret

Le front appelle `/api/users/profile`, renommée `/api/me` côté back : la page profil reste vide sans erreur.
