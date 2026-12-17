# T-22 · Erreurs avalées et appels sans filet

- **Statut** : pris
- **Preneur** : dr-spook
- **Priorité** : normale
- **Besoins liés** : B-dr-spook-gestion-erreurs
- **Profil** : développeur

## La question

Quels motifs de gestion d'erreurs transforment une panne visible en bug silencieux, et comment les détecter ?

## À livrer

`sources/T-22-<pseudo>.md` (modèle `sources/_modele.md`), avec :
- les motifs (bloc d'exception vide, erreur journalisée puis ignorée, promesse sans gestion d'échec, appel réseau sans délai maximal, valeur par défaut qui masque une erreur) ;
- la recette de détection par langage.

## Pistes

- règles des linters sur ces motifs (Ruff, ESLint, PHPStan).

## Fini quand

- au moins 6 motifs avec leur recette.
