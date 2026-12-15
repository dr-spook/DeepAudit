"use strict";

const { computeMonthlyInvoice } = require("./billingService");

let nextInvoiceId = 1000;

function finalizeInvoice(store, contractId, periodLabel) {
  const draft = computeMonthlyInvoice(store, contractId);
  const invoiceId = ++nextInvoiceId;
  const archived = {
    invoiceId,
    contractId,
    periodLabel,
    snapshotPowerKva: draft.powerKva,
    snapshotUnitRateCents: draft.unitRateCents,
    htCents: draft.htCents,
    ttcCents: draft.ttcCents,
  };
  store.archivedInvoices.set(invoiceId, archived);
  return archived;
}

function getArchivedInvoiceTotal(store, invoiceId) {
  const archived = store.archivedInvoices.get(invoiceId);
  if (!archived) {
    throw new Error(`Facture archivée introuvable: ${invoiceId}`);
  }
  return archived.ttcCents;
}

module.exports = {
  finalizeInvoice,
  getArchivedInvoiceTotal,
};
