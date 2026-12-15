"use strict";

const test = require("node:test");
const assert = require("node:assert/strict");

const { createStore } = require("../src/store");
const { createContract } = require("../src/services/contractService");
const { computeMonthlyInvoice } = require("../src/services/billingService");
const { finalizeInvoice, getArchivedInvoiceTotal } = require("../src/services/invoiceArchive");

test("calcule la facture initiale d'un contrat PRO 6 kVA", () => {
  const store = createStore();
  const contract = createContract(store, 1);
  const invoice = computeMonthlyInvoice(store, contract.id);

  assert.equal(invoice.powerKva, 6);
  assert.equal(invoice.htCents, 8550);
  assert.equal(invoice.ttcCents, 10260);
});

test("préserve la TVA à 0% pour un contrat exonéré", () => {
  const store = createStore();
  const contract = createContract(store, 1, { vatRate: 0 });
  const invoice = computeMonthlyInvoice(store, contract.id);

  assert.equal(invoice.vatRate, 0);
  assert.equal(invoice.ttcCents, invoice.htCents);
});

test("archive une facture finalisée avec son montant TTC figé", () => {
  const store = createStore();
  const contract = createContract(store, 1);
  const archived = finalizeInvoice(store, contract.id, "2026-01");

  assert.equal(getArchivedInvoiceTotal(store, archived.invoiceId), 10260);
});
