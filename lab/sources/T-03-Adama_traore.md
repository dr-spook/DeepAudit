# Détecter le code mort, par écosystème

- **Tâche** : T-03 | fait
- **Auteur** : Adama_traore
- **Date** : 2026-12-18
- **Type** : doc officielle + test perso
- **Référence** : pages consultées le 2026-12-18.
  - Python (`vulture`) :
    - https://github.com/jendrikseipp/vulture
    - https://raw.githubusercontent.com/jendrikseipp/vulture/main/README.md
    - https://docs.python.org/3/library/http.server.html
  - JavaScript / TypeScript (`knip`, et obsolescence de `ts-prune`) :
    - https://knip.dev/overview/getting-started
    - https://knip.dev/reference/cli
    - https://knip.dev/guides/handling-issues
    - https://knip.dev/explanations/entry-files
    - https://knip.dev/explanations/plugins
    - https://raw.githubusercontent.com/webpro-nl/knip/main/packages/knip/README.md
    - https://raw.githubusercontent.com/nadeesha/ts-prune/master/README.md
  - PHP (`psalm`, `shipmonk/dead-code-detector`, `phpmd`) :
    - https://psalm.dev/docs/running_psalm/configuration/
    - https://raw.githubusercontent.com/shipmonk-rnd/dead-code-detector/master/README.md
    - https://phpmd.org/rules/unusedcode.html
  - Go (`deadcode`) :
    - https://go.dev/blog/deadcode
  - Java (`PMD`, `SpotBugs`) :
    - https://docs.pmd-code.org/latest/pmd_rules_java_bestpractices.html
    - https://spotbugs.readthedocs.io/en/latest/bugDescriptions.html
  - Rust (`rustc dead_code`, `cargo-machete`) :
    - https://doc.rust-lang.org/rustc/lints/listing/warn-by-default.html
    - https://raw.githubusercontent.com/bnjbvr/cargo-machete/main/README.md
  - Routage par framework (pour les routes orphelines) :
    - https://docs.djangoproject.com/en/6.1/topics/http/urls/
    - https://laravel.com/php/docs/routing
    - https://expressjs.com/en/guide/routing/
    - https://nextjs.org/docs/app/getting-started/project-structure

## Ce qu'il faut retenir

### 1. Tableau comparatif par écosystème (6 écosystèmes)

| Écosystème | Outil | Commande | Ce qu'il trouve | Faux positifs typiques |
|---|---|---|---|---|
| **Python** | **Vulture** *(source : Vulture README)* | `vulture src/ tests/ --min-confidence 60` (ou `python3 -m vulture ...`) | Fonctions, classes, méthodes, attributs, variables, imports inutilisés ; code inatteignable (`V201`, après `return`/condition morte). Score de confiance : 100 % (arguments, code inatteignable), 90 % (imports), 60 % (fonctions, classes, attributs, variables). | Analyse AST sans résolution de portée : méthodes appelées par le framework (`do_GET`, `log_message`), décorateurs (`@app.route`), attributs lus en C (`conn.row_factory`), appels par nom (`getattr`). À `--min-confidence 80+`, les faux positifs baissent mais les vraies fonctions mortes (60 %) disparaissent aussi. |
| **JS / TS** | **Knip** *(remplace `ts-prune`, moins complet ; source : Knip docs)* | `npx knip` (tout le graphe) ou `npx knip --production` (sans tests/dev) | Fichiers orphelins, exports/types/membres inutilisés, dépendances `package.json` inutilisées ou manquantes, cycles. S'appuie sur ses plugins (Next.js, Vite, etc.) pour trouver les points d'entrée. | Fichiers d'entrée personnalisés absents de `entry` (ex. serveur Express custom à côté de Next.js), imports dynamiques par chaîne, ou exports de bibliothèque sans `main`/`exports` dans `package.json` (tous marqués inutilisés en `--production`). |
| **PHP** | **ShipMonk Dead Code Detector** (extension PHPStan) ou **Psalm** / **PHPMD** *(source : ShipMonk README, Psalm docs, PHPMD)* | `vendor/bin/phpstan` (avec `rules.neon`) · `vendor/bin/psalm --find-dead-code` · `vendor/bin/phpmd src/ text unusedcode` | ShipMonk/Psalm : méthodes, constantes, cas d'enum, propriétés jamais lues/écrites, cycles morts, code mort transitif (sur `src/` + `tests/`). PHPMD : champs/méthodes privés, variables locales, paramètres formels inutilisés. | Appels dynamiques (`'action' . ucfirst($p)` + `method_exists`, `call_user_func`), méthodes magiques (`__call`), conteneurs DI / contrôleurs / commandes Symfony ou Laravel si le *usage provider* du framework manque. |
| **Go** | **deadcode** *(outil officiel Go ; source : go.dev/blog/deadcode)* | `deadcode ./...` ou `deadcode -test ./...` | Fonctions et méthodes **inatteignables** depuis `main()` et `init()` grâce à une analyse globale de graphe d'appels (*Rapid Type Analysis* — RTA). | En bibliothèques pures sans `main`, les API publiques non appelées par les tests apparaissent mortes sans `-test`. L'outil reste conservateur sur `reflect` et les conversions d'interfaces (risque de faux négatifs plus que de faux positifs). |
| **Java** | **PMD** + **SpotBugs** *(source : PMD Java Best Practices, SpotBugs docs)* | `pmd check -d src -R category/java/bestpractices.xml` · `spotbugs` (sur bytecode) | PMD : `UnusedPrivateField`, `UnusedPrivateMethod`, `UnusedLocalVariable`, `UnusedFormalParameter`, `UnusedAssignment`. SpotBugs : `DLS_DEAD_LOCAL_STORE` (affectation locale jamais relue). | Injection de dépendances / ORM par réflexion (`@Autowired`, `@Inject`, `@Column`, `@Entity`). Depuis PMD 6.50.0, `UnusedPrivateField` ignore par défaut les champs annotés pour limiter ces faux positifs. Les méthodes `public` ne sont volontairement pas vérifiées globalement. |
| **Rust** | **rustc** (`dead_code` intégré) + **cargo-machete** *(source : rustc lints, cargo-machete README)* | `cargo check` (lint `dead_code` actif par défaut) · `cargo machete` | `rustc` : items privés non exportés et jamais référencés (fonctions, structs, champs, enums, imports). `cargo-machete` : dépendances de `Cargo.toml` absentes des `.rs` (sans compiler). | `rustc` : code utilisé uniquement derrière un `#[cfg(...)]` inactif ou via FFI/proc-macro sans `pub`/`#[allow(dead_code)]`. `cargo-machete` (recherche textuelle) : crates utilisés uniquement via `build.rs`, macros procédurales ou ré-exports implicites. |

> **Règle d'outillage** : toujours analyser **code source + tests ensemble** (sauf en `--production` quand on cherche si un module n'est *que* testé et jamais appelé en prod — dans ce cas, croiser les deux résultats).

---

### 2. Méthode à la main (quand aucun outil n'est installé)

Inspirée du principe de recherche de références croisées et des règles de détection de stack (voir T-05) :

1. **Lister uniquement le code du projet** : utiliser `git ls-files` (ou exclure `node_modules/`, `vendor/`, `.venv/`, `dist/`, `build/`, fichiers minifiés).
2. **Isoler les points d'entrée vivants** : `main`, routes HTTP, vues/composants, tâches CLI, `crontab`, files d'attente, webhooks, workflows `.github/workflows/` (`schedule`, `workflow_dispatch`), scripts `package.json` / `Makefile`.
3. **Chercher les définitions puis compter les références** :
   - Repérer les déclarations (`def `, `function `, `export `, `class `, `fn `, `func `, routes) ;
   - Rechercher chaque identifiant exact dans tout le dépôt (`grep -rnw`), en séparant les occurrences dans `tests/` de celles dans le code applicatif.
4. **Contrôler les falsifications avant de conclure** :
   - 0 référence hors déclaration **ne suffit pas** : vérifier si l'identifiant est construit par concaténation (ex. `'action' . ucfirst(...)`, `getattr(obj, f"handle_{name}")`, `handlers[eventType]`), enregistré par décorateur/attribut, ou appelé par réflexion/configuration (YAML, JSON, `.env`, injection de dépendances).
5. **Classer par certitude** (jamais « mort » d'emblée) :
   - **Probablement mort** : 0 référence statique + aucun motif dynamique correspondant dans le fichier/module ;
   - **Uniquement testé** : appelé uniquement dans `tests/`, jamais en production ;
   - **À vérifier (dynamique possible)** : nom générique, méthode d'interface/héritage ou chaîne de caractères proche trouvée ailleurs.

---

### 3. Le cas particulier des routes déclarées mais jamais appelées

Une route HTTP (`GET /api/export-v1`) n'est **presque jamais appelée par son nom de fonction** dans le code : les outils statiques classiques (Vulture, PMD, grep sur le nom de fonction) la ratent ou la marquent à tort comme morte selon le mécanisme du framework :

1. **Recenser toutes les routes déclarées** selon le framework *(sources : docs officielles Django, Laravel, Express, Next.js)* :
   - **Django** : `urls.py` (`path()`, `re_path()`, `include()`).
   - **Laravel** : `routes/web.php`, `routes/api.php`, `routes/console.php` (attention au `Route::resource()` qui crée 7 routes d'un coup).
   - **Express** : `app.get/post/...`, `router.use('/prefix', subRouter)`.
   - **Next.js (routage par fichiers)** : tout fichier `app/**/page.{js,ts,jsx,tsx}` ou `app/**/route.{js,ts}` (App Router) et `pages/**` (Pages Router) **est** une route publique par sa seule présence sur disque.
2. **Croiser chaque route avec les appelants réels** :
   - Appels front (`fetch('/api/...')`, `axios`, `<Link href="...">`, `router.push`, formulaires `<form action="...">`) ;
   - Redirections et liens internes (`url_for`, `route('nom')`, `reverse('nom')`) ;
   - Tests d'intégration / E2E ;
   - **Entrées invisibles** : webhooks externes (Stripe, GitHub), tâches planifiées (`cron` qui `curl` un endpoint), healthchecks Docker/Kubernetes (`/health`, `/metrics`), callbacks OAuth (`/auth/callback`).
3. **Verdict prudent** : une route déclarée sans aucun appelant dans le front, les tests, les configs infra ni les docs d'API externes doit être signalée comme **« route probablement morte (vérifier webhooks / clients externes) »**, avec preuve des fichiers cherchés — jamais supprimée automatiquement.

---

### 4. Faux positifs fréquents à écarter systématiquement

| Type de faux positif | Exemple concret | Comment le reconnaître |
|---|---|---|
| **Appels dynamiques par chaîne** | `'action' . ucfirst($_GET['p'])` + `method_exists()` *(cas `dr-spook-projet-ia`)* ; `getattr(self, "do_" + cmd)` | Chercher `getattr`, `method_exists`, `call_user_func`, `window[...]`, `import()`, `importlib` dans le module appelant. |
| **Méthodes surchargées de framework / stdlib** | `do_GET`, `do_POST`, `log_message(self, format, *args)` dans `http.server.BaseHTTPRequestHandler` *(observé avec Vulture)* | La classe hérite d'une classe mère de framework/stdlib ; le nom ou la signature imposée vient du parent. |
| **Réflexion, annotations et conteneurs DI** | `@Autowired`, `@RequestMapping` (Spring), `@Entity` (JPA), attributs/routes enregistrés par décorateur (`@app.route`, `@celery.task`) | Présence d'annotations/décorateurs ou d'enregistrement automatique de classes (controllers, listeners, migrations). |
| **Attributs lus côté natif / C / sérialisation** | `conn.row_factory = sqlite3.Row` *(observé avec Vulture)* ; champs DTO sérialisés en JSON | L'attribut est écrit sur un objet externe/stdlib ou une structure sérialisée (`dataclass`, `pydantic`, DTO). |
| **Points d'entrée planifiés ou externes** | Jobs `crontab`, `.github/workflows/*.yml` (`schedule`), commandes CLI (`artisan`, `manage.py`), webhooks | Toujours inspecter `.github/`, `Dockerfile`, `docker-compose*`, `Makefile`, `Procfile`, `crontab` et `package.json#scripts`. |

## Ce que j'ai testé moi-même

### Test 1 — Python : `vulture 2.16` sur `lab/cas/Adama_traore-securite/projet/`

- **Date** : 2026-12-18 (environnement virtuel Python 3.14.4).
- **Commande 1 (seuil par défaut 60 %)** : `vulture lab/cas/Adama_traore-securite/projet/` → code de sortie `3` :
  ```text
  lab/cas/Adama_traore-securite/projet/app.py:74: unused method 'do_GET' (60% confidence)
  lab/cas/Adama_traore-securite/projet/app.py:77: unused method 'do_POST' (60% confidence)
  lab/cas/Adama_traore-securite/projet/app.py:89: unused method 'log_message' (60% confidence)
  lab/cas/Adama_traore-securite/projet/app.py:89: unused variable 'args' (100% confidence)
  lab/cas/Adama_traore-securite/projet/app.py:89: unused variable 'format' (100% confidence)
  lab/cas/Adama_traore-securite/projet/auth.py:48: unused function 'compute_export_checksum' (60% confidence)
  lab/cas/Adama_traore-securite/projet/config.py:12: unused variable 'WEBHOOK_SIGNING_SECRET' (60% confidence)
  lab/cas/Adama_traore-securite/projet/config.py:13: unused variable 'STRIPE_PUBLIC_KEY' (60% confidence)
  lab/cas/Adama_traore-securite/projet/db.py:9: unused attribute 'row_factory' (60% confidence)
  lab/cas/Adama_traore-securite/projet/handlers/invoices.py:57: unused function 'legacy_export_csv' (60% confidence)
  ```
- **Ce que ça montre** :
  - Vulture trouve bien la fonction morte plantée `legacy_export_csv` (60 %) et les constantes/helpers non câblés (`WEBHOOK_SIGNING_SECRET`, `STRIPE_PUBLIC_KEY`, `compute_export_checksum`).
  - Mais il génère **6 faux positifs** sur ce petit projet : les méthodes `do_GET`, `do_POST`, `log_message` (appelées dynamiquement par `http.server.BaseHTTPRequestHandler`), les paramètres `format` et `args` imposés par `log_message` (annoncés à **100 %** de confiance), et l'attribut `conn.row_factory` lu en C par `sqlite3`.
- **Commande 2 (seuil relevé à 80 %)** : `vulture lab/cas/Adama_traore-securite/projet/ --min-confidence 80` → code de sortie `3`, ne sort **plus que** `args` et `format` (100 %). **Leçon clé** : monter `--min-confidence` à 80 ou 100 supprime aussi toutes les vraies fonctions mortes (notées 60 % par Vulture).

### Test 2 — JavaScript / Node.js : `knip 6.56.2` sur `lab/cas/Adama_traore-puissance-souscrite/projet/`

- **Date** : 2026-12-18 (Node.js v22.20.0, copie du projet sans `knip.json`).
- **Commande 1 (par défaut)** : `npx knip` → code de sortie `1` :
  ```text
  Unused exports (4)
  getEffectivePowerFromHistory  src/services/billingService.js:42:3
  updateSubscribedPower         src/services/contractService.js:48:3
  updateContractDiscount        src/services/contractService.js:49:3
  updatePlanTariff              src/services/tariffService.js:27:3
  ```
- **Commande 2 (mode production)** : `npx knip --production` → code de sortie `1`, signale **les 5 fichiers de `src/` comme `Unused files (5)`**.
- **Ce que ça montre** :
  - Sans configuration, Knip trace automatiquement le graphe CommonJS (`require`) depuis `tests/billing.test.js` et repère exactement les 4 exports qui ne sont appelés ni par le code ni par les tests (`getEffectivePowerFromHistory` et les 3 fonctions de mise à jour non testées).
  - En `--production`, comme `tests/` est exclu et que `package.json` ne déclare ni `main` ni `exports` ni serveur HTTP en `entry`, **tout `src/` passe à tort en fichiers inutilisés** : il faut donc toujours vérifier les points d'entrée avant d'interpréter `--production`.

## Doutes et limites

- **Outils PHP, Go, Java et Rust non exécutés localement ici** : leurs commandes, comportements et faux positifs proviennent des documentations officielles consultées (non testés sur un conteneur dans cette session).
- **APIs publiques et bibliothèques** : aucun outil statique ne distingue seul une fonction vraiment morte d'une fonction exportée destinée à des consommateurs externes, d'où l'obligation d'identifier d'abord si le projet audité est une **application** ou une **bibliothèque / API publique**.
- **Code mort dans les dépendances ou templates** : Knip vérifie les dépendances `package.json`, mais Vulture, PMD et `deadcode` ne signalent pas les paquets inutilisés dans `requirements.txt` / `pom.xml` (voir T-24). De même, les symboles appelés uniquement depuis des templates HTML (Jinja2, Blade, Twig) peuvent échapper aux analyseurs du langage hôte.

## Droits

Reformulé à partir des documentations officielles et complété par tests locaux directs (citations de sorties d'exécution courtes uniquement).
Licences des outils mentionnés :
- Vulture : MIT (`LICENSE.txt` du dépôt `jendrikseipp/vulture`).
- Knip : ISC (`packages/knip/README.md` du dépôt `webpro-nl/knip`).
- Go `deadcode` : BSD 3-Clause (dépôt `golang.org/x/tools`).
- `cargo-machete`, `ts-prune`, `shipmonk/dead-code-detector`, `psalm` : MIT (dépôts officiels) ; PHPMD : BSD 3-Clause ; PMD : BSD-style ; SpotBugs : LGPL-2.1 ; `rustc` : Apache-2.0 / MIT.
