# Détecter les bugs de concurrence, transactions manquantes et défauts d'idempotence

- **Tâche** : T-19 | fait
- **Auteur** : Adama_traore
- **Date** : 2026-12-15
- **Type** : doc officielle | test perso
- **Référence** :
  - Django Documentation — *Database transactions* & *QuerySet.select_for_update()*, consulté le 2026-12-15 : https://docs.djangoproject.com/en/6.1/topics/db/transactions/ et https://docs.djangoproject.com/en/6.1/ref/models/querysets/#select-for-update
  - Laravel 11.x Documentation — *Database: Query Builder (Pessimistic Locking)*, consulté le 2026-12-15 : https://laravel.com/php/docs/11.x/queries
  - Prisma ORM Documentation — *Transactions*, consulté le 2026-12-15 : https://www.prisma.io/docs/orm/fundamentals/transactions
  - SQLAlchemy 2.0 Documentation — *Transactions and Connection Management*, consulté le 2026-12-15 : https://docs.sqlalchemy.org/en/20/orm/session_transaction.html
  - Stripe API Reference — *Idempotent requests*, consulté le 2026-12-15 : https://docs.stripe.com/api/idempotent_requests
  - PostgreSQL 19 Documentation — *13.2. Transaction Isolation*, consulté le 2026-12-15 : https://www.postgresql.org/docs/current/transaction-iso.html

## Ce qu'il faut retenir

### 1. Ordre de lecture pour auditer la concurrence

1. **Migrations et schémas de base** : repérer les contraintes `UNIQUE` (absentes ou présentes) sur les tables critiques (`payments`, `orders`, `webhook_events`, `subscriptions`).
2. **Routes et contrôleurs d'actions irréversibles ou chères** : paiements, réservations, remboursements, débits de solde/stock, webhooks entrants, tâches planifiées.
3. **Services métier et écritures ORM/SQL** : repérer les blocs qui enchaînent plusieurs écritures, ou qui lisent un état avant de l'écrire.
4. **Boutons et formulaires front** : vérifier la protection contre le double clic sur les soumissions `POST/PUT/DELETE`.

---

### 2. Catalogue de 7 motifs de concurrence et intégrité

#### Motif 1 : Lire puis écrire sans verrou (*Read-Modify-Write* / TOCTOU)
- **Description** : Le code lit un enregistrement (`SELECT`), vérifie une condition en mémoire (`if status == 'pending'` ou `if stock >= qty`), puis met à jour ou insère plus tard. Sous `Read Committed` (niveau par défaut de PostgreSQL, *(source : https://www.postgresql.org/docs/current/transaction-iso.html)*), deux requêtes simultanées lisent la même valeur initiale et passent toutes les deux la garde.
- **Exemple** :
  ```python
  row = conn.execute("SELECT status FROM invoices WHERE id = ?", (fid,)).fetchone()
  if row["status"] != "pending":
      return 409
  # Autre requête parallèle passe ici avant l'UPDATE
  conn.execute("INSERT INTO payments (...) VALUES (...)")
  conn.execute("UPDATE invoices SET status = 'paid' WHERE id = ?", (fid,))
  ```
- **Recette de détection** : chercher dans les services/handlers tout `SELECT` suivi d'un `if` sur un champ d'état (`status`, `balance`, `stock`, `quota`, `used`) puis d'un `UPDATE` ou `INSERT` sur la même ressource, en vérifiant s'il y a un verrou (`FOR UPDATE`, `select_for_update()`, `lockForUpdate()`) ou un `UPDATE` conditionnel atomique (`WHERE status = 'pending'`) avec test de `rowcount`.
- **Faux positifs** : mise à jour atomique conditionnelle `UPDATE ... SET status = 'paid' WHERE id = ? AND status = 'pending'` suivie d'un contrôle `if cur.rowcount == 0` à l'intérieur d'une transaction ; ou niveau d'isolation `SERIALIZABLE` avec boucle de *retry* explicite.
- **Correctif minimal** : remplacer le test en mémoire par un `UPDATE ... WHERE id = ? AND status = 'pending'` atomique avec vérification de `rowcount`, ou poser un verrou pessimiste dans une transaction (`select_for_update()` en Django, `lockForUpdate()` en Laravel, `SELECT ... FOR UPDATE` en SQL).

#### Motif 2 : Paiement ou opération critique sans clé d'idempotence ni contrainte d'unicité
- **Description** : Un endpoint de paiement, d'ordre de virement ou d'appel à un prestataire (Stripe, PayPal, Mobile Money) est réexécuté lors d'un double clic ou d'une relance réseau, créant plusieurs débits faute de clé d'idempotence et de contrainte `UNIQUE` en base.
- **Exemple** :
  ```javascript
  app.post("/api/pay", async (req, res) => {
    const charge = await stripe.charges.create({ amount: req.body.amount, source: req.body.token });
    await db.payment.create({ data: { invoiceId: req.body.invoiceId, chargeId: charge.id } });
  });
  ```
- **Recette de détection** : inspecter les endpoints `POST` financiers/critiques et les appels SDK externes (`stripe.`, `paypal.`, `axios.post`) ; vérifier :
  1. la présence d'un en-tête ou champ `idempotency_key` / `Idempotency-Key` transmis au prestataire *(source : https://docs.stripe.com/api/idempotent_requests)* ;
  2. une contrainte `UNIQUE` dans la table cible (`UNIQUE(invoice_id)` ou `UNIQUE(idempotency_key)`).
- **Faux positifs** : plusieurs paiements partiels *volontairement* autorisés sur une même facture, mais dans ce cas une clé d'idempotence par tentative reste indispensable.
- **Correctif minimal** : générer une clé d'idempotence par intention de paiement côté client/commande, la stocker avec contrainte `UNIQUE` en base avant l'appel externe, et la passer dans `Idempotency-Key` au prestataire.

#### Motif 3 : Plusieurs écritures liées sans transaction atomique (ou effet externe avant commit)
- **Description** : Une opération métier modifie plusieurs tables (ex. débiter un compte + créditer un autre + créer une facture) en auto-commit ou dans des requêtes séparées : une erreur à mi-chemin laisse la base incohérente. Inversement, envoyer un email, invalider un cache ou publier un job *avant* la validation finale de la transaction expose des données annulées par un rollback ultérieur.
- **Exemple** :
  ```typescript
  await db.account.update({ where: { id: fromId }, data: { balance: { decrement: 100 } } });
  await sendPaymentEmail(fromId); // envoyé même si la ligne suivante échoue
  await db.account.update({ where: { id: toId }, data: { balance: { increment: 100 } } });
  ```
- **Recette de détection** : dans les contrôleurs/services, repérer toute fonction contenant 2 appels d'écriture ORM/SQL ou plus (`create`, `update`, `delete`, `execute`, `save`) non englobés dans `transaction.atomic()` (Django), `DB::transaction()` (Laravel), `db.transaction()` (Prisma) ou `with session.begin():` (SQLAlchemy). Vérifier ensuite qu'aucun appel réseau/cache/queue n'est exécuté *dans* la transaction sans `transaction.on_commit()` *(source : https://docs.djangoproject.com/en/6.1/topics/db/transactions/)*.
- **Faux positifs** : transactions gérées automatiquement par un middleware global par requête (ex. `ATOMIC_REQUESTS = True` dans Django, ou un *Unit of Work* global).
- **Correctif minimal** : regrouper les écritures dans un bloc transactionnel (`with transaction.atomic():` / `db.transaction(async (tx) => ...)` en utilisant `tx`, pas `db` *(source : https://www.prisma.io/docs/orm/fundamentals/transactions)*) et déplacer les effets externes dans `on_commit` ou après le bloc.

#### Motif 4 : Compteur, solde ou stock incrémenté en mémoire
- **Description** : Lire un entier (`balance`, `stock`, `views`, `attempts`), l'additionner/soustraire en Python/JS/PHP puis réécrire le résultat absolu écrase silencieusement les modifications concurrentes (*lost update*).
- **Exemple** :
  ```python
  product = Product.objects.get(id=pid)
  product.stock = product.stock - qty
  product.save()
  ```
- **Recette de détection** : chercher `obj.champ = obj.champ + ...`, `+=`, `-=`, suivi de `.save()` / `.update({ champ: newVal })` sur des champs numériques partagés (stock, solde, compteur, quota).
- **Faux positifs** : champ strictement privé à un brouillon mono-utilisateur non concurrent, ou modèle protégé par verrouillage optimiste (`version` vérifié dans `WHERE id = ? AND version = ?`).
- **Correctif minimal** : déléguer l'opération à la base de données en incrément atomique (`UPDATE products SET stock = stock - ? WHERE id = ? AND stock >= ?`, `F("stock") - qty` en Django, `increment`/`decrement` en Laravel/Prisma).

#### Motif 5 : Webhooks et tâches asynchrones rejoués sans déduplication
- **Description** : Les fournisseurs (Stripe, GitHub, Twilio) et les files de tâches garantissent une livraison *at-least-once* : le même événement peut arriver deux fois simultanément ou être rejoué. Sans journalisation d'ID d'événement unique ni vérification d'état, le traitement (ex. créditer un abonnement, envoyer une commande) s'exécute deux fois.
- **Exemple** :
  ```python
  @app.post("/webhooks/stripe")
  def stripe_webhook(event):
      if event["type"] == "checkout.session.completed":
          add_credits(event["data"]["object"]["client_reference_id"], 100)
  ```
- **Recette de détection** : repérer toutes les routes `/webhook*`, `/hooks/*`, `/ipn/*` et les *workers* de file d'attente ; vérifier s'ils enregistrent `event.id` dans une table avec contrainte `UNIQUE` (ou s'ils appliquent une transition d'état atomique idempotente).
- **Faux positifs** : opération naturellement idempotente (ex. `SET status = 'active'` sans effet de bord incrémental ni envoi de mail).
- **Correctif minimal** : insérer `event_id` en début de transaction dans une table `processed_events` dotée d'un index `UNIQUE(event_id)` et sortir immédiatement en `200 OK` si l'insertion lève une erreur de contrainte d'unicité.

#### Motif 6 : Double soumission côté front (bouton sans état de verrouillage)
- **Description** : Un formulaire ou bouton d'action critique (`Payer`, `Valider la commande`, `Envoyer`) reste cliquable pendant l'appel réseau, déclenchant deux requêtes parallèles sur un double clic rapide.
- **Exemple** :
  ```jsx
  <button onClick={() => fetch("/api/pay", { method: "POST" })}>Payer</button>
  ```
- **Recette de détection** : dans les composants front (`onClick`, `onSubmit`), vérifier sur les mutations critiques si le bouton possède `disabled={isSubmitting}` / `isPending` positionné *synchronement* avant le `await` (ou un `ref`/verrou anti-rebond). Note : utile en défense UX, **ne suffit jamais** sans protection serveur (Motifs 1 et 2).
- **Faux positifs** : formulaires utilisant `useFormStatus` / TanStack Query `mutation.isPending` ou un intercepteur global qui désactive le bouton.
- **Correctif minimal** : bloquer la soumission avec un état booléen (`disabled={loading}`) activé immédiatement au clic avant l'appel asynchrone et réinitialisé dans `finally`.

#### Motif 7 : Vérifier puis insérer (*Check-Then-Insert*) sans contrainte `UNIQUE` en base
- **Description** : Le code vérifie avec `SELECT` qu'un enregistrement n'existe pas encore (email, numéro de facture, inscription à un événement, ligne de panier) avant de faire `INSERT`. Deux requêtes concurrentes constatent toutes deux l'absence et insèrent deux lignes en doublon.
- **Exemple** :
  ```python
  if not exists_user(email):
      insert_user(email)
  ```
- **Recette de détection** : chercher `exists()`, `findFirst()`, `filter(...).first()` suivi d'un `create()` / `INSERT` quand `if not existing:`, puis vérifier le schéma SQL/migration : si la colonne cible n'a pas de `UNIQUE`, la race condition crée des doublons.
- **Faux positifs** : présence confirmée d'une contrainte `UNIQUE` en base **et** capture propre de l'erreur d'intégrité (`IntegrityError` / code SQL `23505` / `P2002`) ou utilisation de `INSERT ... ON CONFLICT DO NOTHING` / `upsert`.
- **Correctif minimal** : ajouter la contrainte `UNIQUE` dans une migration de base de données et utiliser `ON CONFLICT` / `get_or_create` / gestion d'erreur d'unicité.

---

### 3. Motifs `grep` rapides de repérage

- **SQL / ORM sans verrou ni transaction** : `grep -rnE '(select_for_update|lockForUpdate|sharedLock|transaction\.atomic|DB::transaction|\.begin\(|db\.transaction)' .` *(vérifier l'absence sur les modules critiques)*
- **Incréments en mémoire / check-then-write** : `grep -rnE '(\.(balance|stock|credits|amount|status)\s*[\+\-]?=|\bstatus\s*!=\s*|\bstatus\s*==\s*)' .`
- **Paiements / webhooks** : `grep -rnE '(Idempotency-Key|idempotency|webhook|charges\.create|paymentIntents)' .`

## Ce que j'ai testé moi-même

- Vérification de cette grille de détection le 2026-12-15 sur le cas de test réel `lab/cas/Adama_traore-securite/projet/` (`T-32`) :
  - **Motif 1 + Motif 2 détectés** : `handlers/payments.py:19-39` (`SELECT status` puis `if status != "pending"` puis `INSERT INTO payments` + `UPDATE invoices`, sans `UNIQUE(invoice_id)` dans `db.py:31-39`). Confirmé en test concurrent par deux threads parallèles : les deux requêtes `POST /api/invoices/101/pay` renvoient `201` et créent `2` paiements en base.
  - **Piège à faux positif correctement écarté** : `handlers/invoices.py:43-54` (`POST /api/invoices/<id>/cancel`) effectue `UPDATE invoices SET status = 'cancelled' WHERE id = ? AND owner_id = ? AND status = 'pending'` dans `with conn:` puis vérifie `cur.rowcount == 0`, ce qui correspond exactement au faux positif documenté sous le Motif 1.

## Doutes et limites

- **Middlewares et triggers implicites** : sur Django avec `ATOMIC_REQUESTS = True` ou lorsque la base impose des triggers/verrous ou un niveau `SERIALIZABLE`, un code qui semble dépourvu de bloc `transaction` local peut être protégé globalement ; il faut toujours lire la configuration DB avant de conclure à `Critique` *prouvé*.
- **SQLite vs PostgreSQL** : en SQLite, le verrouillage est au niveau fichier (`BEGIN IMMEDIATE` nécessaire dès le début d'une transaction lecture+écriture pour éviter `SQLITE_BUSY` ou les races entre lecture et promotion d'écriture), alors que PostgreSQL/MySQL utilisent `SELECT ... FOR UPDATE` au niveau ligne.

## Droits

Reformulé intégralement, citations courtes uniquement.
- Documentations publiques officielles consultées en ligne (Django, Laravel, Prisma ORM, SQLAlchemy, Stripe API, PostgreSQL).
