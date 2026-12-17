# T-20 · Cohérence entre modèles, migrations, base et front

- **Statut** : pris
- **Preneur** : dr-spook
- **Priorité** : normale
- **Besoins liés** : B-dr-spook-coherence-donnees
- **Profil** : développeur

## La question

Comment vérifier que le schéma de la base, les migrations, les modèles et les valeurs utilisées par le front disent la même chose ?

## À livrer

`sources/T-20-<pseudo>.md` (modèle `sources/_modele.md`), avec :
- les contrôles : migrations non appliquées ou divergentes, champ obligatoire côté base mais pas côté formulaire, contraintes d'unicité ou clés étrangères absentes, listes de valeurs (statuts, rôles) différentes entre front et back ;
- la méthode par framework courant.

## Pistes

- commandes de vérification des migrations (par exemple `makemigrations --check` chez Django).

## Fini quand

- au moins 4 frameworks couverts.
