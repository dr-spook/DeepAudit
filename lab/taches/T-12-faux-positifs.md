# T-12 · Prouver une anomalie et éviter les faux positifs

- **Statut** : fait
- **Preneur** : Adama_traore
- **Priorité** : haute
- **Besoins liés** : B-dr-spook-rapport
- **Profil** : développeur expérimenté de préférence

## La question

Un auditeur IA peut inventer des bugs. Quelles règles l'obligent à prouver chaque anomalie, et comment indique-t-il son niveau de confiance ?

## À livrer

`sources/T-12-<pseudo>.md` (modèle `sources/_modele.md`), avec :
- les règles de preuve (citer le code exact, suivre le chemin d'exécution, chercher le contre-exemple) ;
- une échelle de confiance (certain, probable, à vérifier) avec un critère par niveau ;
- quand et comment confirmer en lançant les tests ou un petit script.

## Pistes

- pratiques de revue de code (guides publics de revue de code) ;
- comment les outils d'analyse statique notent leur confiance.

## Fini quand

- les règles tiennent en 10 lignes ;
- chaque niveau de confiance a un critère vérifiable.
