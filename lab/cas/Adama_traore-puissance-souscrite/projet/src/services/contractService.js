"use strict";

let nextContractId = 100;

function createContract(store, subscriptionId, options = {}) {
  const sub = store.subscriptions.get(subscriptionId);
  if (!sub) {
    throw new Error(`Abonnement introuvable: ${subscriptionId}`);
  }
  const id = ++nextContractId;
  const contract = {
    id,
    subscriptionId: sub.id,
    planCode: sub.planCode,
    initialPowerKva: sub.powerKva,
    discountRate: options.discountRate ?? 0.05,
    vatRate: options.vatRate ?? 0.2,
  };
  store.contracts.set(id, contract);
  return contract;
}

function updateSubscribedPower(store, subscriptionId, newPowerKva, changedAt = "2026-02-01") {
  const sub = store.subscriptions.get(subscriptionId);
  if (!sub) {
    throw new Error(`Abonnement introuvable: ${subscriptionId}`);
  }
  sub.powerKva = newPowerKva;
  store.powerHistory.push({
    subscriptionId,
    powerKva: newPowerKva,
    changedAt,
  });
  return sub;
}

function updateContractDiscount(store, contractId, discountRate) {
  const contract = store.contracts.get(contractId);
  if (!contract) {
    throw new Error(`Contrat introuvable: ${contractId}`);
  }
  contract.discountRate = discountRate;
  return contract;
}

module.exports = {
  createContract,
  updateSubscribedPower,
  updateContractDiscount,
};
