# Cohérence entre modèles, migrations, base et front : la méthode par framework

- **Tâche** : T-20 | fait
- **Auteur** : dr-spook
- **Date** : 2026-12-17
- **Type** : études + doc officielle + test perso
- **Référence** : pages consultées le 2026-12-17.
  - Études :
    - [Revue] Yang et al., « Managing data constraints in database-backed web applications », ICSE 2020 : https://par.nsf.gov/servlets/purl/10162185
    - [Revue] Qiu, Li et Su, ESEC/FSE 2013, coévolution du schéma et du code : https://www.cs.ucdavis.edu/~su/publications/fse13-db-study.pdf
  - Django :
    - https://docs.djangoproject.com/en/5.2/ref/django-admin/
    - https://docs.djangoproject.com/en/5.2/releases/4.2/
    - https://docs.djangoproject.com/en/5.2/releases/3.1/
    - https://docs.djangoproject.com/en/5.2/ref/models/fields/
  - Alembic : https://alembic.sqlalchemy.org/en/latest/autogenerate.html
  - Prisma :
    - https://www.prisma.io/docs/orm/reference/prisma-cli-reference
    - https://www.prisma.io/docs/orm/prisma-migrate/workflows/development-and-production
    - https://www.prisma.io/docs/guides/upgrade-prisma-orm/v7
  - Laravel :
    - https://laravel.com/docs/12.x/migrations
    - https://github.com/laravel/docs/blob/12.x/eloquent.md
  - Rails :
    - https://guides.rubyonrails.org/active_record_validations.html
    - https://guides.rubyonrails.org/active_record_migrations.html
  - Autres :
    - https://orm.drizzle.team/docs/drizzle-kit-check
    - https://typeorm.io/docs/migrations/generating
    - https://zod.dev/api

## Ce qu'il faut retenir

### 1. Pourquoi c'est un bug silencieux

- Une règle peut exister **dans le code mais pas dans la base**, ou l'inverse. Yang et al. (ICSE 2020, [Revue]) ont étudié 12 applications Rails populaires :
  - **24 % des contraintes écrites dans l'application n'existent pas dans la base** ;
  - **88 champs** sont déclarés uniques dans l'application mais pas dans la base ;
  - **plus de 200 champs** sont interdits à `null` dans l'application mais acceptent `null` dans la base ;
  - **133 contraintes** de longueur ou de valeur se contredisent entre l'application et la base.
  - Leurs signalements aux développeurs ont été confirmés 49 fois sur 56.
- Le schéma bouge souvent. Environ 32 % des changements de code liés aux contraintes ajoutent ou modifient une contrainte (Yang et al.), et chaque changement de schéma entraîne des modifications importantes du code (Qiu et al., FSE 2013, [Revue]).
- **Une règle seulement dans le code ne protège pas la base.** Le guide Rails le dit lui-même : la validation d'unicité « ne crée pas de contrainte d'unicité dans la base », et deux requêtes simultanées peuvent insérer un doublon. Dans mon test Laravel, deux factures avec le **même numéro** ont été enregistrées sans erreur, faute d'index unique.

### 2. Les 5 contrôles

| # | Contrôle | Ce qu'il cache | Gravité par défaut |
|---|---|---|---|
| C1 | **Migration oubliée** : le modèle a changé, aucune migration ne le suit | En production, la colonne n'existe pas : erreur 500 au premier enregistrement | majeure |
| C2 | **Migration non appliquée**, ou base modifiée à la main (**dérive**) | Le code et la base ne parlent pas de la même table | majeure |
| C3 | **Contrainte seulement dans le code** : unicité, clé étrangère, `NOT NULL`, `CHECK`, liste de valeurs | Doublons, lignes orphelines, valeurs interdites écrites par un script, une tâche planifiée ou deux requêtes simultanées | majeure, **critique** si c'est de l'argent ou un identifiant (numéro de facture) |
| C4 | **Champ obligatoire en base mais facultatif dans le formulaire**, ou l'inverse | Erreur 500 à l'enregistrement, ou formulaire qui exige un champ que la base accepte vide | majeure |
| C5 | **Listes de valeurs différentes entre front et back** (statuts, rôles, types) | Le front propose une valeur que la base refuse (erreur 500), ou n'affiche jamais un statut que le back produit | majeure |

### 3. La méthode par framework

**Règle générale : il faut deux contrôles distincts**, l'un pour la migration oubliée (C1), l'autre pour la migration non appliquée ou la dérive (C2). Dans mes tests, **chacun ne voit que son propre cas**.

| Framework | C1 migration oubliée | C2 non appliquée / dérive | Ce que l'outil ne voit pas (mesuré ou documenté) |
|---|---|---|---|
| **Django** (6.1.4 testé) | `manage.py makemigrations --check --dry-run` : code de sortie 1 ✅. Depuis Django 4.2, `--check` ne crée plus de fichier | `manage.py migrate --check` : code 1 s'il reste des migrations à appliquer ✅ (depuis 3.1). `showmigrations` affiche `[ ]` pour une migration non appliquée ✅ | **`choices` n'est pas une contrainte en base** : un statut hors liste est enregistré sans erreur, seul `full_clean()` le refuse ✅. `null` concerne la base, `blank` le formulaire : comparer les deux pour C4 |
| **SQLAlchemy + Alembic** (2.1.10 et 1.20.1 testés) | `alembic check` (depuis 1.9) : voit une colonne ajoutée, une contrainte d'unicité et une clé étrangère ✅ | `alembic current` comparé à `alembic heads` 📄 | **`alembic check` ne voit pas une contrainte `CHECK` ajoutée au modèle**, et la migration générée l'oublie ✅. La doc cite aussi les renommages de table ou de colonne et certains `Enum` |
| **Prisma** (7.10.1 testé) | `prisma migrate diff --from-migrations prisma/migrations --to-schema prisma/schema.prisma --exit-code` : code **2** s'il y a un écart ✅ | Dérive : `prisma migrate diff --from-config-datasource --to-schema … --exit-code` (code 2) ✅. `prisma migrate status` : code 1 pour une migration non appliquée 📄 | **`prisma migrate status` répond « Database schema is up to date! » (code 0) alors que le schéma a changé sans migration** ✅. `migrate deploy` ne détecte pas la dérive 📄 |
| **Laravel** (13.48 testé) | Pas de commande dédiée : comparer les modèles et `$fillable` aux colonnes réelles via `php artisan model:show` ✅ | `php artisan migrate:status` : « Pending » ✅. `migrate --pretend` affiche le SQL sans l'exécuter ✅ | **Un champ de `$fillable` absent de la table** (`remise`) passe l'analyse et casse à l'enregistrement (« no column named remise ») ✅. `model:show` ne liste que les colonnes réelles : l'écart se voit par comparaison |
| **Rails** (doc seulement) | Comparer `db/schema.rb` aux migrations 📄 | `bin/rails db:migrate:status` (`up` / `down`) 📄. Avec `config.active_record.migration_error = :page_load`, l'appli lève `ActiveRecord::PendingMigrationError` au chargement d'une page 📄 | `validates uniqueness` sans index unique ; `belongs_to` validé par défaut depuis les réglages par défaut de Rails 5.0, mais **clé étrangère seulement avec `foreign_key: true`** dans la migration ; `schema.rb` n'exprime pas les déclencheurs ni les procédures stockées 📄 |
| Drizzle, TypeORM | `drizzle-kit check` vérifie la cohérence de l'historique des migrations 📄 ; TypeORM `migration:generate --check` : code 1 si la base n'est pas à jour ; `--dryrun` affiche la migration sans l'écrire (lu dans le code source de TypeORM) 📄 | — | Codes de sortie de Drizzle non documentés |

**Attention aux versions** : sur npm, la dernière version de Prisma est actuellement une **préversion 8.0.0-rc.43**. `npm i prisma` l'installe, et les commandes de Prisma 7 n'y existent plus : `migrate diff` est remplacé par `db update --dry-run`, qui prévisualise les opérations sans les appliquer, et `db verify`, qui sort en code **4** en cas de dérive et en code 2 s'il ne peut pas vérifier (aide de la commande lue dans 8.0.0-rc.43). **DeepAudit doit lancer la version du projet** (celle du `package.json` ou du fichier de verrouillage), jamais la dernière.

### 4. Les recettes par lecture, sans base de données

Quand on ne peut pas lancer les commandes :
- **C3, contraintes absentes** : lister les champs déclarés uniques ou obligatoires dans le code (`unique=True`, `validates … uniqueness`, règle `unique:` de Laravel, `@unique` de Prisma) et chercher l'index ou la contrainte correspondante dans les migrations. Un **identifiant métier** (numéro de facture, e-mail) sans index unique est à signaler.
- **C4, obligatoire côté base, facultatif côté formulaire** : pour chaque colonne `NOT NULL` sans valeur par défaut, chercher le champ dans le formulaire ou dans les règles de validation (`required`, `blank=False`, schéma Zod). 📄 Recette non lancée ici.
- **C5, listes de valeurs** : extraire les listes du back (`enum(...)` des migrations Laravel, `choices` de Django, `enum` de Prisma) et du front (`<option value>`, types union TypeScript, tableaux constants), puis comparer champ par champ. **Mon script de 30 lignes trouve les 3 écarts plantés** ✅ :
  - un statut `annulee` proposé par le front et refusé par la base ;
  - `envoyée` avec accent côté front contre `envoyee` côté back, une erreur typique ;
  - un rôle `lecteur` inconnu du back.
- **Prévention à recommander** : une seule source pour chaque liste, par exemple un `enum` Prisma ou un `z.enum` Zod partagé, ou des types générés à partir de la spec OpenAPI (voir T-21).

## Ce que j'ai testé moi-même

Le 2026-12-17, dans des conteneurs Linux (Docker), avec SQLite. Pour chaque framework, j'ai créé une table `factures`, puis fait évoluer le modèle sans suivre les règles, comme le ferait un développeur pressé.

| Framework | Cas planté | Résultat |
|---|---|---|
| Django 6.1.4 | Champ `statut` ajouté et `numero` rendu unique, sans migration | `makemigrations --check` : code 1 ✅. `migrate --check` : code 0, car il ne regarde que les migrations existantes |
| | Migration créée mais non appliquée | `migrate --check` : code 1 ✅, `showmigrations` : `[ ] 0002` ✅ |
| | Statut `annulee` hors `choices` | **Enregistré** ✅ ; le SQL généré n'a aucune contrainte `CHECK` sur `statut` |
| Alembic 1.20.1 | Colonne, unicité, clé étrangère et `CHECK` ajoutées au modèle | `alembic check` : erreur, avec 3 opérations détectées sur 4. **La contrainte `CHECK` manque** ✅ |
| Prisma 7.10.1 | `@unique` et une colonne ajoutés sans migration | `migrate status` : « up to date », code 0 ❌. `migrate diff --from-migrations … --exit-code` : code 2 ✅ |
| | Colonne ajoutée à la main dans la base | `migrate diff --from-config-datasource … --exit-code` : code 2 ✅ |
| Laravel 13.48 | Migration en attente | `migrate:status` : « Pending » ✅ ; `migrate --pretend` montre le `CREATE TABLE` ✅ |
| | `remise` dans `$fillable`, absente de la table | Erreur à l'enregistrement : « table factures has no column named remise » ✅ |
| | Statut `annulee` hors `enum` | Refusé par la base. Sous SQLite, Laravel traduit `enum` en contrainte `CHECK` ✅ |
| | Deux factures avec le même numéro | **Les deux sont enregistrées**, faute d'index unique ✅ |
| Listes front/back | 3 écarts plantés (Laravel, Django, Vue, TypeScript) | Les 3 trouvés par le script ✅ |

**Deux erreurs de ma part pendant les tests**, corrigées avant de conclure : un schéma Prisma écrit sur une seule ligne, qui est invalide, et des fins de ligne Windows dans un script lancé sous Linux. **Leçon pour DeepAudit** : quand une commande de vérification échoue, s'assurer que l'échec vient du projet et pas de la façon de la lancer, avant de signaler quoi que ce soit.

## Doutes et limites

- Tous mes tests utilisent **SQLite**. Sous PostgreSQL ou MySQL, certains comportements changent : par exemple, Laravel crée un vrai type `ENUM` sous MySQL, et Alembic peut avoir besoin du mode `batch` sous SQLite pour ajouter une contrainte.
- Rails, Drizzle et TypeORM viennent de la doc (📄) et n'ont pas été lancés.
- Non vérifié ⚠️ :
  - la tâche `db:abort_if_pending_migrations` de Rails : une relecture croisée par une autre IA la dit présente dans le guide de la ligne de commande, mais je ne l'y ai pas trouvée ;
  - le comportement final de Prisma 8, qui n'est encore qu'une préversion.
- Vérifiés après cette relecture croisée : `PendingMigrationError` (guides Rails « configuring » et « rails_on_rack »), les options `--check` et `--dryrun` de TypeORM (code source), les codes de sortie de `prisma db verify` (aide de la commande). **Correction** : la même relecture situait `belongs_to` obligatoire dans les réglages par défaut de Rails 5.1 ; le guide les range dans ceux de **5.0**.
- Le chiffre de faux positifs de Yang et al. (0 à 10 % sur un échantillon d'environ 200 problèmes) a été lu dans un PDF mal extrait (« 010% ») : à relire avant de le citer.
- Le script de comparaison des listes est une heuristique. Il rapproche les noms (`STATUTS` et `statut`, `ROLES` et `role`) et ne voit pas une liste construite dynamiquement ou chargée depuis la base.
- Les recherches documentaires ont été faites avec un assistant IA puis vérifiées sur les pages citées ; relire les citations avant toute reprise mot pour mot.

## Droits

Reformulé, citations courtes seulement. Les projets de test et le script sont écrits pour ce lab et ne contiennent aucun code de client.
