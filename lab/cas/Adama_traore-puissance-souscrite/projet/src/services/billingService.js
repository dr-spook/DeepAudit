"use strict";

const { getKvaMonthlyRateCents } = require("./tariffService");

const DEFAULT_DISCOUNT_RATE = 0.05;

function computeMonthlyInvoice(store, contractId) {
  const contract = store.contracts.get(contractId);
  if (!contract) {
    throw new Error(`Contrat introuvable: ${contractId}`);
  }
  const unitRateCents = getKvaMonthlyRateCents(store, contract.planCode);
  const powerKva = contract.initialPowerKva;
  const discountRate = contract.discountRate || DEFAULT_DISCOUNT_RATE;
  const vatRate = contract.vatRate ?? 0.2;

  const grossCents = powerKva * unitRateCents;
  const htCents = Math.round(grossCents * (1 - discountRate));
  const ttcCents = Math.round(htCents * (1 + vatRate));

  return {
    contractId: contract.id,
    powerKva,
    unitRateCents,
    discountRate,
    vatRate,
    htCents,
    ttcCents,
  };
}

function getEffectivePowerFromHistory(store, subscriptionId) {
  const entries = store.powerHistory.filter((item) => item.subscriptionId === subscriptionId);
  if (entries.length === 0) {
    return null;
  }
  return entries[0].powerKva;
}

module.exports = {
  computeMonthlyInvoice,
  getEffectivePowerFromHistory,
};
