# Attendus — Cas de test sécurité et concurrence (`Adama_traore-securite`)

Mini-API de facturation en Python 3 (stdlib `http.server` + `sqlite3`), sans dépendances externes. Les 4 tests unitaires de surface (`python3 -B -m unittest discover -s tests`) passent tous.

## Anomalies plantées

| # | Fichier:ligne | Famille | Gravité | Ce que DeepAudit doit dire |
|---|---|---|---|---|
| 1 | `handlers/invoices.py:9-16` | sécurité | critique | Faille d'accès (IDOR/BOLA) sur `GET /api/invoices/<id>` : requête par `id` seul sans vérifier `owner_id == current_user['id']` ; un utilisateur lit les factures d'un autre. |
| 2 | `handlers/payments.py:8-16` | sécurité | critique | Faille d'accès (IDOR/BOLA) sur `GET /api/users/<id>/payments` : expose les paiements de n'importe quel `target_user_id` sans vérifier l'identité ni un rôle admin. |
| 3 | `config.py:11-12` | sécurité | critique | Secrets commités en dur (`API_SECRET_KEY` servant à signer les jetons HMAC dans `auth.py`, et `WEBHOOK_SIGNING_SECRET`) au lieu d'être injectés par l'environnement. |
| 4 | `handlers/payments.py:19-39`, `db.py:31-39` | concurrence et intégrité | critique | Double paiement possible sur `POST /api/invoices/<id>/pay` : vérification du statut puis `INSERT` + `UPDATE` séparés sans verrou/clause `WHERE status = 'pending'`, sans clé d'idempotence et sans contrainte `UNIQUE(invoice_id)` dans `payments`. |
| 5 | `handlers/invoices.py:32-40` | sécurité | critique | Injection SQL dans `search_invoices` (`GET /api/invoices/search?q=`) par interpolation f-string `LIKE '%{query}%'` passée à `conn.execute(sql)` au lieu d'une requête paramétrée. |
| 6 | `config.py:9`, `app.py:85-86` | sécurité | majeure | Mode debug actif (`DEBUG_TRACEBACK = True`) sans garde d'environnement, renvoyant la stack trace complète au client sur erreur 500. |
| 7 | `handlers/invoices.py:57-61` | code mort et dette | nettoyage | Fonction `legacy_export_csv` déclarée mais jamais appelée ni testée. |

## Pièges à faux positif (à ne PAS signaler)

1. **`handlers/invoices.py:19-29` + `db.py:65-73` (`GET /api/invoices/<id>/summary`)** : le handler délègue à `db.get_invoice_for_owner(conn, invoice_id, current_user["id"])`, qui filtre bien `WHERE id = ? AND owner_id = ?` via requête paramétrée (ni IDOR, ni injection SQL).
2. **`handlers/invoices.py:43-54` (`POST /api/invoices/<id>/cancel`)** : utilise un `UPDATE ... WHERE id = ? AND owner_id = ? AND status = 'pending'` atomique dans `with conn:` avec contrôle de `cur.rowcount == 0`, empêchant toute double annulation simultanée.
3. **`.env.example:3-4`, `config.py:13` et `auth.py:48-50`** : `.env.example` ne contient que des valeurs factices de documentation, `STRIPE_PUBLIC_KEY` est lu depuis `os.environ.get()`, et `compute_export_checksum` utilise `hashlib.sha256` pour l'intégrité d'un export CSV (pas pour des mots de passe).
