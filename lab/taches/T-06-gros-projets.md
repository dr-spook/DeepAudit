# T-06 · Auditer un projet plus grand que le contexte

- **Statut** : fait
- **Preneur** : Adama_traore
- **Priorité** : haute
- **Besoins liés** : B-dr-spook-universel, B-dr-spook-outils-optionnels
- **Profil** : avoir utilisé un agent de code sur un gros dépôt aide

## La question

Un agent ne peut pas lire 500 fichiers d'un coup. Dans quel ordre lit-il, comment garde-t-il des notes entre deux lots, et comment sait-il qu'il n'a rien oublié ?

## À livrer

`sources/T-06-<pseudo>.md` (modèle `sources/_modele.md`), avec :
- une stratégie par étapes : carte du projet, priorités (calculs, écritures en base, routes), lots, fichier de notes, couverture finale ;
- ce que la stratégie devient quand Graphify ou un outil similaire est disponible.

## Pistes

- regarder comment les agents de code gèrent les gros dépôts (recherche ciblée, sous-agents, résumés) ;
- teste sur un dépôt open source de taille moyenne avec ton agent habituel et note ce qui marche.

## Fini quand

- la stratégie tient en une page ;
- elle donne une mesure de couverture (quels dossiers ont été lus, lesquels non).
