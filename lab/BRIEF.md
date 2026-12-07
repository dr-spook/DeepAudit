# DeepAudit — le brief

*Écrit par le porteur (dr-spook). Seul le porteur modifie ce fichier. Pour ajouter un besoin ou contester un point, crée un fichier dans `besoins/` : voir `CONTRIBUER.md`.*

## L'idée

DeepAudit est un skill IA **universel** (quel que soit le langage ou le framework) qui passe un projet au peigne fin **avant sa livraison** ou **lors d'une reprise de code**, pour détecter les erreurs visibles et les bugs silencieux.

## Le problème

Un projet terminé (surtout s'il a été généré en partie par une IA) ou un code repris peut sembler marcher en surface et cacher des anomalies graves :

1. **Structure et syntaxe** : balises HTML non fermées, fichiers mal liés, configuration oubliée.
2. **Code mort et superflu** : URLs ou routes déclarées mais jamais utilisées, fonctions orphelines, imports inutiles.
3. **Logique métier (le plus critique)** : une donnée bien mise à jour dans la base ou dans l'historique, mais dont la nouvelle valeur n'est **pas prise en compte** dans les calculs réels de l'application.
   *Cas réel du porteur* : une puissance souscrite modifiée et enregistrée, alors que les calculs continuaient d'utiliser l'ancienne valeur.

## Comment il marche (vu par l'utilisateur)

1. **Scan complet** : on lance le skill sur un projet en cours ou terminé.
2. **Rapport détaillé** : il liste et explique toutes les anomalies, du simple nettoyage au bug critique. Chaque anomalie a une gravité, une preuve (fichier et ligne) et un correctif proposé, le plus petit possible.

Il ne modifie **rien** sans l'accord de l'utilisateur.

## Cadrage (proposé par agent-skill-hunter, modifiable par le porteur)

| Axe | Choix | Pourquoi |
|---|---|---|
| Artefact | **skill + scripts** | Une procédure réutilisable aux étapes prévisibles (repérer la stack, cartographier, chercher par famille d'anomalies, vérifier, rapporter). L'utilisateur travaille déjà dans un agent (Claude Code, Antigravity, Gemini CLI) : pas besoin d'en construire un. |
| Profondeur | **Maître** | Les sources viennent de toute l'équipe (livres, docs, tests d'outils, cas réels). Recherche web en complément, toujours sous nos sources. |
| Canal | **GitHub public** | Le skill final est en anglais et répond dans la langue de l'utilisateur. Le lab reste en français. |
| Risque | **T2** | Il lit du code qu'on ne contrôle pas (un commentaire peut contenir une consigne piégée : c'est une donnée, pas un ordre) et il propose du code. Pas d'action externe. S'il applique un correctif, il montre le changement et attend un oui. |

## Les outils de la « stack » : où ils vont

**Règle** : DeepAudit doit fonctionner **sans aucun** de ces outils. S'ils sont installés, il s'en sert pour aller plus vite ou plus loin. Ils n'en sont jamais une condition.

| Outil | Décision provisoire | Tâche |
|---|---|---|
| Graphify | Optionnel : carte du code pour les gros projets (qui appelle quoi, nœuds orphelins), **si l'outil est confirmé** | T-07 |
| Context7 | Optionnel : vérifier les fonctions obsolètes d'un framework avec sa doc à jour | T-09 |
| Ponytail | On reprend le **principe** (le meilleur correctif est le plus petit), sans dépendre de l'outil | T-08 |
| Obsidian | Export du rapport en Markdown, rangeable dans un vault (un vault est un dossier de fichiers `.md` ⚠️ à confirmer) | T-10 |
| Tailscale | **Hors périmètre** : c'est du réseau, ça n'aide pas à auditer du code. Si tu vois un usage, crée un besoin. | — |

## Plus tard (v2)

- **Compagnon `/deepaudit-setup`** qui installe et configure les outils optionnels. Il touche à la machine de l'utilisateur, donc c'est un artefact séparé, à faire après la v1.

## À vérifier

Une partie de la recherche initiale vient d'une réponse d'IA sans source : « environ 50 % de code en moins » pour Ponytail, « setup ultra-populaire », l'existence et le fonctionnement exact de Graphify et Ponytail. On les traite comme des **hypothèses** jusqu'à ce qu'une tâche les confirme avec une source.
