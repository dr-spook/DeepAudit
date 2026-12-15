"use strict";

function createStore() {
  return {
    subscriptions: new Map([
      [1, { id: 1, customerName: "Atelier Nord", planCode: "PRO", powerKva: 6 }],
    ]),
    contracts: new Map(),
    powerHistory: [
      { subscriptionId: 1, powerKva: 6, changedAt: "2026-01-01" },
    ],
    tariffs: new Map([
      ["PRO", { planCode: "PRO", monthlyKvaRateCents: 1500 }],
      ["BASE", { planCode: "BASE", monthlyKvaRateCents: 1200 }],
    ]),
    archivedInvoices: new Map(),
  };
}

module.exports = { createStore };
