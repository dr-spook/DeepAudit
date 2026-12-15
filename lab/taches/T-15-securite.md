# T-15 · Contrôles de sécurité : lesquels et comment

- **Statut** : fait
- **Preneur** : Adama_traore
- **Priorité** : haute
- **Besoins liés** : B-dr-spook-securite
- **Profil** : notions de sécurité web

## La question

La sécurité est dans le périmètre. Quels contrôles DeepAudit fait-il, dans quel ordre, avec quels outils s'ils sont installés et quelle méthode à la main sinon ?

## À livrer

`sources/T-15-<pseudo>.md` (modèle `sources/_modele.md`), avec :
- une liste de contrôles classés par gravité : secrets commités, injections (SQL, commandes, templates), contrôle d'accès manquant sur une route (lire la donnée d'un autre), validation seulement côté client, upload de fichiers, CORS, debug en production, cookies et sessions ;
- pour chacun : quoi chercher dans le code, l'outil qui aide, les faux positifs ;
- ce qu'on laisse aux outils spécialisés (lien avec T-14).

## Pistes

- OWASP Top 10 et OWASP ASVS ;
- détection de secrets (gitleaks, trufflehog), Semgrep.

## Fini quand

- au moins 10 contrôles, chacun avec sa recette ;
- le contrôle d'accès route par route est décrit pas à pas.
