# Calculs fiables : argent, arrondis, dates, cas limites et états impossibles

- **Tâche** : T-28 | fait
- **Auteur** : Adama_traore
- **Date** : 2026-12-15
- **Type** : doc officielle | test perso
- **Référence** :
  - Python 3 Documentation — `decimal` (*Decimal fixed-point and floating-point arithmetic*) & `zoneinfo`, consulté le 2026-12-15 : https://docs.python.org/3/library/decimal.html et https://docs.python.org/3/library/zoneinfo.html
  - PHP Manual — *BC Math (Arbitrary Precision Mathematics)*, consulté le 2026-12-15 : https://www.php.net/manual/en/book.bc.php
  - PostgreSQL 19 Documentation — *8.1. Numeric Types*, consulté le 2026-12-15 : https://www.postgresql.org/docs/current/datatype-numeric.html
  - MDN Web Docs — `Number.EPSILON`, consulté le 2026-12-15 : https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Number/EPSILON
  - Erik Wiffin, *Floating Point Math (`0.30000000000000004.com`)*, consulté le 2026-12-15 : https://0.30000000000000004.com/

## Ce qu'il faut retenir

### 1. Types fiables vs types à risque par écosystème

| Stack | Type dangereux pour l'argent | Type fiable recommandé | Source |
|---|---|---|---|
| **SQL (PostgreSQL / MySQL)** | `REAL`, `FLOAT`, `DOUBLE PRECISION` | `NUMERIC(p, s)` / `DECIMAL(p, s)` ou `BIGINT` (en centimes) | https://www.postgresql.org/docs/current/datatype-numeric.html |
| **Python** | `float`, `round(x, 2)` sur float | `decimal.Decimal("...")` ou `int` en centimes | https://docs.python.org/3/library/decimal.html |
| **JavaScript / TS** | `number` en euros (`0.1 + 0.2`) | `number` / `BigInt` en centimes entiers, ou `decimal.js` / `big.js` | https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Number/EPSILON |
| **PHP** | `float`, opérations `+ - * /` natives | `BCMath` (`bcadd`, `bcmul`, `bcdiv`) ou `int` en centimes | https://www.php.net/manual/en/book.bc.php |

---

### 2. Catalogue de 9 motifs d'erreurs silencieuses de calcul

#### Motif 1 : Argent calculé en nombres à virgule flottante (IEEE 754)
- **Description** : En base 2, des décimales simples (`0.1`, `0.2`, `19.99`) ne sont pas représentables exactement : `0.1 + 0.2 === 0.30000000000000004` et `19.99 * 100 === 1998.9999999999998` *(https://0.30000000000000004.com/)*. Des comparaisons `total == expected` échouent ou un `floor`/`int()` perd 1 centime.
- **Exemple** :
  ```javascript
  const cents = Math.floor(priceEur * 100); // Si priceEur = 19.99 -> 1998 centimes !
  ```
- **Recette de détection** : inspecter les migrations SQL (`FLOAT`, `REAL`, `DOUBLE` sur colonnes `price`, `amount`, `total`, `tax`, `balance`) ; vérifier en Python/JS/PHP si les montants monétaires entrent via `float()`, `parseFloat()` ou sont multipliés par des taux flottants sans `Decimal`/`BCMath`/centimes entiers.
- **Faux positifs** : conversion uniquement pour affichage final formaté (`(cents / 100).toFixed(2)`) sans réinjecter le flottant dans un calcul ultérieur ; calculs scientifiques/géographiques non financiers.
- **Correctif minimal** : stocker et calculer en **centimes entiers** (ou `Decimal("...")` / `NUMERIC`), et si conversion depuis euros décimaux il y a, utiliser `Decimal(str(eur))` en Python ou `Math.round(eur * 100)` (jamais `Math.floor`/`parseInt`).

#### Motif 2 : Arrondi au mauvais moment ou avec le mauvais mode
- **Description** : Arrondir chaque ligne avant d'additionner crée un écart de plusieurs centimes par rapport à l'arrondi du total (ou inversement selon la règle comptable choisie). De plus, `round()` en Python utilise l'arrondi bancaire (*round half to even* : `round(2.5) == 2`), et `(1.005).toFixed(2)` en JS donne `"1.00"` à cause de la représentation binaire sous-jacente.
- **Exemple** :
  ```python
  # 3 lignes de 10.005 arrondies une par une avec round() sur float :
  total = sum(round(line, 2) for line in [10.005, 10.005, 10.005])  # 30.00 au lieu de 30.02
  ```
- **Recette de détection** : chercher tous les appels `round(`, `Math.round(`, `.toFixed(`, `ROUND`, `FLOOR`, `CEIL` dans les services de facturation/panier ; vérifier s'ils apparaissent *à l'intérieur* d'une boucle d'articles ou si deux services utilisent des modes d'arrondi différents.
- **Faux positifs** : règle fiscale explicitement documentée imposant l'arrondi par ligne de facture (dans ce cas, vérifier que l'affichage de TVA par ligne somme bien au total TTC).
- **Correctif minimal** : conserver la précision maximale durant le calcul (ou `Decimal` avec `ROUND_HALF_UP` explicite) et n'arrondir qu'aux points comptables imposés, avec une fonction unique partagée entre front, back et PDF.

#### Motif 3 : Taxes et remises dans le mauvais ordre
- **Description** : Calculer la TVA sur le montant brut *avant* d'appliquer la remise commerciale, ou soustraire une remise HT d'un montant TTC, fausse à la fois la TVA déclarée et le net à payer.
- **Exemple** :
  ```python
  ttc = ht * (1 + vat_rate)
  final_price = ttc - discount_ht  # Remise HT soustraite après calcul de la TVA !
  ```
- **Recette de détection** : lire la formule complète de tarification/panier/facture ligne par ligne et vérifier l'ordre légal usuel : `brut HT → remise HT (ou majoration) → net HT → TVA sur net HT → TTC` (sauf bon d'achat multi-usage / remise TTC explicitement spécifiée après taxe).
- **Faux positifs** : carte cadeau ou avoir déjà taxé (*voucher* servant de moyen de paiement après calcul du TTC).
- **Correctif minimal** : réordonner pour calculer la base imposable nette HT avant d'appliquer `vat_rate`.

#### Motif 4 : Fuseaux horaires, heures naïves et dates d'effet
- **Description** : Comparer une date locale utilisateur avec une date stockée en UTC (ou utiliser `datetime.now()` / `new Date()` sans fuseau) décale les factures d'un jour autour de minuit (`23h30 UTC` = `01h30` le lendemain en `Europe/Paris`), ou fausse les durées lors du passage à l'heure d'été (journée de 23h ou 25h).
- **Exemple** :
  ```python
  # Serveur en UTC : à 23h15 UTC le 31 janvier, Paris est déjà le 1er février !
  billing_day = datetime.utcnow().date()
  ```
- **Recette de détection** : chercher `datetime.now()`, `datetime.utcnow()`, `date.today()`, `new Date()`, `.toISOString().slice(0, 10)` dans les calculs d'échéance, facturation mensuelle, prorata et changement de tarif ; vérifier si la date métier possède un fuseau explicite (`ZoneInfo`, `tz`).
- **Faux positifs** : horodatages purement techniques (`created_at`, logs) affichés en UTC puis convertis uniquement côté interface.
- **Correctif minimal** : stocker tous les instants en UTC avec fuseau explicite (`timestamptz`, `datetime.now(timezone.utc)`), et convertir vers le fuseau métier (`ZoneInfo("Europe/Paris")`, *(source : https://docs.python.org/3/library/zoneinfo.html)*) avant d'extraire une date calendaire (`.date()`).

#### Motif 5 : Division par zéro non gardée
- **Description** : Une division par un dénominateur issu de données utilisateur ou d'un état limite (`item_count == 0`, `days_in_period == 0`, `subtotal == 0` pour un calcul de marge/taux) provoque un crash 500 ou produit silencieusement `Infinity` / `NaN` en JavaScript !
- **Exemple** :
  ```javascript
  const averageBasket = totalCents / ordersCount; // Si ordersCount === 0 -> Infinity ou NaN !
  const marginPct = (margin / revenue) * 100;     // Si revenue === 0 -> NaN stocké ou affiché
  ```
- **Recette de détection** : repérer chaque opérateur `/` (hors chemins/regex/commentaires) dans les services de calcul, statistiques, proratas et répartitions ; vérifier qu'une garde explicite `if (denom === 0)` précède immédiatement la division.
- **Faux positifs** : division par une constante non nulle (`/ 100`, `/ 12`) ou variable déjà validée `> 0` juste au-dessus.
- **Correctif minimal** : ajouter une garde `if denom <= 0: return 0` (ou rejeter l'entrée en 400 selon la règle métier).

#### Motif 6 : Valeurs vides (`null`, `NaN`, `undefined`) ou négatives non bornées
- **Description** : En l'absence de validation stricte (`qty > 0`, `price >= 0`), un client qui envoie `quantity: -5` ou `discount: 150` transforme un paiement en crédit en sa faveur ! En JS, un `undefined` ou texte dans un calcul produit `NaN` qui corrompt toute la somme sans lever d'exception.
- **Exemple** :
  ```javascript
  // req.body.qty = -2 -> total = -2000 centimes
  const lineTotal = item.unitPriceCents * req.body.qty;
  ```
- **Recette de détection** : tracer les entrées numériques (`quantity`, `amount`, `discount`, `price`, `duration`) depuis les routes `POST/PUT/PATCH` jusqu'aux calculs ; vérifier les bornes minimales/maximales (`min`, `max`, `Number.isFinite`) côté **serveur** et les contraintes DB (`CHECK (quantity > 0)`).
- **Faux positifs** : ligne d'avoir (*credit note*) ou ajustement comptable où le signe négatif est explicitement prévu et autorisé pour un rôle restreint.
- **Correctif minimal** : valider côté serveur `Number.isInteger(qty) && qty > 0` (ou `Decimal > 0` / contrainte `CHECK`) et borner les remises (`0 <= rate <= 1` ou `discount <= gross`).

#### Motif 7 : États impossibles (machine à états non vérifiée)
- **Description** : Le code accepte n'importe quelle action quel que soit l'état courant : payer une facture `cancelled`, annuler une commande déjà `shipped`, ou rembourser plusieurs fois une facture `paid` sans transition autorisée ni vérification du cumul déjà remboursé.
- **Exemple** :
  ```python
  def refund_invoice(invoice, amount_cents):
      gateway.refund(invoice.charge_id, amount_cents)
      invoice.status = "refunded"  # Pas de check if invoice.status == "paid" ni du montant cumulé
  ```
- **Recette de détection** : lister toutes les valeurs possibles de `status` / `state` dans le modèle ou enum, puis inspecter chaque fonction qui modifie `status` : vérifier la présence d'une liste blanche de transitions permises (ex. `ALLOWED_TRANSITIONS = {"paid": {"refunded"}}`) et d'une contrainte sur les cumuls (ex. `refunded_cents + amount_cents <= paid_cents`).
- **Faux positifs** : transitions contrôlées dans un hook de modèle centralisé ou par une bibliothèque de machine à états (ex. `django-fsm`, XState).
- **Correctif minimal** : définir une table de transitions autorisées vérifiée avant toute mutation (et atomiquement dans le `WHERE status IN (...)` en base).

#### Motif 8 : Mélange d'unités ou d'échelles (centimes vs euros, `20` vs `0.20`)
- **Description** : Une fonction attend des centimes (`4900`), une autre envoie des euros (`49`), ou un champ `tax_rate` contient tantôt `20` (pourcentage), tantôt `0.20` (ratio). Tout tourne sans erreur mais les montants sont multipliés ou divisés par 100.
- **Exemple** :
  ```python
  # shipping_fee est en euros (5.90), subtotal est en centimes (4900)
  total = subtotal + shipping_fee  # 4905.90 !
  ```
- **Recette de détection** : inspecter le nommage et les commentaires des variables numériques dans les calculs, migrations et API externes (ex. Stripe utilise les centimes, certains formulaires les euros) ; repérer les variables sans suffixe d'unité (`amount`, `price`, `rate`, `duration`) combinées ensemble.
- **Faux positifs** : convention uniforme stricte documentée et respectée partout avec suffixes explicites (`_cents`, `_eur`, `_bps`, `_pct`, `_ms`, `_sec`).
- **Correctif minimal** : convertir explicitement à la frontière d'entrée/sortie et nommer les variables avec leur unité (`amount_cents`, `vat_ratio`).

#### Motif 9 : Calculs calendaires naïfs (`+ 30 jours`, fin de mois, 29 février)
- **Description** : Ajouter `30 * 86400` secondes pour calculer « + 1 mois » décale progressivement les dates d'échéance (mois de 28, 29 ou 31 jours), et `date.replace(month=date.month + 1)` lève une erreur ou saute un mois le 31 janvier ou le 29 février.
- **Exemple** :
  ```python
  # Plante si today = 31 janvier (31 février n'existe pas)
  next_billing = today.replace(month=today.month + 1)
  ```
- **Recette de détection** : chercher `86400`, `30 *`, `365`, `.replace(month=`, `.replace(year=`, `setMonth(` ou `getDate() + 30` dans les calculs d'abonnement, prorata ou échéances.
- **Faux positifs** : délai contractuel explicitement défini en nombre fixe de jours calendaires (« payable à 30 jours nets » → `timedelta(days=30)`).
- **Correctif minimal** : utiliser les fonctions calendrier dédiées (`dateutil.relativedelta(months=1)` en Python, gestion explicite du dernier jour du mois) pour les mois/années réels.

---

### 3. Motifs `grep` rapides de repérage

- **Types SQL flottants / divisions non gardées** : `grep -rnE '\b(FLOAT|REAL|DOUBLE|parseFloat)\b' .`
- **Arrondis et dates naïves** : `grep -rnE '(Math\.(round|floor)|\.toFixed\(|round\(|utcnow\(|date\.today\(|86400)' .`
- **Transitions d'état non gardées** : `grep -rnE '\.(status|state)\s*=' .`

## Ce que j'ai testé moi-même

- Exécution comparative le 2026-12-15 sur `python3`, `node v22.20.0` et `php` :
  - `python3` : `0.1 + 0.2 == 0.30000000000000004` ; `round(2.5) == 2` et `round(3.5) == 4` (*round half to even*) ; `round(1.005, 2) == 1.0`, alors que `Decimal("1.005").quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)` donne bien `1.01`.
  - `node v22.20.0` : `0.1 + 0.2 === 0.30000000000000004` ; `(1.005).toFixed(2) === "1.00"` ; `Math.round(1.005 * 100) / 100 === 1` ; `19.99 * 100 === 1998.9999999999998` (prouvant la perte de 1 centime si on utilise `Math.floor`).
  - `php` : `0.1 + 0.2 === 0.3` vaut `false` ; `round(1.005, 2)` donne `1.01` ; `bcadd("0.1", "0.2", 2)` donne `"0.30"`.
- Contrôle des motifs `grep` sur `lab/cas/Adama_traore-puissance-souscrite/projet/` (`T-16`) : `billingService.js:18-19` utilise correctement des centimes entiers et `Math.round`, évitant la perte de centimes, bien que la combinaison avec `discountRate` décimal mériterait une tolérance documentée si des centimes fractionnaires exacts étaient requis.

## Doutes et limites

- **Règle comptable légale vs règle logicielle** : certaines erreurs (arrondi par ligne vs arrondi global, remise avant vs après taxe, arrondi bancaire vs commercial) dépendent du régime fiscal ou du contrat client ; DeepAudit doit citer la formule exacte trouvée et indiquer la règle supposée (confiance *probable* si le cahier des charges métier n'est pas dans le dépôt).

## Droits

Reformulé intégralement, citations courtes uniquement.
- Documentations publiques consultées en ligne : Python 3 (`docs.python.org`), PHP Manual (`php.net`), PostgreSQL 19 (`postgresql.org`), MDN (`developer.mozilla.org`), `0.30000000000000004.com`.
