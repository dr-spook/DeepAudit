"use strict";

const test = require("node:test");
const assert = require("node:assert/strict");
const { createApp } = require("../src/app");

function startServer() {
  const app = createApp();
  return new Promise((resolve) => {
    const server = app.listen(0, () => {
      const { port } = server.address();
      resolve({ server, baseUrl: `http://127.0.0.1:${port}` });
    });
  });
}

test("GET /health répond ok", async () => {
  const { server, baseUrl } = await startServer();
  try {
    const res = await fetch(`${baseUrl}/health`);
    assert.equal(res.status, 200);
    const body = await res.json();
    assert.equal(body.status, "ok");
  } finally {
    server.close();
  }
});

test("GET et POST /api/tickets créent un ticket normal", async () => {
  const { server, baseUrl } = await startServer();
  try {
    const postRes = await fetch(`${baseUrl}/api/tickets`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ title: "Contrôle tableau TGBT", priority: "normal" }),
    });
    assert.equal(postRes.status, 201);
    const created = await postRes.json();
    assert.equal(created.ticket.title, "Contrôle tableau TGBT");

    const listRes = await fetch(`${baseUrl}/api/tickets`);
    assert.equal(listRes.status, 200);
    const listBody = await listRes.json();
    assert.equal(listBody.tickets.length, 3);
  } finally {
    server.close();
  }
});
