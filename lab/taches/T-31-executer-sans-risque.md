# T-31 · Prouver en exécutant, sans risque

- **Statut** : pris
- **Preneur** : FranckAlain00
- **Priorité** : haute
- **Besoins liés** : B-dr-spook-preuves-confiance
- **Profil** : connaître Docker ou les environnements virtuels aide

## La question

Pour prouver une anomalie, DeepAudit peut lancer les tests ou un petit script. Comment le faire sans danger (code non fiable, base de production, envoi d'e-mails, paiements réels) ?

## À livrer

`sources/T-31-<pseudo>.md` (modèle `sources/_modele.md`), avec :
- les règles : demander l'accord, jamais sur une base de production, couper les envois externes, environnement isolé quand c'est possible ;
- comment repérer la configuration de production pour l'éviter ;
- ce que l'on fait quand on ne peut rien exécuter (preuve par lecture seulement, confiance plus basse).

## Pistes

- conteneurs, environnements virtuels, variables d'environnement de test, bacs à sable des services de paiement.

## Fini quand

- les règles tiennent en 10 lignes ;
- un exemple réel de preuve exécutée est documenté.
