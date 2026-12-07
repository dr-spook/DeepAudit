# Prêt à lancer la création ?

`python lab/etat.py` vérifie les cases automatiques. Les autres se cochent à l'œil.

## Automatique

- [ ] Toutes les tâches de priorité **haute** sont `fait`.
- [ ] Chaque tâche `fait` a au moins une livraison (`sources/T-<nn>-…` ou `cas/…`).
- [ ] Au moins **3 cas de test** complets (`projet/` + `attendus.md`).

## À l'œil (le lanceur)

- [ ] Le porteur a relu `BRIEF.md` et l'a mis à jour si les recherches l'ont fait changer (par exemple : Graphify n'existe pas, la sécurité entre dans le périmètre).
- [ ] Les cas de test couvrent au moins 3 stacks différentes.
- [ ] Aucune source ne contient de code de client, de secret ou de long passage copié.
- [ ] Les tâches `normale` non faites sont acceptées comme « pour la v2 ».

## Lancer

Dans un agent où agent-skill-hunter est installé, à la racine du dépôt :

```
/agent-skill-hunter CREATE profondeur Maître, canal GitHub, du skill DeepAudit à partir du lab :
- lab/BRIEF.md et lab/besoins/ = le cahier des charges (fusionne les doublons, annonce chaque contradiction tranchée) ;
- lab/sources/ = les sources à distiller (une source = un fichier) ;
- lab/cas/ = le jeu de test : ne lis jamais les attendus.md avant d'avoir audité les projets ;
- recherche web complémentaire autorisée (§12), toujours sous nos sources.
Écris le skill dans skills/deepaudit/, un CHANGELOG qui crédite chaque contributeur par pseudo, et un rapport lab/rapport-creation.md : besoins retenus, fusionnés, écartés (et pourquoi).
```

Puis on teste le skill sur `lab/cas/` (copies sans `attendus.md`) avant de publier.
