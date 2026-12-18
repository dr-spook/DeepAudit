# T-17 · Cas de test : code mort et structure dans une app web

- **Statut** : fait
- **Preneur** : Adama_traore
- **Priorité** : haute
- **Besoins liés** : B-dr-spook-code-mort, B-dr-spook-structure-syntaxe
- **Profil** : connaître JS ou PHP aide

## La question

Un petit projet web avec des routes mortes, des imports inutiles, une balise non fermée et une variable de configuration non documentée.

## À livrer

Un dossier `cas/<pseudo>-web/` (voir `cas/README.md`), en JS (Express ou Next.js) ou en PHP (Laravel) : au moins 6 anomalies, 2 pièges à faux positif et `attendus.md`.

## Pistes

- un piège : une route appelée par une tâche planifiée ou un webhook, donc vivante même si aucune page ne l'appelle.

## Fini quand

- `attendus.md` est rempli ;
- la stack est différente de celle de T-16.
