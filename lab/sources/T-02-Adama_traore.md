# Catalogue des bugs silencieux de logique métier (données ignorées par les calculs)

- **Tâche** : T-02 | fait
- **Auteur** : Adama_traore
- **Date** : 2026-12-15
- **Type** : doc officielle | article | test perso
- **Référence** :
  - Wikipedia — *Data-flow analysis* (reaching definitions, live variable analysis), consulté le 2026-12-15 : https://en.wikipedia.org/wiki/Data-flow_analysis
  - Wikipedia — *Single source of truth* & *Denormalization*, consulté le 2026-12-15 : https://en.wikipedia.org/wiki/Single_source_of_truth et https://en.wikipedia.org/wiki/Denormalization
  - Martin Fowler — *Two Hard Things (Cache Invalidation)*, consulté le 2026-12-15 : https://martinfowler.com/bliki/TwoHardThings.html
  - Django 6.1 Documentation — *Django’s cache framework*, consulté le 2026-12-15 : https://docs.djangoproject.com/en/6.1/topics/cache/
  - PostgreSQL 19 Documentation — *5.4. Generated Columns*, consulté le 2026-12-15 : https://www.postgresql.org/docs/current/ddl-generated-columns.html

## Ce qu'il faut retenir

### 1. Méthode transversale : matrice Lecture / Écriture (*Def-Use* métier)

Avant d'exécuter quoi que ce soit, un bug de donnée ignorée est presque toujours un écart dans la chaîne **Définition (écriture) → Utilisation (lecture)** *(notion issue de l'analyse de flux de données, https://en.wikipedia.org/wiki/Data-flow_analysis)* :

1. **Lire d'abord les modèles / schémas SQL** : repérer les champs dupliqués entre deux tables (ex. `subscription.power` et `contract.initial_power`) et les colonnes calculées/cachées (`total`, `cached_*`, `balance`).
2. **Lire ensuite les services/routes d'écriture (mutations)** : noter quels champs sont modifiés après la création (`UPDATE`, `.save()`, `.update()`).
3. **Lire enfin les services de calcul critiques (facturation, paie, droits, remises, stocks)** : noter quels champs sont réellement lus dans les formules.
4. **Croiser les deux listes** :
   - Champ **modifié** dans une route/service mais **absent** de la formule de calcul → suspect fort (donnée ignorée).
   - Champ **lu** dans la formule mais **écrit uniquement** à la création/migration → suspect fort (valeur figée).

---

### 2. Catalogue de 9 motifs connus

#### Motif 1 : Valeur figée par copie à la création *(cas réel du porteur)*
- **Description** : Lors de la création d'une entité fille (contrat, commande, échéancier), une valeur issue d'une entité parente (abonnement, tarif client, puissance souscrite) est recopiée dans un champ local. Plus tard, l'utilisateur modifie la valeur sur le parent, mais le calcul continue de lire la copie figée sur l'entité fille.
- **Exemple** :
  ```python
  # Création : copie initiale
  contract = Contract(subscription_id=sub.id, initial_power_kva=sub.power_kva)
  # Mise à jour ultérieure : modifie uniquement sub.power_kva
  sub.power_kva = new_power
  # Calcul de facture : lit la copie figée
  amount = contract.initial_power_kva * price_per_kva
  ```
- **Fichiers à lire en premier** : modèles/migrations (`Contract`, `Subscription`), services de création/modification de contrat, service de facturation.
- **Recette de détection** : repérer dans les fonctions `create_*` toute affectation `child.x = parent.y` ; tracer ensuite toutes les écritures sur `parent.y` et vérifier si une fonction met à jour `child.x` en cascade, puis vérifier lequel des deux (`child.x` ou `parent.y`) est lu par le service de calcul.
- **Faux positifs** : copie **volontairement figée** à des fins comptables ou légales sur une pièce déjà émise (ex. prix unitaire et taux de TVA figés sur une **facture déjà validée**, contrairement à un abonnement en cours).

#### Motif 2 : Copie dénormalisée jamais resynchronisée sur tous les chemins d'écriture
- **Description** : Pour optimiser une lecture, une donnée (remise client, plafond, email, zone fiscale) est dupliquée sur plusieurs tables *(dénormalisation, https://en.wikipedia.org/wiki/Denormalization)*. Un premier écran la met à jour sur les deux tables, mais un second flux (import CSV, webhook, admin, API v2) ne met à jour que la table source.
- **Exemple** :
  ```javascript
  // Route API : met à jour User et Account
  await db.user.update({ where: { id }, data: { vatRate } });
  await db.account.updateMany({ where: { userId: id }, data: { vatRate } });
  // Tâche d'import admin : oublie db.account
  await db.user.update({ where: { id }, data: { vatRate: importedRate } });
  ```
- **Fichiers à lire en premier** : schémas/modèles (repérer les colonnes de même nom sur plusieurs tables), puis l'ensemble des écritures en base (`grep` sur le nom du champ dans tout le dépôt).
- **Recette de détection** : lister *tous* les points d'écriture sur la source canonique (routes web, commandes CLI, tâches cron, webhooks, scripts d'import) et vérifier si la table dénormalisée est mise à jour sur chacun d'eux.
- **Faux positifs** : resynchronisation assurée de façon invisible en base par un **trigger SQL** ou une vue matérialisée rafraîchie automatiquement.

#### Motif 3 : Cache applicatif non invalidé après écriture
- **Description** : Un résultat de calcul ou une configuration tarifaire est mis en cache (Redis, mémoire processus, `@lru_cache`, cache ORM) ; la route de modification met à jour la base de données sans supprimer ni rafraîchir la clé de cache correspondante *(https://martinfowler.com/bliki/TwoHardThings.html)*.
- **Exemple** :
  ```python
  @lru_cache(maxsize=256)
  def get_tariff(plan_id: int) -> int:
      return db.query(Plan).get(plan_id).unit_price

  def update_tariff(plan_id: int, new_price: int):
      db.query(Plan).filter_by(id=plan_id).update({"unit_price": new_price})
      db.commit()  # Oubli de get_tariff.cache_clear()
  ```
- **Fichiers à lire en premier** : modules utilitaires de cache, services de configuration/tarifs, services de calcul utilisant `@cache` / `redis.get` / `cache.get`.
- **Recette de détection** : chercher toutes les lectures de cache (`cache.get`, `redis.get`, `@lru_cache`, `cached_*`) et vérifier que *chaque* écriture sur le modèle sous-jacent appelle `cache.delete` / `invalidate` avec exactement la même clé.
- **Faux positifs** : cache à TTL très court assumé pour des statistiques d'affichage non critiques (ex. compteur de vues), ou clé de cache incluant `updated_at` / version du modèle.

#### Motif 4 : Champ calculé stocké mais non recalculé sur certains événements
- **Description** : Un total dérivé (`total_cents`, `invoice_balance`, `points_remaining`) est stocké en base au lieu d'être calculé à la volée ou en colonne générée *(https://www.postgresql.org/docs/current/ddl-generated-columns.html)*. Il est recalculé à l'ajout d'une ligne, mais oublié lors de la suppression, de l'application d'un avoir ou du changement de remise.
- **Exemple** :
  ```python
  def add_item(order, item):
      order.items.append(item)
      order.total_cents += item.price_cents
  def apply_discount(order, discount_cents):
      order.discount_cents = discount_cents
      # Oubli de recalculer order.total_cents
  ```
- **Fichiers à lire en premier** : modèles contenant des totaux/soldes stockés, puis tous les services/handlers modifiant les entités enfants ou modificateurs (items, remises, taxes, annulations).
- **Recette de détection** : identifier les colonnes stockant un agrégat (`total*`, `sum*`, `count*`, `amount*`, `balance*`) ; vérifier que toutes les mutations des dépendances (création, modification, suppression, remise) appellent une fonction unique `recalculate_*()`.
- **Faux positifs** : colonne déclarée `GENERATED ALWAYS AS (...) STORED` en SQL, ou mise à jour via un `signal` / `hook` ORM (`after_save` / `after_destroy`) déclenché sur toute opération.

#### Motif 5 : Deux sources de vérité pour la même règle ou donnée
- **Description** : Le système héberge deux endroits portant la même information (ex. une constante/fichier de config et une table `settings` éditable en admin, ou un ancien champ `price` et un nouveau champ `price_ht` issus d'une migration partielle). L'interface modifie l'un, le calcul lit l'autre *(contraire au principe SSOT, https://en.wikipedia.org/wiki/Single_source_of_truth)*.
- **Exemple** :
  ```python
  # L'admin modifie settings_repo.set("tva_rate", 0.10) en base
  # Le service de facture importe toujours la constante historique :
  from config import DEFAULT_TVA_RATE  # 0.20
  tax = amount * DEFAULT_TVA_RATE
  ```
- **Fichiers à lire en premier** : fichiers de configuration (`config.py`, `.env`), migrations récentes (colonnes renommées ou ajoutées), services d'administration et services de calcul.
- **Recette de détection** : chercher les paires de noms proches (`rate`/`tva_rate`, `plan`/`tier`, `power`/`subscribed_power`, constantes en majuscules dupliquant un champ de table) et tracer quel champ lit la formule vs quel champ écrit l'interface admin.
- **Faux positifs** : constante utilisée uniquement comme valeur de repli (*fallback*) lorsque la ligne en base n'a jamais été créée, vérifiée explicitement par `is not None`.

#### Motif 6 : Lecture d'un historique ou du mauvais enregistrement au lieu de la valeur courante
- **Description** : La donnée métier est historisée (table `tariff_history`, `contract_versions`, `addresses`), mais la requête de calcul lit `.first()`, `[0]` ou une ancienne jointure sans trier par date décroissante ni filtrer `is_current = True` / `ended_at IS NULL`.
- **Exemple** :
  ```python
  # Renvoie la toute première ligne insérée (la plus ancienne) au lieu de la dernière
  current_power = ContractVersion.objects.filter(contract_id=cid).first().power_kva
  ```
- **Fichiers à lire en premier** : modèles de versions/historique (`*History`, `*Version`, `*Log`), requêtes dans les services de calcul.
- **Recette de détection** : repérer toute requête sur une table multi-lignes par entité utilisant `.first()`, `.fetchone()`, `[0]` ou `LIMIT 1` **sans** `ORDER BY ... DESC` ni filtre de statut actif (`is_active`, `valid_to IS NULL`).
- **Faux positifs** : modèle ORM configuré avec un tri par défaut décroissant (`ordering = ['-effective_at']` dans Django `Meta`), ou clé primaire garantie unique par entité active.

#### Motif 7 : Valeur par défaut ou opérateur falsy qui écrase la valeur saisie
- **Description** : L'opérateur `or` / `||` utilisé pour fournir une valeur par défaut écrase silencieusement une vraie valeur métier égale à `0`, `0.0` ou `False` (ex. remise à 0 %, taux à 0 %, exonération), ou bien un constructeur/DTO réapplique la valeur par défaut lors d'une mise à jour partielle.
- **Exemple** :
  ```javascript
  // Si input.discount vaut 0 (remise retirée), 0 || previous.discount vaut previous.discount !
  const effectiveDiscount = input.discount || previous.discount || 10;
  ```
- **Fichiers à lire en premier** : contrôleurs de mise à jour (`PATCH`/`PUT`), validateurs/sérialiseurs, services de calcul.
- **Recette de détection** : chercher `||` (JS/PHP) et `or` (Python) à droite d'un champ numérique ou booléen (`rate`, `discount`, `quantity`, `price`, `tax`, `enabled`) ; vérifier également les migrations/modèles où un champ absent du payload `PATCH` est écrasé par sa valeur par défaut.
- **Faux positifs** : utilisation de l'opérateur *nullish coalescing* `??` (JS/PHP) ou test explicite `if val is None:` (Python) qui préservent `0` et `False`.

#### Motif 8 : Mauvaise date d'effet ou borne temporelle ignorée
- **Description** : Une modification planifiée (nouveau tarif au 1er du mois, changement de puissance en cours de cycle) enregistre une `effective_date`, mais le calcul utilise la date du jour (`now()`), ignore `effective_date`, ou compare avec un `<` / `<=` erroné.
- **Exemple** :
  ```python
  # Lit le tarif courant au jour d'émission de la facture au lieu de la date de consommation
  tariff = get_tariff_at(date.today())
  ```
- **Fichiers à lire en premier** : modèles portant `effective_date`, `valid_from`, `starts_at`, `ends_at`, et fonctions de facturation périodique.
- **Recette de détection** : rechercher `date.today()`, `datetime.now()`, `new Date()`, `NOW()` à l'intérieur des fonctions de calcul de facture/paie, et vérifier si la table cible porte une colonne de date d'effet ignorée dans le `WHERE`.
- **Faux positifs** : facturation *comptant* au tarif du moment de la commande (e-commerce standard), où `now()` est la date métier attendue.

#### Motif 9 : Écriture perdue (*Write-Only* / mauvaise portée / oubli de persistance)
- **Description** : L'écran ou l'API accepte un paramètre et le modifie sur un mauvais attribut, un dictionnaire temporaire, ou un objet ORM sans appeler `.save()` / `.commit()`, ou valide uniquement dans un chemin mort. À l'inverse, le calcul lit un attribut qu'aucun flux actif n'alimente plus (*Read-Unwritten*).
- **Exemple** :
  ```python
  def update_client(user_id: int, data: dict):
      client = repo.get(user_id)
      client.billing_power = data["power"]
      # Oubli de repo.save(client) / session.commit() ou faute de nom d'attribut
  ```
- **Fichiers à lire en premier** : routes/handlers `POST`/`PUT`/`PATCH`, repositories/couches d'accès DB.
- **Recette de détection** :
  1. Vérifier que chaque fonction de mutation effectue bien la persistance finale (`commit`, `save`, `flush`, `UPDATE`) sur tous ses chemins de retour.
  2. Vérifier avec la matrice Lecture/Écriture (§1) qu'aucun champ écrit n'a zéro lecteur, et qu'aucun champ lu dans un calcul n'a zéro écriture hors création.
- **Faux positifs** : framework/session gérant un *commit* automatique en fin de requête (à vérifier dans le middleware/décorateur de requête), ou champ de pure traçabilité (*audit log*, `updated_by`) volontairement écrit sans être relu par les calculs.

---

### 3. Motifs `grep` rapides de repérage

- **Copies à la création / champs parallèles** : `grep -rnE '((initial|cached|snapshot|old|legacy)[A-Z_]|Cache\b)' .`
- **Valeurs par défaut dangereuses sur nombres** : `grep -rnE '(\b(rate|price|amount|discount|power|tax|qty)\w*\s*(or|\|\|)\s*([0-9]|DEFAULT_|[A-Z_]+))' .`
- **Dates du jour dans un calcul / `.first()` sans tri** : `grep -rnE '(today\(\)|now\(\)|new Date\(\)|\.first\(\)|\.fetchone\(\))' .`

## Ce que j'ai testé moi-même

- Vérification le 2026-12-15 de la méthode **matrice Lecture / Écriture (AST Python)** sur un jeu d'essai reproduisant le cas réel de la puissance souscrite (`models.py`, `contract_service.py`, `billing_service.py`) :
  - L'analyse statique croisée identifie immédiatement les trois signaux attendus sans exécuter le code :
    1. `power_kva` : écrit dans `contract_service.py:16` (`update_subscribed_power`), lu seulement dans `contract_service.py:8` (`create_contract`), absent de `billing_service.py` ;
    2. `initial_power_kva` : lu dans `billing_service.py:8` (`compute_invoice_cents`), jamais réécrit après l'initialisation ;
    3. `cached_monthly_total` : lu et écrit uniquement dans `billing_service.py`, jamais invalidé lors de `update_subscribed_power`.
- Validation complémentaire sur le cas réel Node.js `lab/cas/Adama_traore-puissance-souscrite/projet/` (`T-16`) :
  - Les motifs `grep` (`initial_`, `\b(rate|price|amount|discount|power|tax|qty)\w*\s*(or|\|\|)\s*[0-9]`, et recherche sur `tariffCache` / `[0]`) repèrent `initialPowerKva` (`billingService.js:13`), `discountRate || DEFAULT_DISCOUNT_RATE` (`billingService.js:14` — le motif `grep` cible `[0-9]` littéral et gagne à être élargi aux identifiants `DEFAULT_*`), `tariffCache` non invalidé (`tariffService.js:17-23`) et `entries[0]` (`billingService.js:37`).
  - L'examen croisé des modules sépare correctement la copie fautive (`contract.initialPowerKva`) de l'archivage comptable légitime (`invoiceArchive.js:14-15`, `snapshotPowerKva` sur facture déjà émise).

## Doutes et limites

- **Détection purement textuelle vs compréhension métier** : dans des langages dynamiques (Python, JS, PHP), les affectations par dictionnaire (`data["power"]`) ou par destructuration (`{ ...req.body }`) masquent le nom exact des attributs aux simples `grep`. L'analyseur doit lire le schéma + les contrôleurs + le service de calcul bout en bout plutôt que se fier uniquement à une recherche par nom de champ.
- **Règles implicites en base de données** : des triggers SQL, vues matérialisées ou hooks ORM peuvent resynchroniser une copie dénormalisée hors du service applicatif ; il faut inspecter les migrations/triggers avant de conclure à un bug certain.

## Droits

Reformulé intégralement, citations courtes uniquement.
- Articles et documentations consultés en ligne : Wikipedia (CC BY-SA), Martin Fowler (`martinfowler.com`), Django 6.1 Documentation, PostgreSQL 19 Documentation.
