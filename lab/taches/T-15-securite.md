# T-15 · Quelle place pour la sécurité ?

- **Statut** : libre
- **Preneur** : —
- **Priorité** : normale
- **Besoins liés** : à créer selon la réponse
- **Profil** : notions de sécurité web

## La question

Le brief ne parle pas de sécurité. DeepAudit doit-il vérifier les bases (secrets commités, dépendances vulnérables, injections évidentes) ou laisser ça à des outils dédiés ?

## À livrer

`sources/T-15-<pseudo>.md` (modèle `sources/_modele.md`), avec :
- les contrôles de sécurité les moins chers et les plus utiles, avec un outil pour chacun ;
- ce qui ferait double emploi avec les outils existants (lien avec T-14) ;
- une recommandation argumentée, puis un besoin `B-<pseudo>-securite.md` si tu recommandes de l'inclure.

## Pistes

- détection de secrets (gitleaks…), audit de dépendances (npm audit, pip-audit…) ;
- OWASP Top 10.

## Fini quand

- recommandation écrite, avec les arguments pour et contre.
