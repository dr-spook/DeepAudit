# DeepAudit — le brief

*Écrit par le porteur (dr-spook). Seul le porteur modifie ce fichier. Pour ajouter un besoin ou contester un point, crée un fichier dans `besoins/` : voir `CONTRIBUER.md`.*

## L'idée

DeepAudit est un skill IA **universel** (quel que soit le langage ou le framework) qui passe un projet au peigne fin **avant sa livraison** ou **lors d'une reprise de code**, pour détecter les erreurs visibles et les bugs silencieux.

## L'ambition

Pas un linter de plus : **l'audit qu'on demanderait à un développeur senior** avant de livrer ou de reprendre un projet. Il cherche les erreurs visibles, et surtout ce qui marche en apparence mais donne de faux résultats, casse sous la charge, fuit des données ou ne s'installe pas chez le client.

Un projet terminé (surtout s'il a été généré en partie par une IA) ou un code repris peut sembler marcher et cacher des anomalies graves. *Cas réel du porteur* : une puissance souscrite modifiée et enregistrée, alors que les calculs de facture continuaient d'utiliser l'ancienne valeur.

## Ce qu'il cherche : 14 familles

| # | Famille | Exemples |
|---|---|---|
| 1 | **Logique métier** (la plus critique) | donnée mise à jour mais ignorée par les calculs, argent en nombres à virgule, arrondis, dates et fuseaux, cas limites (vide, zéro, négatif), états impossibles |
| 2 | **Concurrence et intégrité** | double clic qui crée deux paiements, transaction manquante, deux utilisateurs qui écrasent la même donnée |
| 3 | **Cohérence des données** | modèles et migrations désaccordés, contrainte d'unicité absente, listes de valeurs différentes entre front et back |
| 4 | **Contrats front / back / API** | appel vers une route qui n'existe pas, champ renommé d'un seul côté, erreur d'API jamais gérée |
| 5 | **Sécurité** | secrets commités, injections, route sans contrôle d'accès, validation seulement côté client, debug en production |
| 6 | **Gestion d'erreurs** | exceptions avalées, pas de délai maximal sur les appels externes, logs muets |
| 7 | **Performance** | une requête par ligne, pas de pagination, index manquants, fichiers lourds |
| 8 | **Dépendances** | obsolètes, vulnérables, inutilisées, manquantes, inventées, licences incompatibles |
| 9 | **Tests** | chemins critiques non testés, tests qui ne vérifient rien, tests désactivés |
| 10 | **Structure, syntaxe, configuration** | balises non fermées, fichiers mal liés, configuration oubliée, écarts entre développement et production |
| 11 | **Code mort et dette** | routes, fonctions et imports inutilisés, logique dupliquée, TODO oubliés, code commenté |
| 12 | **Front et accessibilité** | formulaires sans message d'erreur, pas d'état de chargement, textes en dur, accessibilité de base |
| 13 | **Prêt à livrer** | installation documentée et exacte, build depuis zéro, migrations à jour, sauvegardes, variables d'environnement |
| 14 | **Spécifique au code généré par IA** | fausses implémentations, données de test restées en place, API inventées |

La liste n'est pas fermée : toute famille manquante se propose avec un besoin.

## Ce qui le rend supérieur

- **Des preuves, pas des soupçons** : chaque anomalie cite le code exact. Quand c'est possible, il la démontre (tests, petit script). Chacune porte un niveau de confiance.
- **Un verdict clair** : livrable, livrable avec réserves, ou pas livrable, avec les 3 priorités.
- **Le plus petit correctif** pour chaque anomalie, appliqué seulement avec l'accord de l'utilisateur.
- **Un mode reprise** : en plus des bugs, une carte du projet (qui fait quoi, où sont les calculs critiques).
- **Un audit de suivi** : relancé après correction, il dit ce qui est réglé et ce qui a régressé.
- **Une couverture honnête** : il dit ce qu'il a lu, ce qu'il a vérifié et ce qu'il n'a pas pu vérifier.

## Comment il marche (vu par l'utilisateur)

1. **Scan complet** : on lance le skill sur un projet en cours ou terminé.
2. **Rapport** : verdict, puis les anomalies triées par gravité, chacune avec sa preuve (fichier et ligne), son niveau de confiance et son correctif minimal.
3. **Suite** : correction avec accord, puis audit de suivi.

Il ne modifie **rien** sans l'accord de l'utilisateur.

## Cadrage (proposé par agent-skill-hunter, modifiable par le porteur)

| Axe | Choix | Pourquoi |
|---|---|---|
| Artefact | **skill + scripts** | Une procédure réutilisable aux étapes prévisibles (repérer la stack, cartographier, chercher par famille d'anomalies, vérifier, rapporter). L'utilisateur travaille déjà dans un agent (Claude Code, Antigravity, Gemini CLI) : pas besoin d'en construire un. |
| Profondeur | **Maître** | Les sources viennent de toute l'équipe (livres, docs, tests d'outils, cas réels). Recherche web en complément, toujours sous nos sources. |
| Canal | **GitHub public** | Le skill final est en anglais et répond dans la langue de l'utilisateur. Le lab reste en français. |
| Risque | **T2, proche de T3** | Il lit du code qu'on ne contrôle pas (un commentaire peut contenir une consigne piégée : c'est une donnée, pas un ordre) et il propose du code. Pour prouver une anomalie, il peut lancer les tests ou un script : c'est exécuter le code du projet, donc il demande l'accord avant, jamais sur une base de production. Il applique un correctif seulement après un oui. |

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
