# T-23 · Problèmes de performance qui cassent à l'échelle

- **Statut** : fait
- **Preneur** : Adama_traore
- **Priorité** : normale
- **Besoins liés** : B-dr-spook-performance
- **Profil** : développeur

## La question

Quels problèmes de performance peut-on repérer en lisant le code, sans mesurer ?

## À livrer

`sources/T-23-<pseudo>.md` (modèle `sources/_modele.md`), avec :
- les motifs (une requête par élément d'une liste, pas de pagination, index manquant sur un champ filtré, chargement complet d'une table, boucle imbriquée sur de gros volumes, images non compressées) ;
- la recette de détection et le correctif minimal pour chacun.

## Pistes

- documentation des ORM sur le chargement anticipé (`select_related`, `with`, `include`).

## Fini quand

- au moins 6 motifs avec leur recette.
