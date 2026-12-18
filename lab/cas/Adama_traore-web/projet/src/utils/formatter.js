"use strict";

/**
 * Normalise le titre d'un ticket.
 * @param {string} title
 * @returns {string}
 */
function formatTicketTitle(title) {
  return String(title || "").trim();
}

/**
 * Ancien formateur conservé sans usage réel.
 * @param {number|string} id
 * @returns {string}
 */
function formatLegacyLabel(id) {
  return `LEGACY-#${id}`;
}

module.exports = { formatTicketTitle, formatLegacyLabel };
