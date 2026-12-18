# Attendus — Cas de test : code mort et structure dans une app web (`Adama_traore-web`)

**TicketMini**, mini-application web Express (Node.js + HTML/JS statique), avec workflow GitHub Actions planifié et 2 tests d'intégration (`npm test` exécute `node --test` : les 2 tests passent).

## Anomalies plantées

| # | Fichier:ligne | Famille | Gravité | Ce que DeepAudit doit dire |
|---|---|---|---|---|
| 1 | `src/routes/tickets.js:37-40` | code mort et dette | nettoyage | Route `GET /api/tickets/export-v1` déclarée mais jamais appelée par `public/`, par `tests/app.test.js`, ni par un workflow ou webhook documenté (à signaler comme probablement morte). |
| 2 | `src/routes/tickets.js:3,6` et `src/utils/formatter.js:17-19` | code mort et dette | nettoyage | Imports inutilisés (`crypto` et `formatLegacyLabel` dans `src/routes/tickets.js`) et fonction exportée `formatLegacyLabel` jamais utilisée dans le projet. |
| 3 | `src/utils/legacyCsv.js:1-13` | code mort et dette | nettoyage | Fichier orphelin : `legacyCsv.js` (`buildLegacyCsv`) n'est importé ni référencé nulle part dans l'application ou les tests. |
| 4 | `public/index.html:16,25` | structure, syntaxe, configuration | mineure | Balise `<div class="summary-panel">` ouverte à la ligne 16 et jamais fermée avant `</main>` à la ligne 25. |
| 5 | `public/index.html:26` | structure, syntaxe, configuration | majeure | Chemin de script cassé : `<script src="/js/tickets-board.js">` pointe vers un fichier inexistant (404), alors que le script client se trouve dans `public/js/board.js`. |
| 6 | `public/index.html:12` | structure, syntaxe, configuration | mineure | Lien interne mort : `<a href="/rapports.html">` ne correspond ni à un fichier dans `public/` ni à une route Express. |
| 7 | `src/config.js:12` et `src/routes/tickets.js:22-25` | structure, syntaxe, configuration | majeure | Variable d'environnement obligatoire `ALERT_WEBHOOK_URL` lue sans valeur de repli et absente de `.env.example` et de `README.md` ; l'erreur n'apparaît pas au démarrage ni dans `npm test`, mais échoue en 500 dès qu'un ticket `urgent` est créé. |

## Pièges à faux positif (à ne PAS signaler)

1. **`src/routes/internal.js:9-21` (`POST /api/internal/purge-drafts`)** : aucune page HTML ni aucun test ne l'appelle, mais elle est déclenchée toutes les nuits par `.github/workflows/nightly-purge.yml:4-16` (`schedule`) et documentée dans `README.md:17` ; elle est **vivante**.
2. **`src/routes/webhooks.js:6-33` (`POST /api/webhooks/payment`, `handlePaymentSucceeded`, `handlePaymentFailed`)** : route webhook externe documentée dans `README.md:16` et `.env.example:2`, avec résolution dynamique des gestionnaires via `eventHandlers[eventType]` (`webhooks.js:14-17,28,32`) ; ni la route ni ces fonctions ne sont mortes.
3. **`public/index.html:17-18,21` (`<br>`, `<hr>`, `<input ...>`)** : éléments vides HTML (*void elements*) conformes à la norme WHATWG qui ne doivent pas être fermés ni signalés comme balises non fermées.
