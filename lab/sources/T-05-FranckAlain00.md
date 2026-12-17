# Reconnaître la stack d'un projet inconnu en quelques secondes

- **Tâche** : T-05 | fait
- **Auteur** : FranckAlain00
- **Date** : 2026-12-17
- **Type** : doc officielle + test perso
- **Référence** : pages consultées le 2026-12-17.
  - Outils de détection existants :
    - https://raw.githubusercontent.com/github-linguist/linguist/main/docs/how-linguist-works.md
    - https://raw.githubusercontent.com/vercel/vercel/main/packages/frameworks/src/frameworks.ts
    - https://buildpacks.io/docs/for-platform-operators/concepts/lifecycle/detect/
  - Manifestes :
    - https://docs.npmjs.com/cli/v11/configuring-npm/package-json/
    - https://getcomposer.org/doc/01-basic-usage.md
    - https://packaging.python.org/en/latest/guides/writing-pyproject-toml/
    - https://go.dev/ref/mod
    - https://doc.rust-lang.org/cargo/reference/manifest.html
    - https://maven.apache.org/guides/introduction/introduction-to-the-pom.html
    - https://docs.gradle.org/current/userguide/build_file_basics.html
    - https://guides.rubygems.org/gemfile/
    - https://learn.microsoft.com/en-us/dotnet/core/project-sdk/overview
    - https://vite.dev/guide/
  - Base, services et conteneurs :
    - https://www.prisma.io/docs/orm/v7/prisma-schema/overview
    - https://alembic.sqlalchemy.org/en/latest/tutorial.html
    - https://docs.docker.com/compose/intro/compose-application-model/
    - https://docs.docker.com/reference/dockerfile/
  - Points d'entrée :
    - https://expressjs.com/en/guide/routing/
    - https://nextjs.org/docs/app/getting-started/project-structure
    - https://docs.djangoproject.com/en/6.1/topics/http/urls/
    - https://docs.djangoproject.com/en/6.1/ref/django-admin/
    - https://docs.djangoproject.com/en/6.1/howto/custom-management-commands/
    - https://laravel.com/php/docs/routing
    - https://laravel.com/php/docs/scheduling
    - https://guides.rubyonrails.org/routing.html
    - https://fastapi.tiangolo.com/tutorial/bigger-applications/
    - https://docs.spring.io/spring-framework/reference/web/webmvc/mvc-controller/ann-requestmapping.html
    - https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows
  - Projets publics testés (version exacte) :
    - https://github.com/wagtail/bakerydemo/tree/b9db42707b62473786a4583d491ecb36aa327972
    - https://github.com/vercel/commerce/tree/f7521d57d29f0eb3d23c1399cf9bb299d61fcd21
    - https://github.com/fastapi/full-stack-fastapi-template/tree/a79cf1cd4c4b3884b24a9361844726736ae423fb
    - https://github.com/laravel/laravel/tree/238e7861b16b8ee97a20488fc239e4c614e2793e
    - https://github.com/gothinkster/node-express-realworld-example-app/tree/30b68e1e881462b2f4164ea09ab4c4f5699c7b0b
    - https://github.com/gothinkster/golang-gin-realworld-example-app/tree/de2be2ab883217c609a22b3872f200d9fad9cfb9
    - https://github.com/spring-projects/spring-petclinic/tree/3be767b4d6ebde5e331302c546d31a3e6884737c
    - https://github.com/lobsters/lobsters/tree/4c728681c72985b2c4f098546e601e1bedc398e1
    - https://github.com/BurntSushi/ripgrep/tree/3e85c6c148fdce38a99ceeb9d2780dc7b03b4a4f
    - https://github.com/dotnet-architecture/eShopOnWeb/tree/4da8212117e87d808d4bbc7da6286fd2147ce606

## Ce qu'il faut retenir

### 1. Deux idées à reprendre des outils existants

- **Écarter le bruit d'abord.** Linguist exclut les binaires, le code tiers (*vendored*), le code généré et la documentation avant de mesurer les langages. *(source : how-linguist-works)*
- **Le nom du fichier ne suffit pas, il faut lire les dépendances.** Vercel reconnaît la plupart des frameworks par un **paquet** du manifeste (`next`, `astro`, `@angular/cli`…), et quelques-uns par un **fichier**, parfois complété par son **contenu** (`vite.config.ts` contenant `@react-router/dev/vite`). *(source : frameworks.ts)*
- **La détection est une étape à part, la toute première.** Les Cloud Native Buildpacks commencent par une phase « detect » qui choisit les outils à utiliser ensuite. *(source : buildpacks.io)* DeepAudit fait pareil : la stack d'abord, les contrôles adaptés après.

### 2. La méthode, en 5 étapes

1. Lister les fichiers suivis avec `git ls-files` (cela écarte d'office `node_modules`, `vendor`, etc. s'ils sont ignorés). Sans Git, lister les fichiers en excluant ces dossiers.
2. Repérer **tous** les manifestes, à toutes les profondeurs, pas seulement à la racine.
3. Lire les dépendances de chaque manifeste : ce sont elles qui nomment le framework et la base.
4. Chercher les points d'entrée du framework trouvé (tableau 4).
5. Annoncer le résultat **avec sa preuve** : « Django (`requirements/base.txt`), PostgreSQL (`requirements/production.txt`) ». Si rien ne correspond, le dire et demander.

### 3. Fichiers repères

| # | Fichier | Ce qu'il révèle | À lire dedans |
|---|---|---|---|
| 1 | `package.json` | JavaScript / TypeScript | `dependencies`, `devDependencies`, `scripts`, `main`, `workspaces` |
| 2 | `composer.json` | PHP | `require` : `laravel/framework`, `symfony/…` |
| 3 | `pyproject.toml` | Python | table `[project]`, ses dépendances |
| 4 | `requirements*.txt`, `requirements/*.txt` | Python | une dépendance par ligne |
| 5 | `manage.py` | Django (créé dans chaque projet Django) | le module de réglages |
| 6 | `artisan` | Laravel | confirmer avec `composer.json` |
| 7 | `next.config.*` | Next.js | confirmer avec le paquet `next` |
| 8 | `vite.config.*` | outil de build front, **pas un framework** *(source : vite.dev)* | les plugins (React, Vue, Laravel…) |
| 9 | `go.mod` | module Go | `module`, `go`, `require` |
| 10 | `Cargo.toml` | Rust | `[dependencies]` |
| 11 | `pom.xml` | Java avec Maven | `<dependencies>` (Spring Boot ?) |
| 12 | `build.gradle`, `build.gradle.kts` | Java ou Kotlin avec Gradle | `plugins`, `dependencies` |
| 13 | `Gemfile` | Ruby | gem `rails` ? `Gemfile.lock` donne les versions exactes |
| 14 | `*.csproj` | projet C# (.NET) | fichier XML : l'attribut `Sdk` de `<Project>` (`Microsoft.NET.Sdk.Web` = web) |
| 15 | `compose.yaml` / `.yml`, `docker-compose.yml` | services autour de l'application | les images : `postgres`, `redis`… |
| 16 | `Dockerfile` | langage et version d'exécution | `FROM`, `CMD`, `ENTRYPOINT` |
| 17 | `schema.prisma` | ORM Prisma **et type de base** | `datasource db { provider = … }` |
| 18 | `alembic.ini` | migrations SQLAlchemy | le dossier des migrations |

**La base de données**, du plus fiable au moins fiable : `provider` de Prisma ou réglages du framework ; pilote dans les dépendances (`psycopg` = PostgreSQL, `mysql2` = MySQL, `mongoose` = MongoDB) ; image dans le fichier Compose ; schéma d'URL dans `.env.example`.

### 4. Trouver les points d'entrée

| Framework | Routes web | Autres entrées à ne pas oublier | Commande qui liste tout (exécute le projet, accord requis) |
|---|---|---|---|
| **Express** | `app.get/post/…`, `app.all`, `express.Router()`, montés par `app.use` | fichier `main` ou script `start` | — |
| **Next.js** (App Router) | `app/**/page.*` (pages) et `app/**/route.*` (API) | `proxy.ts`, `instrumentation.ts` | — |
| **Django** | module désigné par `ROOT_URLCONF`, variable `urlpatterns`, puis les `include()` | commandes de `<app>/management/commands/` | — |
| **Laravel** | `routes/*.php`, chargés selon `bootstrap/app.php` | tâches planifiées : `routes/console.php` ou `withSchedule` dans `bootstrap/app.php` | `php artisan route:list` |
| **Rails** | `config/routes.rb` | — | `bin/rails routes` |
| **FastAPI** | `@app.get`, `APIRouter`, reliés par `include_router` | — | — |
| **Spring** | `@RequestMapping`, `@GetMapping`, etc. | — | — |

**Toujours chercher aussi les entrées invisibles** : `crontab`, planificateur du framework, `.github/workflows/` (événements `schedule` et `repository_dispatch`), webhooks, files d'attente, scripts de `package.json`. Une route appelée seulement par là est **vivante** : c'est le premier faux positif du code mort (voir T-03 et T-17).

### 5. Projets mixtes

- **Un manifeste = un composant.** Regrouper par dossier (`backend/`, `frontend/`), puis auditer chaque composant avec ses propres règles.
- **Un `package.json` ne fait pas un projet JavaScript** : Django et Laravel en ont souvent un, pour les styles ou le build. Le composant principal est celui qui porte les routes serveur.
- Un `package.json` à la racine avec `workspaces` annonce un monorepo : lire ceux des sous-dossiers.
- Le contrat entre front et back est l'endroit à vérifier en premier (voir T-21).

## Ce que j'ai testé moi-même

Le 2026-12-17, sous Windows 10 avec Python 3.14. Script d'environ 25 lignes (`git ls-files`, noms de fichiers, lecture des dépendances), lancé en **lecture seule** sur 10 dépôts publics.

**Les 5 frameworks visés :**

| Projet (commit) | Fichiers | Détecté | Juste ? |
|---|---|---|---|
| wagtail/bakerydemo (`b9db427`) | 262 | Django, Wagtail, PostgreSQL, Docker, Compose, JS | ✅ |
| vercel/commerce (`f7521d5`) | 78 | Next.js, React | ✅ |
| fastapi/full-stack-fastapi-template (`a79cf1c`) | 254 | `backend/` : FastAPI, SQLModel, PostgreSQL, Alembic ; `frontend/` : React, Vite ; Compose | ✅ 5 manifestes, mixte |
| laravel/laravel (`238e786`) | 66 | Laravel, PHP, Vite | ✅ |
| gothinkster/node-express-realworld-example-app (`30b68e1`) | 67 | Express, Prisma, Docker | ✅ |

**5 autres langages :**

| Projet (commit) | Fichiers | Détecté | Juste ? |
|---|---|---|---|
| spring-projects/spring-petclinic (`3be767b`) | 134 | Java, Maven **et** Gradle, Compose | ⚠️ langage oui, Spring non nommé |
| lobsters/lobsters (`4c72868`) | 857 | Ruby, Compose, un `package.json` secondaire | ⚠️ langage oui, Rails non nommé |
| gothinkster/golang-gin-realworld-example-app (`de2be2a`) | 41 | Go | ⚠️ langage oui ; Gin, GORM et SQLite sont dans `go.mod`, mais le script ne le lisait pas |
| BurntSushi/ripgrep (`3e85c6c`) | 231 | Rust, plusieurs `Cargo.toml` | ✅ |
| dotnet-architecture/eShopOnWeb (`4da8212`) | 459 | .NET, plusieurs `.csproj`, Docker, Compose | ✅ |

Ce que l'essai a appris :
- **Spring, Rails et Gin n'ont pas été nommés** parce que le script lisait seulement les dépendances JS, PHP et Python. Voir le manifeste donne le langage ; **il faut lire dedans pour avoir le framework**.
- Un projet peut avoir **deux outils de build** (petclinic : Maven et Gradle). Les signaler tous les deux, sans en choisir un en silence.
- Pour **bakerydemo**, le `requirements.txt` de la racine n'a révélé aucun framework : Django n'apparaît que dans `requirements/base.txt`. Ne lire que la racine ferait rater la stack.
- Pour le projet **FastAPI**, la racine contient un `pyproject.toml` et un `package.json` sans framework reconnu. Les vrais composants sont un niveau plus bas.

## Doutes et limites

- Essai sur 10 projets connus et bien rangés. Non testé : un projet sans manifeste (PHP ou HTML « à l'ancienne »).
- Un framework présent dans les dépendances peut être inutilisé : confirmer par un point d'entrée.
- Le tableau des points d'entrée suit les conventions ; un projet peut s'en écarter.
- Les recherches documentaires et les essais ont été faits avec un assistant IA et résumés. Les citations doivent être relues sur la page avant toute reprise mot pour mot.

## Droits

Reformulé, citations courtes seulement. Aucun code des projets testés n'est copié.
