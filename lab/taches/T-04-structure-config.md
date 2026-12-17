# T-04 · Erreurs de structure, de syntaxe et de configuration

- **Statut** : fait
- **Preneur** : FranckAlain00
- **Priorité** : haute
- **Besoins liés** : B-dr-spook-structure-syntaxe, B-dr-spook-universel
- **Profil** : débutant ok

## La question

Comment repérer les erreurs de structure (HTML mal formé, liens et imports cassés, fichiers manquants) et les oublis de configuration (variable lue mais jamais définie), avec ou sans outil ?

## À livrer

`sources/T-04-<pseudo>.md` (modèle `sources/_modele.md`), avec :
- par écosystème, le linter ou validateur de référence et sa commande ;
- une méthode pour comparer les variables de configuration lues par le code avec celles documentées (`.env.example`, README) ;
- les liens et chemins cassés (assets, templates, imports relatifs).

## Pistes

- validateur HTML du W3C, linters (ESLint, Ruff, PHPStan…) ;
- chercher `process.env`, `os.environ`, `getenv`, `env(` et comparer.

## Fini quand

- la méthode de comparaison de configuration est écrite pas à pas ;
- au moins 4 écosystèmes couverts.
