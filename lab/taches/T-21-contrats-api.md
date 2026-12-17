# T-21 · Contrats entre front, back et API externes

- **Statut** : fait
- **Preneur** : dr-spook
- **Priorité** : haute
- **Besoins liés** : B-dr-spook-contrats-api
- **Profil** : développeur full-stack

## La question

Comment repérer un front qui appelle une route absente ou renommée, un champ attendu d'un côté mais pas envoyé de l'autre, une réponse d'erreur jamais gérée ?

## À livrer

`sources/T-21-<pseudo>.md` (modèle `sources/_modele.md`), avec :
- une méthode pour lister les appels du front et les routes du back, puis les croiser ;
- le cas des schémas OpenAPI ou GraphQL quand ils existent ;
- les appels aux API externes : codes d'erreur, délais, changements de version.

## Pistes

- chercher `fetch(`, `axios`, `http.get` côté front et les déclarations de routes côté back.

## Fini quand

- la méthode de croisement est écrite pas à pas et testée sur un petit projet.
