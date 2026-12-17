# T-05 · Reconnaître la stack d'un projet

- **Statut** : fait
- **Preneur** : FranckAlain00
- **Priorité** : haute
- **Besoins liés** : B-dr-spook-universel
- **Profil** : débutant ok

## La question

Comment DeepAudit reconnaît-il, en quelques secondes, les langages, frameworks, base de données et points d'entrée d'un projet inconnu ?

## À livrer

`sources/T-05-<pseudo>.md` (modèle `sources/_modele.md`), avec :
- un tableau fichier repère → ce qu'il révèle (`package.json`, `composer.json`, `requirements.txt`, `pyproject.toml`, `pom.xml`, `go.mod`, `Gemfile`, `manage.py`, `artisan`, `next.config.*`…) ;
- comment trouver les points d'entrée (routes, main, tâches planifiées) par stack ;
- le cas des projets mixtes (front + back + scripts).

## Pistes

- outils de détection existants (par exemple github-linguist) pour s'en inspirer.

## Fini quand

- au moins 12 fichiers repères ;
- les points d'entrée de 5 frameworks courants.
