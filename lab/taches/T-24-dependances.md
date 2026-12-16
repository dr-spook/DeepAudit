# T-24 · Audit des dépendances

- **Statut** : pris
- **Preneur** : dr-spook
- **Priorité** : haute
- **Besoins liés** : B-dr-spook-dependances
- **Profil** : débutant ok

## La question

Comment vérifier les dépendances d'un projet : vulnérables, obsolètes, inutilisées, manquantes, inexistantes (inventées par une IA), licences incompatibles ?

## À livrer

`sources/T-24-<pseudo>.md` (modèle `sources/_modele.md`), avec :
- par écosystème : l'outil, la commande, ce qu'il trouve ;
- la méthode pour vérifier qu'un paquet existe vraiment sur son registre ;
- les licences à signaler pour un projet commercial.

## Pistes

- `npm audit`, `pip-audit`, `composer audit`, OSV ; outils de licences ;
- le phénomène des paquets inventés par les IA (« slopsquatting »).

## Fini quand

- au moins 4 écosystèmes ;
- au moins un outil testé pour de vrai.
