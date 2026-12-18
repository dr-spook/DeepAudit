# Auditer un projet plus grand que le contexte

- **Tâche** : T-06 | fait
- **Auteur** : Adama_traore
- **Date** : 2026-12-18
- **Type** : doc officielle + test perso
- **Référence** : pages consultées le 2026-12-18.
  - Anthropic, *Effective harnesses for long-running agents* : https://www.anthropic.com/research/effective-harnesses-for-long-running-agents
  - Anthropic, *Claude Code Best Practices* : https://code.claude.com/docs/en/best-practices
  - Aider, *Repository map* : https://aider.chat/docs/repomap.html
  - Trail of Bits, *audit-context-building* (`SKILL.md`) : https://raw.githubusercontent.com/trailofbits/skills/main/plugins/audit-context-building/skills/audit-context-building/SKILL.md
  - Graphify (`graphifyy` 0.9.131) : https://github.com/Graphify-Labs/graphify et https://pypi.org/pypi/graphifyy/json

## Ce qu'il faut retenir

### 1. La stratégie en une page (5 étapes, sans outil externe)

1. **Cartographier sans lire les fichiers**
   - Lister les fichiers suivis avec `git ls-files` (ou exclure `node_modules/`, `vendor/`, `.venv/`, `dist/`, `build/`).
   - Écarter aussi le **code généré** (`*.gen.*`, `routeTree.gen.ts`, lockfiles, assets) avant tout comptage.
   - Compter fichiers et lignes par dossier racine, lire les manifestes (`package.json`, `pyproject.toml`, etc.) et le `README` pour identifier la stack et les points d'entrée (voir T-05).
2. **Classer par priorité (3 vagues)**
   - **P1 — Cœur critique** : calculs métier/argent, écritures en base (`INSERT`/`UPDATE`/`DELETE`, transactions, migrations), authentification/permissions, configuration/secrets.
   - **P2 — Surfaces et contrats** : routes HTTP, contrôleurs, webhooks, jobs planifiés (`cron`, queues), clients API front ↔ back.
   - **P3 — Reste et tests** : utilitaires partagés, vues UI, tests (vérifier les assertions des chemins P1 en priorité).
3. **Lire par lots bornés (et sous-agents si très gros)**
   - Découper en lots de **5 à 10 fichiers** (ou ~1 500–2 500 lignes). Pour les fichiers > 300 lignes, cibler d'abord les symboles par `grep -n` puis lire par plages de lignes *(source : Claude Code Best Practices)*.
   - Séparer la compréhension de l'architecture de la chasse aux bugs *(source : Trail of Bits)* ; si le dépôt dépasse ~150 fichiers de code, déléguer la lecture de sous-ensembles à des sous-agents en lecture seule qui ne renvoient qu'un résumé structuré.
4. **Maintenir un fichier de notes persistant (hors dépôt audité)**
   - Tenir un fichier temporaire (ex. `deepaudit-notes.md` en dossier scratch, jamais écrit dans le repo sans accord) mis à jour après **chaque lot** *(principe `claude-progress.txt`, source : Anthropic)* :
     1. **Carte & flux critiques** (modules, où passent argent/données sensibles) ;
     2. **Anomalies prouvées** (`fichier:ligne` + preuve + gravité) ;
     3. **Pistes ouvertes** (contrats front/back ou variables à croiser au lot suivant) ;
     4. **Journal des lots** (`lot #`, fichiers lus, reste à lire).
5. **Mesurer et afficher la couverture finale**
   - Calculer la couverture réelle à partir du journal des lots, **dossier par dossier** :

| Dossier / Zone | Fichiers lus / Total | Lignes lues / Total | Statut & raison |
|---|---|---|---|
| `backend/app/api/` | 12 / 12 | 980 / 980 | **Lu intégralement** (P1+P2) |
| `frontend/src/client/` | 0 / 8 | 0 / 1 420 | **Exclu** (code généré `*.gen.ts`) |
| `legacy/` | 0 / 45 | 0 / 6 800 | **Non lu** (hors budget / signalé) |

### 2. Ce que ça change quand Graphify (ou équivalent) est disponible

- **Graphe déjà présent (`graphify-out/graph.json`)** : interroger d'abord `graphify query "<question>" --budget 1500`, `graphify path` et `graphify explain` pour localiser les flux critiques et nœuds centraux (*god nodes*) avant d'ouvrir le moindre fichier.
- **Outil installé sans graphe préalable** : l'extraction AST du code est rapide et sans appel LLM *(source : Graphify)* — ou, à défaut, une carte de symboles par dépendances type **RepoMap** (`aider`, Tree-sitter + PageRank dans un budget fixe, ~1 000 tokens par défaut ; *source : Aider*). Utiliser ces sorties pour bâtir l'étape 1 (carte) et affiner l'étape 2 (priorités + nœuds orphelins pour le code mort).
- **Ce qui ne change pas** : les outils de graphe **accélèrent l'orientation** mais ne remplacent pas la lecture ligne par ligne des fichiers **P1** (logique métier, calculs, contrôles d'accès) ni le bilan de couverture final. Le rapport précise en une ligne si Graphify a été utilisé ou non *(cf. B-dr-spook-outils-optionnels)*.

## Ce que j'ai testé moi-même

- **Date** : 2026-12-18 sur le dépôt open source `fastapi/full-stack-fastapi-template` (cloné en `--depth 1`).
- **Mesure brute (Étape 1)** : `git ls-files` retourne **254 fichiers** (`frontend/`: 119, `backend/`: 57, racine: 21, `.github/`: 21, `packages/`: 11, etc.), dont **152 fichiers de code** (`.py`, `.ts`, `.tsx`, `.js`, `.jsx`, `.sql`) totalisant **14 102 lignes**.
- **Priorisation automatique par mots-clés (Étape 2)** : un filtre simple (`auth/token/secret/billing`, écritures DB `session.add/commit`, routes `@router`) isole **76 fichiers** (9 471 lignes). En classant par score décroissant :
  - **Ce qui marche** : les 7 fichiers backend critiques (`routes/users.py`, `routes/items.py`, `routes/private.py`, `models.py`, `crud.py`, `core/db.py`, `routes/login.py`) remontent immédiatement en tête et ne pèsent que **733 lignes** (5,2 % du code total) pour un premier lot P1 complet.
  - **Piège observé** : `frontend/src/routeTree.gen.ts` (235 lignes) et `frontend/src/client/client/client.gen.ts` (161 lignes) remontent aussi en score élevé (6/8) — d'où l'obligation d'exclure explicitement `*.gen.*` dès l'étape 1 avant de prioriser.

## Doutes et limites

- **Graphify non exécuté sur ce dépôt dans cette session** : son comportement est tiré de sa fiche `SKILL.md` locale et de ses métadonnées PyPI (`graphifyy 0.9.131`), pas d'un chronométrage sur un dépôt de 500 fichiers.
- **Détection par mots-clés** : un projet utilisant un ORM ou routeur atypique peut manquer les motifs courants ; l'étape 1 (lecture des manifestes et points d'entrée, T-05) doit toujours précéder le filtrage par mots-clés.
- **Coût des sous-agents** : lancer trop de sous-agents sur de petits dépôts (< 50 fichiers) coûte plus de jetons qu'une lecture directe en 2–3 lots.

## Droits

Reformulé à partir des documentations et articles officiels cités (citations courtes uniquement), complété par mesure directe sur le dépôt public `fastapi/full-stack-fastapi-template`.
