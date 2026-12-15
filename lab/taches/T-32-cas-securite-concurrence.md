# T-32 · Cas de test : sécurité et concurrence

- **Statut** : fait
- **Preneur** : Adama_traore
- **Priorité** : haute
- **Besoins liés** : B-dr-spook-securite, B-dr-spook-concurrence
- **Profil** : développeur back-end

## La question

Un petit projet avec des failles de sécurité et de concurrence plantées, pour vérifier que DeepAudit les trouve sans crier au loup.

## À livrer

Un dossier `cas/<pseudo>-securite/` (voir `cas/README.md`) : au moins 2 failles d'accès (lire la donnée d'un autre), 1 secret factice commité, 1 double paiement possible, 2 pièges à faux positif et `attendus.md`.

## Pistes

- une petite API de factures, dans une stack différente des autres cas.

## Fini quand

- `attendus.md` est rempli.
