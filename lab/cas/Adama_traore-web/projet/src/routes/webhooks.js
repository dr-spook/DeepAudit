"use strict";

const express = require("express");
const { loadConfig } = require("../config");

function handlePaymentSucceeded(payload) {
  return { processed: true, action: "activated", invoiceId: payload.invoiceId || null };
}

function handlePaymentFailed(payload) {
  return { processed: true, action: "suspended", invoiceId: payload.invoiceId || null };
}

const eventHandlers = {
  "payment.succeeded": handlePaymentSucceeded,
  "payment.failed": handlePaymentFailed,
};

function createWebhooksRouter() {
  const router = express.Router();

  router.post("/payment", (req, res) => {
    const { paymentWebhookSecret } = loadConfig();
    if (paymentWebhookSecret && req.headers["x-webhook-secret"] !== paymentWebhookSecret) {
      return res.status(401).json({ error: "Signature webhook invalide" });
    }
    const eventType = req.body && req.body.type;
    const handler = eventHandlers[eventType];
    if (!handler) {
      return res.status(400).json({ error: "Événement inconnu" });
    }
    return res.json(handler(req.body));
  });

  return router;
}

module.exports = { createWebhooksRouter };
