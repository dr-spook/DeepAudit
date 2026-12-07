# DeepAudit doit auditer les dépendances

- **Proposé par** : dr-spook
- **Date** : 2026-12-07
- **Type** : besoin
- **Lien** : —

## Pourquoi

Les dépendances vulnérables, inventées par une IA ou mal licenciées sont un risque que le client hérite sans le savoir.

## Exemple concret

Un paquet listé dans `requirements.txt` n'existe pas sur PyPI : l'installation échoue chez le client, ou pire, quelqu'un publie un paquet piégé sous ce nom.
