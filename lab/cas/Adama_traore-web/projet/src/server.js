"use strict";

const { loadConfig } = require("./config");
const { createApp } = require("./app");

const { port } = loadConfig();
const app = createApp();

app.listen(port, () => {
  console.log(`TicketMini listening on port ${port}`);
});
