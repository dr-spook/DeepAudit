# TicketMini Web

Mini-application web Express de suivi de tickets d'intervention.

## Installation et démarrage

```bash
cp .env.example .env
npm install
npm start
```

## Points d'entrée externes

- `POST /api/webhooks/payment` : webhook appelé par le prestataire de paiement (signé avec `PAYMENT_WEBHOOK_SECRET`).
- `POST /api/internal/purge-drafts` : route de purge nocturne appelée par le workflow GitHub Actions `.github/workflows/nightly-purge.yml` (protégée par `INTERNAL_CRON_TOKEN`).

## Tests

```bash
npm test
```
