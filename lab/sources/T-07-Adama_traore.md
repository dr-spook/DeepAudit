# Graphify : vérifier qu'il existe, ce qu'il fait et ses limites pour DeepAudit

- **Tâche** : T-07 | fait
- **Auteur** : Adama_traore
- **Date** : 2026-12-18
- **Type** : doc officielle + test perso
- **Référence** : pages et registres consultés le 2026-12-18.
  - Dépôt GitHub officiel : https://github.com/Graphify-Labs/graphify
  - README et manifeste sur `main` : https://raw.githubusercontent.com/Graphify-Labs/graphify/main/README.md et https://raw.githubusercontent.com/Graphify-Labs/graphify/main/pyproject.toml
  - Paquet PyPI officiel (`graphifyy`) : https://pypi.org/pypi/graphifyy/json
  - Homonyme PyPI absent (`graphify` → 404) : https://pypi.org/pypi/graphify/json
  - Homonyme npm (`graphify`, *Random Graph Generator* de `emeraldarrow`) : https://registry.npmjs.org/graphify

## Ce qu'il faut retenir

### 1. Identité, homonymes, licence et compatibilité Windows

- **Existence confirmée** : **Graphify** existe bien (`Graphify-Labs/graphify`, anciennement `safishamsi/graphify` d'après `pyproject.toml`), publié sur PyPI sous le nom **`graphifyy`** (avec **deux `y`**, version testée `0.9.131`), alors que la commande CLI et le skill s'appellent `graphify` *(source : PyPI `graphifyy`, README)*.
- **Homonymes repérés** :
  - Sur **PyPI**, le nom `graphify` tout court renvoie `404` *(vérifié le 2026-12-18)* ;
  - Sur **npm**, le paquet `graphify` (`emeraldarrow/Graphify`) est un *Random Graph Generator* sans aucun rapport avec l'audit de code *(source : npm registry)*.
- **Licence** : **MIT** (`license = { text = "MIT" }` dans `pyproject.toml`).
- **Compatibilité Windows** : **Oui.** Le README documente l'ajout de `%APPDATA%\Python\Python3xx\Scripts` au `PATH` (ou `pipx install graphifyy`), la CLI `0.9.131` inclut des cibles dédiées `windows` et `antigravity-windows`, et son `SKILL.md` écrit les fichiers sidecar via Python pour éviter les dérives d'encodage PowerShell.

### 2. Ce qu'il produit, langages couverts et interrogation par un agent

- **Architecture** : graphe NetworkX local (`graphify-out/graph.json`) + rapport (`GRAPH_REPORT.md`) + visualisation HTML (`graph.html`), sans base externe requise *(source : README)*.
- **Extraction AST sans LLM pour le code** : repose sur `tree-sitter`. Le README initial cite 13 langages (`.py`, `.ts`, `.js`, `.go`, `.rs`, `.java`, `.c`, `.cpp`, `.rb`, `.cs`, `.kt`, `.scala`, `.php`), mais la version `0.9.131` embarque des extracteurs dédiés pour plus de 40 langages/formats (ajoutant notamment Swift, Dart, Elixir, Erlang, Lua, Bash, PowerShell, SQL, Vue/Svelte/Astro, Terraform, YAML, Solidity, COBOL, etc. ; *constaté dans `graphify.extract`*).
- **Extraction sémantique (LLM)** : utilisée **uniquement** pour les docs (`.md`, `.txt`, `.rst`), PDF et images ; sur un dépôt de code pur, aucun appel LLM ni clé API n'est nécessaire.
- **Comment un agent l'interroge** :
  - CLI : `graphify query "<question>"` (BFS/DFS, option `--budget`), `graphify path "<A>" "<B>"`, `graphify explain "<noeud>"`, `graphify section "<titre>"` ;
  - Serveur **MCP** (`--mcp`) ou lecture directe des articles Markdown générés (`--wiki`) ;
  - Effet de bord observé en `0.9.131` : sans `GRAPHIFY_NO_AUTO_REFRESH=1`, `graphify` met automatiquement à jour ses copies de skill détectées dans `~/.claude/skills/`, `~/.gemini/skills/`, etc.

### 3. Nœuds orphelins (code mort) et flux de données

- **Nœuds orphelins (code mort) — Oui, indirectement :** dans le graphe, chaque fonction a quand même au minimum une arête `contains` depuis son fichier (et parfois `references` vers ses annotations de type), donc elle n'est **pas** de degré 0. On repère le code potentiellement mort en cherchant les nœuds appelables (`_callable: True`) sans aucune arête `calls` entrante (visible avec `graphify explain`), mais `GRAPH_REPORT.md` ne fournit pas de liste « code mort » prête à l'emploi.
- **Flux de données (*data flows*) — Non :** l'extraction AST produit des arêtes structurelles (`calls`, `imports`, `imports_from`, `contains`, `references` de types, `method`, `rationale_for`). Elle montre **qui appelle qui**, mais ne suit pas la propagation des valeurs de variables ni la logique métier (ex. elle ne détectera pas qu'une variable de calcul lit une ancienne copie de champ ou qu'une requête SQL oublie `AND owner_id = ?`).

## Ce que j'ai testé moi-même

- **Date** : 2026-12-18 dans un venv Python 3.14.4 (`/tmp/venv-graphify`) sur une copie de `lab/cas/Adama_traore-securite/projet/` (`T-32`).
- **Installation pas à pas :**
  1. `python3 -m venv /tmp/venv-graphify`
  2. `/tmp/venv-graphify/bin/pip install graphifyy` → installe `graphifyy 0.9.131` (avec `networkx`, `graspologic`, `tree-sitter-*`).
  3. `/tmp/venv-graphify/bin/graphify --help` → affiche la liste complète des sous-commandes (`path`, `explain`, `section`, `diagnose`, `export`, `hook`, `install`).
- **Construction AST (sans LLM) et requêtes réelles :**
  - Extraction sur les 8 fichiers Python du cas : **56 nœuds, 134 arêtes** (`imports`: 23, `imports_from`: 12, `contains`: 24, `references`: 21, `calls`: 39, `rationale_for`: 8, `method`: 7).
  - Commande `graphify query "get_invoice_for_owner"` → retrouve le chemin complet `_dispatch() --calls--> get_invoice_summary() --calls--> get_invoice_for_owner()` (`app.py:L50` → `handlers/invoices.py:L19` → `db.py:L65`).
  - Commande `graphify explain "legacy_export_csv"` (fonction morte plantée dans `handlers/invoices.py:57`) → affiche `Degree: 2` avec uniquement `<-- invoices.py [contains]` et `--> Any [references]` : **0 appel entrant** (`calls`), mais `DEGREE_0_NODES` était vide (`[]`).

## Doutes et limites

- **Écart version dépôt / PyPI** : le `pyproject.toml` sur la branche `main` du dépôt GitHub indique `0.1.14` alors que PyPI publie déjà `0.9.131` (le développement actif des nouvelles versions passe par d'autres branches/tags).
- **Test Windows non exécuté** : la prise en charge Windows est documentée dans le README et visible dans les options CLI (`windows`, `antigravity-windows`), mais le test réel a été mené sous Linux.
- **Usage recommandé pour DeepAudit** : utile comme accélérateur d'orientation (T-06) sur les gros projets déjà indexés, jamais comme détecteur autonome de bugs de logique métier ou de sécurité.

## Droits

Reformulé à partir du dépôt officiel et des métadonnées PyPI/npm vérifiées (citations courtes uniquement), complété par installation et exécution locales de `graphifyy 0.9.131` (licence MIT).
