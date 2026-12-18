"use strict";

/**
 * Configuration applicative lue depuis l'environnement.
 * @returns {{ port: number, paymentWebhookSecret: string, internalCronToken: string, alertWebhookUrl: string | undefined }}
 */
function loadConfig() {
  return {
    port: Number(process.env.PORT) || 3000,
    paymentWebhookSecret: process.env.PAYMENT_WEBHOOK_SECRET || "",
    internalCronToken: process.env.INTERNAL_CRON_TOKEN || "",
    alertWebhookUrl: process.env.ALERT_WEBHOOK_URL,
  };
}

module.exports = { loadConfig };
