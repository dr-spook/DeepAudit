"use strict";

const crypto = require("node:crypto");
const express = require("express");
const { loadConfig } = require("../config");
const { formatTicketTitle, formatLegacyLabel } = require("../utils/formatter");

function createTicketsRouter(tickets) {
  const router = express.Router();

  router.get("/", (_req, res) => {
    res.json({ tickets });
  });

  router.post("/", (req, res) => {
    const title = formatTicketTitle(req.body && req.body.title);
    if (!title) {
      return res.status(400).json({ error: "Titre requis" });
    }
    const priority = req.body.priority === "urgent" ? "urgent" : "normal";
    if (priority === "urgent") {
      const { alertWebhookUrl } = loadConfig();
      if (!alertWebhookUrl) {
        return res.status(500).json({ error: "ALERT_WEBHOOK_URL non configurée" });
      }
    }
    const ticket = {
      id: tickets.length + 1,
      title,
      priority,
      status: "open",
    };
    tickets.push(ticket);
    return res.status(201).json({ ticket });
  });

  router.get("/export-v1", (_req, res) => {
    const lines = tickets.map((t) => `${t.id},${t.title},${t.status}`);
    res.type("text/plain").send(lines.join("\n"));
  });

  return router;
}

module.exports = { createTicketsRouter };
