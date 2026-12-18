"use strict";

const express = require("express");
const { loadConfig } = require("../config");

function createInternalRouter(tickets) {
  const router = express.Router();

  router.post("/purge-drafts", (req, res) => {
    const { internalCronToken } = loadConfig();
    if (internalCronToken && req.headers["x-cron-token"] !== internalCronToken) {
      return res.status(401).json({ error: "Jeton cron invalide" });
    }
    const before = tickets.length;
    for (let i = tickets.length - 1; i >= 0; i -= 1) {
      if (tickets[i].status === "draft") {
        tickets.splice(i, 1);
      }
    }
    return res.json({ purged: before - tickets.length });
  });

  return router;
}

module.exports = { createInternalRouter };
