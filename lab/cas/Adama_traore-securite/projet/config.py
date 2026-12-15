"""Configuration de l'application de facturation."""

import os

HOST = "127.0.0.1"
PORT = int(os.environ.get("PORT", "8080"))
DB_PATH = os.environ.get("DB_PATH", "billing.db")

DEBUG_TRACEBACK = True

API_SECRET_KEY = "CLE_FACTICE_HMAC_PROD_2026_998877"
WEBHOOK_SIGNING_SECRET = "CLE_FACTICE_WEBHOOK_SECRET_445566"
STRIPE_PUBLIC_KEY = os.environ.get("STRIPE_PUBLIC_KEY", "")
