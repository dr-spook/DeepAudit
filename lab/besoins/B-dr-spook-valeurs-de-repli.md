# DeepAudit doit traquer en priorité les valeurs de repli qui cachent une donnée absente ou nulle (`x || défaut`, `get(clé, défaut)`)

- **Proposé par** : dr-spook
- **Date** : 2026-12-17
- **Type** : besoin
- **Lien** : complète B-dr-spook-logique-metier, B-dr-spook-securite et B-dr-spook-pret-a-livrer

## Pourquoi

Le même motif est ressorti dans trois recherches indépendantes, à chaque fois sans erreur visible :
- il écrase une remise légitime de 0 (T-02, motif 7) ;
- il applique une remise par défaut quand la configuration est mal écrite (T-11, défaut D11) ;
- il remplace un secret absent par un secret public. Dans l'essai de T-27, c'est la faille la plus grave : un projet de référence de 3 800 ★ signe ses jetons avec `superSecret` dès que `JWT_SECRET` est vide, ce que son propre README provoque.

Aucun linter testé ne le signale. Le motif est court, fréquent dans le code écrit par IA et facile à chercher : il mérite une règle dédiée.

## Exemple concret

`secret: process.env.JWT_SECRET || 'superSecret'`. DeepAudit dit :

« **Critique** : `auth.ts:16`. Si `JWT_SECRET` est absent **ou vide**, le serveur signe les jetons avec une valeur écrite dans le code. N'importe qui peut alors se connecter sous n'importe quel compte. Corriger en faisant **refuser le démarrage** quand la variable manque, au lieu de prévoir une valeur de repli. »

Gravité selon ce que remplace la valeur de repli :
- un **secret** (clé, mot de passe, jeton) : **critique** ;
- une **valeur métier** (taux, prix, remise, seuil) où 0 ou vide est légitime : **majeure**. Avec `??` ou `is None`, le 0 est préservé ;
- l'**URL d'un service de production** : majeure ;
- un **réglage technique** (port, délai, taille de page) : en général acceptable, ne pas signaler.

Formes à chercher : `||` et `or` suivis d'une valeur ; `.get(clé, valeur)` ; `os.getenv("X", valeur)` ; `env('X', valeur)` ; `ENV.fetch("X", valeur)`. Ensuite, toujours lire ce que la valeur remplace avant de conclure.
