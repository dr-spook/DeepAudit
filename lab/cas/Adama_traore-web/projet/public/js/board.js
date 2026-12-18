"use strict";

async function loadTickets() {
  const response = await fetch("/api/tickets");
  const data = await response.json();
  const list = document.getElementById("ticket-list");
  if (!list) return;
  list.innerHTML = "";
  for (const ticket of data.tickets) {
    const li = document.createElement("li");
    li.textContent = `#${ticket.id} — ${ticket.title} (${ticket.status})`;
    list.appendChild(li);
  }
}

document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("ticket-form");
  if (form) {
    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      const input = document.getElementById("title");
      await fetch("/api/tickets", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ title: input.value, priority: "normal" }),
      });
      input.value = "";
      await loadTickets();
    });
  }
  loadTickets();
});
