# T-25 · Évaluer la qualité réelle des tests

- **Statut** : fait
- **Preneur** : dr-spook
- **Priorité** : normale
- **Besoins liés** : B-dr-spook-tests
- **Profil** : développeur

## La question

Comment juger si les tests d'un projet protègent vraiment les chemins critiques ?

## À livrer

`sources/T-25-<pseudo>.md` (modèle `sources/_modele.md`), avec :
- les signaux d'alerte (pas d'assertion, assertions toujours vraies, tests désactivés, tout est simulé, chemins critiques jamais testés) ;
- comment relier les tests aux calculs critiques trouvés par l'audit ;
- ce que la mesure de couverture dit et ne dit pas.

## Pistes

- notions de test par mutation (mutmut, Stryker).

## Fini quand

- au moins 6 signaux avec leur recette.
