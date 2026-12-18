# Problèmes de performance qui cassent à l'échelle (repérables à la lecture)

- **Tâche** : T-23 | fait
- **Auteur** : Adama_traore
- **Date** : 2026-12-18
- **Type** : doc officielle + test perso
- **Référence** : pages consultées le 2026-12-18.
  - Django QuerySets (`select_related`, `prefetch_related`, `only`) : https://docs.djangoproject.com/en/6.1/ref/models/querysets/
  - Laravel Eloquent (`Eager Loading` / `with`) : https://laravel.com/php/docs/eloquent-relationships
  - Prisma (`include`, `select`) : https://www.prisma.io/docs/orm/fundamentals/relations-and-joins
  - SQLAlchemy 2.0 (`selectinload`, `joinedload`) : https://docs.sqlalchemy.org/en/20/orm/queryguide/relationships.html
  - Index SQL (`WHERE`, index composites) : https://use-the-index-luke.com/sql/where-clause/the-equals-operator
  - Optimisation d'images (Lighthouse / Chrome Developers) : https://developer.chrome.com/docs/lighthouse/performance/uses-optimized-images

## Ce qu'il faut retenir

### 1. Les 7 motifs repérables sans profiler (recette + correctif minimal)

| # | Motif | Recette de détection à la lecture | Correctif minimal |
|---|---|---|---|
| 1 | **Requêtes N+1** *(une requête par élément d'une liste)* | Chercher toute boucle (`for`, `.map`, template) qui accède à une relation ORM lazy (`user.orders`) ou exécute un `SELECT` / repository. Vérifier l'absence de chargement anticipé. | Activer le chargement anticipé de l'ORM : `select_related` / `prefetch_related` (Django), `with()` (Laravel), `include` (Prisma), `selectinload` / `joinedload` (SQLAlchemy), ou `WHERE id IN (...)` / `JOIN`. |
| 2 | **Absence de pagination** | Repérer les endpoints de liste ou vues qui appellent `.all()`, `findMany()`, `SELECT * FROM ...` sans `LIMIT`, `take`, `.paginate()` ni plafond maximal côté serveur. | Imposer une pagination bornée par défaut (ex. 20–50 lignes, plafond max côté serveur) ; préférer la pagination par curseur sur les tables volumineuses. |
| 3 | **Chargement complet en RAM (`SELECT *`, `len(all)`)** | Chercher `.all()` suivi de `len()`/`.length`, d'un tri/filtre en Python/JS au lieu de SQL, ou `SELECT *` sur des tables à grosses colonnes (`TEXT`, `JSON`, `BYTEA`). | Compter et filtrer en base (`COUNT(*)`, `WHERE`, `ORDER BY`) et ne projeter que les colonnes lues (`only()`, `select:`, liste explicite de colonnes). |
| 4 | **Index manquant sur champ filtré, trié ou joint** | Croiser les colonnes des clauses `WHERE`, `ORDER BY`, `JOIN ON` et clés étrangères avec les index déclarés dans les modèles et migrations (voir T-20). Repérer aussi les fonctions sur colonne indexée (`LOWER(col) = ...`) ou `LIKE '%x'` qui empêchent l'usage d'un index B-tree *(source : Use The Index, Luke)*. | Ajouter un index (simple ou composite dans l'ordre égalité → plage/tri) dans une migration dédiée. |
| 5 | **Boucle imbriquée $O(N \times M)$** | Repérer deux boucles imbriquées sur des collections métier dynamiques (clients, commandes, lignes d'import) ou `.find()`/`.includes()` sur un tableau à l'intérieur d'un `.map()`/`for`. | Construire un index en mémoire (`dict`, `Map`, `Set`) sur la seconde collection en $O(M)$ avant la boucle principale pour ramener le coût à $O(N + M)$. |
| 6 | **I/O bloquante ou séquentielle en boucle** | Chercher `await` sur `fetch`/`axios`/API externe dans une boucle `for ... of` (un appel par ligne), ou des fonctions synchrones (`fs.readFileSync`, `execSync`) dans un handler HTTP Node.js. | Utiliser un endpoint batch s'il existe, sinon une concurrence bornée (lots de 5–10 avec timeout), et uniquement des I/O asynchrones dans les handlers. |
| 7 | **Images non compressées et exports non streamés** | Contrôler la taille des médias dans `public/` / `assets/` (images > 500 Ko), l'absence de dimensions / `loading="lazy"` sur les galeries, ou les exports CSV/PDF construits intégralement en RAM avant réponse. | Compresser et redimensionner les images (WebP/AVIF ; *source : Lighthouse*), ajouter `loading="lazy"` sous la ligne de flottaison et streamer les gros exports. |

### 2. Gravité et faux positifs à éviter (échelle T-01)

- **Gravité** : **Majeure** quand le défaut touche une table métier croissante (clients, factures, commandes) ou une route fréquente ; **Mineure** si le volume est structurellement borné (ex. paramètres d'un seul utilisateur).
- **Faux positifs (ne pas signaler)** :
  - Boucle sur une liste statique de petite taille fixe (ex. 5 statuts, 3 rôles, menu de navigation).
  - Table de configuration de quelques lignes sans index secondaire (`SCAN` sur 10 lignes en SQL reste négligeable).
  - `prefetch_related` / `selectinload` qui émettent volontairement **2 requêtes** (`1 + 1` et non `N + 1`) pour éviter les produits cartésiens sur les relations *to-many* *(sources : docs Django et SQLAlchemy)*.

## Ce que j'ai testé moi-même

- **Date** : 2026-12-18 en Python 3.14.4 (`sqlite3` en `:memory:`) sur un jeu de 500 utilisateurs et 5 000 commandes :
  - **Motif 1 (N+1 vs `JOIN`)** : le comptage via `set_trace_callback` donne **501 requêtes `SELECT`** pour la boucle par utilisateur (`1` liste + `500` requêtes `WHERE user_id = ?`) contre **1 seule requête** avec `LEFT JOIN`.
  - **Motif 4 (Index manquant)** : `EXPLAIN QUERY PLAN SELECT id FROM orders WHERE user_id = 42 AND status = 'pending'` renvoie `SCAN orders` avant index, puis `SEARCH orders USING COVERING INDEX idx_orders_user_status (user_id=? AND status=?)` après `CREATE INDEX idx_orders_user_status ON orders(user_id, status)`.

## Doutes et limites

- **Volume réel inconnu à la lecture seule** : certains N+1 ou absences d'index sur de petites tables internes restent indolores en production si la cardinalité ne dépasse jamais quelques dizaines de lignes ; il faut préciser le risque *à la croissance des données* plutôt que d'inventer un temps de réponse chiffré.
- **Surcharge ORM** : un `joinedload` abusif sur plusieurs relations *one-to-many* peut dégrader les performances via une explosion du jeu de résultats SQL ; sur les collections, privilégier `selectinload` / `prefetch_related` plutôt qu'un gros `JOIN`.

## Droits

Reformulé à partir des documentations officielles citées (citations courtes uniquement), complété par mesure locale sur SQLite en mémoire.
