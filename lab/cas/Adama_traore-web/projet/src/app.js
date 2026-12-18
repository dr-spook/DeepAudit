"use strict";

const path = require("node:path");
const express = require("express");
const { createTicketsRouter } = require("./routes/tickets");
const { createInternalRouter } = require("./routes/internal");
const { createWebhooksRouter } = require("./routes/webhooks");

function createApp() {
  const app = express();
  const tickets = [
    { id: 1, title: "Remplacer disjoncteur B2", priority: "normal", status: "open" },
    { id: 2, title: "Brouillon devis client", priority: "normal", status: "draft" },
  ];

  app.use(express.json());
  app.use(express.static(path.join(__dirname, "..", "public")));

  app.get("/health", (_req, res) => {
    res.json({ status: "ok" });
  });

  app.use("/api/tickets", createTicketsRouter(tickets));
  app.use("/api/internal", createInternalRouter(tickets));
  app.use("/api/webhooks", createWebhooksRouter());

  return app;
}

module.exports = { createApp };
