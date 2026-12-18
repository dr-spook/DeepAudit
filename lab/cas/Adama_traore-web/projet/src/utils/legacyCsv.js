"use strict";

/**
 * Générateur d'export CSV v1 abandonné après la refonte JSON.
 * @param {Array<{ id: number, title: string, status: string }>} tickets
 * @returns {string}
 */
function buildLegacyCsv(tickets) {
  const header = "id;title;status";
  const rows = tickets.map((t) => `${t.id};${t.title};${t.status}`);
  return [header, ...rows].join("\n");
}

module.exports = { buildLegacyCsv };
