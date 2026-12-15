# T-28 · Calculs fiables : argent, arrondis, dates, cas limites, états

- **Statut** : fait
- **Preneur** : Adama_traore
- **Priorité** : haute
- **Besoins liés** : B-dr-spook-calculs-fiables, B-dr-spook-logique-metier
- **Profil** : développeur ; la comptabilité ou la facturation aide

## La question

Quelles erreurs rendent un calcul métier faux sans que rien ne plante, et comment les repérer ?

## À livrer

`sources/T-28-<pseudo>.md` (modèle `sources/_modele.md`), avec :
- les motifs : argent en nombres à virgule, arrondi au mauvais moment, taxes et remises dans le mauvais ordre, fuseaux horaires et dates d'effet, division par zéro, valeurs vides ou négatives, états impossibles (machine à états non vérifiée) ;
- pour chacun : exemple, recette de détection, correctif minimal.

## Pistes

- documentation des types décimaux par langage ;
- vos propres bugs de calcul passés.

## Fini quand

- au moins 8 motifs avec leur recette.
