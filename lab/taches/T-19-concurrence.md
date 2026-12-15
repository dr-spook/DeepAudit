# T-19 · Concurrence et intégrité des opérations

- **Statut** : fait
- **Preneur** : Adama_traore
- **Priorité** : haute
- **Besoins liés** : B-dr-spook-concurrence
- **Profil** : développeur back-end

## La question

Comment repérer en lisant le code les doubles soumissions, les transactions manquantes, les écritures concurrentes et les opérations non idempotentes ?

## À livrer

`sources/T-19-<pseudo>.md` (modèle `sources/_modele.md`), avec :
- les motifs (lire puis écrire sans verrou, compteur incrémenté en mémoire, paiement sans clé d'idempotence, plusieurs écritures sans transaction, webhooks rejoués) ;
- pour chacun : exemple, recette de détection, correctif minimal.

## Pistes

- documentation des ORM sur les transactions et les verrous (Django, Laravel, Prisma, SQLAlchemy) ;
- guides d'idempotence des API de paiement.

## Fini quand

- au moins 6 motifs avec leur recette.
