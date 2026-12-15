# T-02 · Catalogue des bugs silencieux de logique métier

- **Statut** : fait
- **Preneur** : Adama_traore
- **Priorité** : haute
- **Besoins liés** : B-dr-spook-logique-metier
- **Profil** : développeur ; avoir déjà chassé ce genre de bug aide

## La question

Quels sont les motifs connus où une donnée est mise à jour mais ignorée par les calculs, et comment les repérer en lisant le code (sans exécuter l'application) ?

## À livrer

`sources/T-02-<pseudo>.md` (modèle `sources/_modele.md`), avec :
- au moins 8 motifs, chacun avec : description, petit exemple de code, recette de détection (quoi chercher, où), faux positifs possibles ;
- le motif du cas réel (copie de valeur à la création du contrat) en premier.

## Pistes

- copie dénormalisée jamais resynchronisée, valeur figée à la création, cache non invalidé, champ calculé non recalculé, deux sources de vérité, lecture d'un historique au lieu de la valeur courante, valeur par défaut qui écrase, mauvaise date d'effet ;
- notions d'analyse de flux de données : écriture sans lecture, lecture d'une variable que rien n'écrit ;
- vos propres bugs de projets passés : c'est la meilleure source.

## Fini quand

- 8 motifs ou plus, chacun avec sa recette de détection ;
- chaque recette dit quels fichiers lire en premier (modèles, services de calcul, écritures en base).
