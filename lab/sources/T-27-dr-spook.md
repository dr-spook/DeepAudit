# Prêt à livrer : vérifier qu'un projet s'installe et tourne chez quelqu'un d'autre

- **Tâche** : T-27 | fait
- **Auteur** : dr-spook
- **Date** : 2026-12-17
- **Type** : doc officielle + test perso
- **Référence** : pages consultées les 2026-12-16 et 17.
  - Twelve-Factor App :
    - https://12factor.net/ (texte de 2017)
    - https://12factor.net/logs
    - https://www.12factor.net/blog/open-source-announcement (passage en open source le 12/11/2024, pas encore de version révisée publiée)
  - Checklists des frameworks :
    - https://docs.djangoproject.com/en/stable/howto/deployment/checklist/
    - https://docs.djangoproject.com/en/stable/ref/django-admin/
    - https://laravel.com/docs/deployment
    - https://laravel.com/docs/configuration
    - https://laravel.com/docs/migrations
    - https://laravel.com/docs/seeding
    - https://guides.rubyonrails.org/security.html
    - https://guides.rubyonrails.org/active_record_migrations.html
    - https://nextjs.org/docs/app/guides/production-checklist
    - https://docs.spring.io/spring-boot/reference/actuator/endpoints.html
    - https://flask.palletsprojects.com/en/stable/deploying/
  - Versions des outils :
    - https://docs.npmjs.com/cli/v11/configuring-npm/package-json#engines
    - https://github.com/nvm-sh/nvm#nvmrc
    - https://mise.jdx.dev/configuration.html
    - https://docs.astral.sh/uv/concepts/python-versions/
    - https://packaging.python.org/en/latest/guides/writing-pyproject-toml/
    - https://go.dev/ref/mod
    - https://rust-lang.github.io/rustup/overrides.html
    - https://getcomposer.org/doc/06-config.md#platform
    - https://docs.docker.com/build/building/best-practices/
    - https://containers.dev/implementors/json_reference/
  - Variables d'environnement :
    - https://github.com/dotenv-linter/dotenv-linter
    - https://github.com/af/envalid
    - https://github.com/motdotla/dotenv
    - https://nodejs.org/api/cli.html#--env-filefile
  - Migrations : https://www.prisma.io/docs/orm/reference/prisma-cli-reference et https://alembic.sqlalchemy.org/en/latest/autogenerate.html
  - Logs et sauvegardes : https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html et https://www.postgresql.org/docs/current/backup.html
  - Installation propre : https://docs.npmjs.com/cli/v11/commands/npm-ci et https://pip.pypa.io/en/stable/topics/repeatable-installs/
  - Scripts d'installation npm : https://docs.npmjs.com/cli/v11/commands/npm-approve-scripts/
  - Node.js, dépréciation DEP0030 (`SlowBuffer`) : https://nodejs.org/api/deprecations.html#DEP0030
  - Études :
    - Pimentel et al., MSR 2019 : https://leomurta.github.io/papers/pimentel2019a.pdf
    - Sulír et Porubän, PLATEAU 2016 : https://arxiv.org/abs/1712.01024
    - Henkel et al., ICSE 2021 : https://arxiv.org/abs/2103.02591
    - Solarin 2026 (préprint) : https://arxiv.org/abs/2602.17678
    - Gao et al. (préprint) : https://arxiv.org/abs/2312.03250
  - Projet testé : https://github.com/gothinkster/node-express-realworld-example-app (commit `30b68e1` du 2024-01-04)

## Ce qu'il faut retenir

### 1. Pourquoi c'est un vrai sujet

- Plus de 38 % de 7 200 projets Java sur GitHub ne se construisent pas, surtout à cause des dépendances *(Sulír et Porubän 2016)*.
- Plus d'un quart des Dockerfiles de GitHub ne se construisent pas *(Henkel et al., ICSE 2021)*.
- Sur 2 000 dépôts avec Dockerfile, 56 % produisent une image *(Solarin 2026, préprint)*.
- Seulement 24 % de 1,4 million de notebooks Jupyter s'exécutent sans erreur *(Pimentel et al. 2019)*.
- Les instructions d'installation des README **dérivent avec le temps** *(Gao et al., préprint)*.

Mon essai le confirme : **un projet de référence de 3 800 ★, qui marchait en janvier 2024, ne démarre plus en suivant son README en décembre 2026, sans qu'une seule ligne ait changé.**

### 2. La checklist de livraison (une page)

| # | Point | Ce que DeepAudit vérifie en **lisant** le dépôt | Comment le **tester pour de vrai** (avec accord, voir T-31) | Gravité si absent |
|---|---|---|---|---|
| 1 | **README d'installation exact** | Étapes dans le bon ordre, du clone au démarrage ; chaque commande citée existe (script de `package.json`, cible make, commande du framework) ; les prérequis sont nommés (base, cache, services externes) | Suivre le README **à la lettre** dans un conteneur vierge et noter chaque blocage | majeure |
| 2 | **Versions des outils figées** | `engines` + `.nvmrc` / `.node-version`, `requires-python` + `.python-version`, `go` dans go.mod, `rust-toolchain.toml`, `config.platform` (composer), `.tool-versions` ; image Docker avec une **version précise**, pas `lts` ni `latest` | Installer avec la version **actuelle** puis avec la version déclarée : si seule la seconde marche, l'absence de version est un bug | majeure |
| 3 | **Dépendances installables à l'identique** | Lockfile présent et versionné ; voir T-24 (paquets inexistants, vulnérables) | `npm ci` (échoue si le lockfile ne correspond pas), `pip install -r` avec versions figées, `composer install` | majeure |
| 4 | **Variables d'environnement documentées** | Lister toutes les variables lues par le code (`process.env.X`, `os.environ`, `os.getenv`, `env('X')`, `ENV[...]`) et les comparer à `.env.example` ; **chercher les valeurs de repli sur les secrets** (`X \|\| 'valeur'`, `getenv('X', 'valeur')`) | Démarrer avec seulement les variables documentées : l'appli doit **refuser de démarrer** s'il en manque une (envalid, pydantic-settings, `dotenv-linter diff`) | **critique** si un secret a une valeur de repli, sinon majeure |
| 5 | **Services externes nommés** | Base, cache, SMTP et stockage désignés par une variable (Twelve-Factor IV) ; moteur et version indiqués (fournisseur dans le schéma ORM, docker-compose) | Lancer le service avec la version indiquée dans un conteneur | majeure |
| 6 | **Migrations à jour et rejouables** | Dossier de migrations présent ; pas de schéma modifié sans migration | Django `makemigrations --check`, Prisma `migrate status` / `migrate diff --exit-code`, Rails `db:migrate:status`, Laravel `migrate:status`, Alembic `check`, sur une base **vierge** | majeure |
| 7 | **Données initiales** | Commande de seed documentée ; le seed ne crée pas de compte admin avec un mot de passe connu ; données de démo séparées des données de production | Lancer le seed deux fois (il doit être idempotent selon Rails) | mineure, critique si un compte admin est connu |
| 8 | **Build séparé du démarrage** | Script de build distinct (Twelve-Factor V) ; la commande de production lance le **résultat du build**, pas le mode développement | Lancer la commande de production sur un **clone neuf** | majeure |
| 9 | **Mode debug désactivé en production** | Django `DEBUG=False` + `ALLOWED_HOSTS`, Laravel `APP_DEBUG=false`, Flask sans serveur de développement, Node `NODE_ENV=production` sans `--inspect` ; erreurs 500 sans message interne | Django `check --deploy`, Laravel `php artisan about` ; provoquer une erreur et lire la réponse | **critique** si le debug ou l'inspecteur est exposé |
| 10 | **Logs** | Écrits sur la sortie standard (Twelve-Factor XI) ; aucun mot de passe, jeton, chaîne de connexion ni donnée de carte dans les logs (OWASP) | Déclencher une connexion et une erreur, puis lire les logs | majeure si des secrets sont loggés |
| 11 | **Sauvegardes** | Procédure documentée (`pg_dump`, copie de fichiers, archivage WAL) ; emplacement des fichiers envoyés par les utilisateurs | Sauvegarder **puis restaurer** dans une base vierge (⚠️ la doc PostgreSQL ne décrit pas de test de restauration) | majeure pour une appli en production |
| 12 | **Preuve automatique** | Une CI existe et est **vivante** (badge vers un service actif, dernier run récent) ; Dockerfile et devcontainer cohérents avec le README | Lire le dernier run de CI ; construire le Dockerfile | mineure (mais sans CI, tout le reste n'est prouvé par rien) |

**Contrôles automatiques à lancer quand ils existent** : Django `manage.py check --deploy`, Laravel `php artisan about`, Next.js `next build && next start`, Spring Boot Actuator (`/actuator/health` seulement exposé par défaut), Prisma `migrate status`.

### 3. Ce que la lecture seule ne suffit pas à voir

Mon essai montre qu'**un blocage n'était visible qu'en exécutant** : le plantage avec la Node actuelle, dû à `SlowBuffer`, une API retirée de Node et utilisée par une sous-dépendance.

La lecture permet de **prédire le risque** : l'absence de version déclarée est visible en lisant. Mais seule l'exécution **prouve** l'échec et en donne la cause. DeepAudit doit donc :
1. tout ce qui se lit, le signaler sans rien exécuter ;
2. **proposer** l'essai d'installation dans un conteneur jetable, avec l'accord de l'utilisateur, et en dire le coût (téléchargements, temps, exécution du code du projet).

## Ce que j'ai testé moi-même

Le 2026-12-17, sous Windows 11 avec Docker (Rancher Desktop, moteur 29.9.2). Tout s'est déroulé **dans des conteneurs jetables, supprimés à la fin**.

**Projet** : `gothinkster/node-express-realworld-example-app`, une API Node / Express / Prisma de référence (3 800 ★), dernier commit le 2024-01-04. Je l'ai choisi parce que son README est court et qu'il ressemble à l'exemple du besoin `B-dr-spook-pret-a-livrer`.

**Méthode** : suivre **uniquement** le README, dans un conteneur `node:lts` neuf (ce que choisirait un nouveau venu, puisqu'aucune version n'est indiquée), puis corriger chaque blocage comme le ferait un nouveau venu.

| Étape du README | Résultat avec `node:lts` (Node 26.15, npm 11.21) | Durée |
|---|---|---|
| `npm install` | ✅ code 0, avec un **avertissement `allowScripts`** sur 6 paquets dont les scripts d'installation ne sont pas approuvés (Prisma, nx, esbuild, swc). En npm 11.21, ce n'est **qu'un avertissement** : les scripts s'exécutent quand même (vérifié, voir plus bas). Le blocage par défaut est annoncé pour une version future. Signale aussi 79 vulnérabilités, dont 3 critiques | 125 s |
| Créer `.env` avec `DATABASE_URL=`, `JWT_SECRET=` (vides, comme dans le README) | — | — |
| `npx prisma generate` | ✅ Prisma télécharge ses moteurs à la demande | quelques s |
| `npx prisma migrate deploy` | ❌ **Blocage 1** : `DATABASE_URL` vide. Le README ne dit **ni quel moteur de base installer, ni le format de l'URL**. Il faut lire `src/prisma/schema.prisma` pour découvrir que c'est PostgreSQL | — |
| (correction) PostgreSQL 16 en conteneur + URL remplie | ✅ 4 migrations appliquées | — |
| `npx nx serve api` | ❌ **Blocage 2** : plantage `TypeError` dans `buffer-equal-constant-time` (chaîne `jsonwebtoken` → `jwa` → `buffer-equal-constant-time`), qui utilise `SlowBuffer`. Cette API est dépréciée depuis Node 24 et **retirée depuis Node 25.0.0** (DEP0030). **Aucune version de Node n'est déclarée** : ni `engines`, ni `.nvmrc`. Le seul indice est `@types/node` en version 18 | — |
| (correction) nouveau conteneur `node:20` + `npm ci` | ✅ `npm ci` en 120 s, migrations OK, le serveur démarre, `GET /api/tags` → HTTP 200 | — |
| `npx prisma db seed` | ✅ Données factices (mots latins) | — |
| Section « Deploy » : `npm ci && npx prisma migrate deploy && node dist/api/main.js`, sur un clone neuf | ❌ **Blocage 3** : `dist/` n'existe pas. **Il manque l'étape de build** (`npx nx build api`). Avec le build ajouté, le serveur démarre | — |

**Ce que la lecture du dépôt montre en plus** (contrôles « en lisant ») :

| Point de la checklist | Constat |
|---|---|
| 2. Versions | Ni `engines` ni `.nvmrc`. Le `Dockerfile`, **non mentionné dans le README**, part de `node:lts-alpine` : une étiquette mobile qui désignait Node 20 en 2024 et désigne Node 26 aujourd'hui. **Le Dockerfile est donc cassé lui aussi**, sans qu'une seule ligne ait changé |
| 4. Variables | 3 variables lues dans le code (`JWT_SECRET`, `NODE_ENV`, `PORT`). Pas de `.env.example` (`.env` est bien ignoré par git). **`PORT` n'est pas documenté** |
| 4. Secret de repli | 🔴 **`process.env.JWT_SECRET \|\| 'superSecret'`**, à 3 endroits. Avec le `.env` du README (`JWT_SECRET=` vide), la chaîne vide compte comme « faux », donc **le serveur utilise en silence le secret `superSecret`, public dans le dépôt**. N'importe qui peut fabriquer un jeton valide. C'est le défaut D11 de T-11 combiné au motif `\|\|` de T-02 |
| 8. Build et démarrage | La commande « Run the project » (`nx serve api`) lance la configuration de **développement**, avec un **débogueur ouvert sur le port 9229**, alors que le README demande `NODE_ENV=production` |
| 9. Debug | Le gestionnaire d'erreurs renvoie `err.message` en HTTP 500 : le message interne est exposé au client |
| 10. Logs | Un seul `console.*` dans le code ; pas de bibliothèque de logs |
| 11. Sauvegardes | Rien n'est documenté |
| 12. CI | Pas de dossier `.github`. Le badge du README pointe vers **travis-ci.org**, un service qui a fermé son offre gratuite : la preuve affichée est périmée |

**Bilan de l'essai** : 3 blocages en suivant le README, et 7 manques ou défauts trouvés en lisant, dont **1 critique** (le secret de repli). La lecture seule aurait **prédit** le blocage 2 (aucune version déclarée), mais pas sa cause exacte. Le blocage 1 et le blocage 3 se voyaient en lisant.

## Doutes et limites

- Je n'ai fait **qu'un essai réel**, sur un projet Node. Les commandes des autres frameworks (Django, Laravel, Rails, Spring, Flask) viennent de leur doc officielle et n'ont pas été lancées ici.
- Le blocage avec Node 26 dépend de la date : c'est justement ce qui montre l'importance de figer les versions, mais le résultat exact changera avec les prochaines versions de Node.
- **Correction après relecture** : dans la première version de cette fiche, j'avais écrit que npm 11.21 **bloquait** les scripts d'installation non approuvés. C'est faux. La doc de `npm approve-scripts` indique que `allowScripts` est encore **consultatif**, et je l'ai vérifié : avec un paquet témoin dont le `postinstall` écrit un fichier, le fichier est bien créé malgré l'avertissement. Le blocage par défaut est annoncé pour une version future de npm. À ce moment-là, beaucoup d'anciens projets (Prisma, esbuild, swc…) risquent de casser à l'installation. Leçon pour DeepAudit : **un avertissement d'outil ne prouve pas un comportement, il faut le tester**.
- `node:lts` désigne Node 26 depuis son passage en LTS active, le 28 octobre 2026.
- Non lus sur une source officielle : le guide de configuration Rails, les profils Spring Boot, le mode debug de FastAPI, `NODE_ENV=production` côté Node, et la doc de `.node-version` ⚠️.
- La doc PostgreSQL décrit les sauvegardes, mais je n'y ai **pas trouvé de consigne de test de restauration**. Le conseil « sauvegarder puis restaurer » est une bonne pratique, pas une citation.
- Twelve-Factor est un texte de 2017. Sa révision communautaire, lancée en 2024, n'a pas encore produit de nouvelle version.
- Je n'ai pas exploité la faille `superSecret` sur une instance publique. Je l'ai seulement constatée dans le code et dans le comportement du `.env` du README. Le dépôt n'a plus de commit depuis 2024 ; un signalement aux mainteneurs serait possible.
- Les recherches documentaires ont été faites avec un assistant IA et résumées. Les citations doivent être relues sur la page avant toute reprise mot pour mot.

## Droits

Reformulé, citations courtes seulement. Le projet testé n'a pas de fichier LICENSE (son `package.json` indique MIT) : je n'en ai copié aucun code, seulement des noms de fichiers et une ligne citée pour décrire le défaut. Les conteneurs de l'essai ont été supprimés.
