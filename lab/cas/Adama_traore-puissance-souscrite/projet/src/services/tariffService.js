"use strict";

const tariffCache = new Map();

function getKvaMonthlyRateCents(store, planCode) {
  if (tariffCache.has(planCode)) {
    return tariffCache.get(planCode);
  }
  const tariff = store.tariffs.get(planCode);
  if (!tariff) {
    throw new Error(`Tarif introuvable: ${planCode}`);
  }
  tariffCache.set(planCode, tariff.monthlyKvaRateCents);
  return tariff.monthlyKvaRateCents;
}

function updatePlanTariff(store, planCode, newRateCents) {
  const tariff = store.tariffs.get(planCode);
  if (!tariff) {
    throw new Error(`Tarif introuvable: ${planCode}`);
  }
  tariff.monthlyKvaRateCents = newRateCents;
}

module.exports = {
  getKvaMonthlyRateCents,
  updatePlanTariff,
};
