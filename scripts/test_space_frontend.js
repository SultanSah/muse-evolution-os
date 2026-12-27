#!/usr/bin/env node
/**
 * test_space_frontend.js — Zero-dependency syntax & interaction smoke test for space/index.html
 */
"use strict";

const fs = require("fs");
const path = require("path");
const vm = require("vm");
const assert = require("assert");
const { execFileSync } = require("child_process");
const os = require("os");

const repoRoot = path.resolve(__dirname, "..");
const spaceHtmlPath = path.join(repoRoot, "space", "index.html");
const docsHtmlPath = path.join(repoRoot, "docs", "index.html");

// 1. Verify space/index.html and docs/index.html stay byte-identical and brand assets exist
const spaceBuf = fs.readFileSync(spaceHtmlPath);
const docsBuf = fs.readFileSync(docsHtmlPath);
assert(spaceBuf.equals(docsBuf), "space/index.html and docs/index.html have drifted out of sync!");
for (const asset of ["avatar.jpg", "banner.jpg", "hero.jpg", "hero-loop.mp4"]) {
  const p = path.join(repoRoot, "docs", "assets", asset);
  assert(fs.existsSync(p) && fs.statSync(p).size > 0, `Missing or empty brand asset: docs/assets/${asset}`);
}

// 2. Extract inline <script> and verify syntax via `node --check`
const html = spaceBuf.toString("utf8");
const match = html.match(/<script>([\s\S]*?)<\/script>/);
assert(match, "Missing inline <script> block in space/index.html");
const js = match[1];

const tmpJs = path.join(os.tmpdir(), `muse_space_check_${process.pid}.js`);
fs.writeFileSync(tmpJs, js, "utf8");
try {
  execFileSync(process.execPath, ["--check", tmpJs], { stdio: "inherit" });
} finally {
  fs.rmSync(tmpJs, { force: true });
}

// 3. DOM-mock interaction smoke test
const elements = new Map();
const initialValues = {
  searchInput: "",
  layerFilter: "ALL",
  trackFilter: "ALL",
  riskFilter: "ALL",
  sortSelect: "score_desc",
  dropinInput: "https://github.com/example/mcp-skill-audit",
  dropinType: "URL",
  dropinTrack: "B",
};

function makeEl(id, val = "") {
  const classes = new Set();
  return {
    id,
    value: val,
    innerHTML: "",
    textContent: "",
    dataset: {},
    classList: {
      add: (c) => classes.add(c),
      remove: (c) => classes.delete(c),
      toggle: (c, f) =>
        f === undefined
          ? classes.has(c)
            ? classes.delete(c)
            : classes.add(c)
          : f
          ? classes.add(c)
          : classes.delete(c),
      contains: (c) => classes.has(c),
    },
    scrollIntoView: () => {},
    focus: () => {},
    play: () => Promise.resolve(),
    pause: () => {},
  };
}

const document = {
  getElementById(id) {
    if (!elements.has(id)) elements.set(id, makeEl(id, initialValues[id] || ""));
    return elements.get(id);
  },
  querySelectorAll() {
    return [];
  },
};

const sandbox = {
  window: {
    matchMedia: () => ({ matches: false }),
  },
  document,
  console,
  setTimeout: () => 1,
  clearTimeout: () => {},
  structuredClone,
  Date,
  Math,
  JSON,
  Set,
  Array,
  String,
  parseInt,
};

vm.createContext(sandbox);
vm.runInContext(js, sandbox);

// Verify all 7 views populated
assert(document.getElementById("proposalList").innerHTML.includes('id="card-EV-0001"'), "Initial render missing EV-0001");
assert(document.getElementById("p0AlertContainer").innerHTML.includes("P0-20261227-01"), "P0 alert missing");
assert(document.getElementById("sourcesTable").innerHTML.includes("SRC-L1"), "Sources view missing");
assert(document.getElementById("policyContent").innerHTML.includes("v2.0"), "Policy view missing");
assert(document.getElementById("crList").innerHTML.includes("CR-0001"), "CR ledger missing");
assert(document.getElementById("endogenousList").innerHTML.includes("INT-01"), "Endogenous lab missing");
assert(document.getElementById("fleetList").innerHTML.includes("PKG-01"), "Fleet view missing");

// Verify pinned-status micro-interaction (card stays in place under active filter until re-applied)
vm.runInContext('decideCard("EV-0001", "ADOPT", "采纳与验证中")', sandbox);
assert(document.getElementById("proposalList").innerHTML.includes('id="card-EV-0001"'), "EV-0001 jumped away immediately instead of staying pinned!");
assert(document.getElementById("staleFilterHint").classList.contains("show"), "Stale filter hint did not appear!");
assert(document.getElementById("syncCmdPreview").textContent.includes("EV-0001=ADOPT"), "Sync dock missing ADOPT command!");

vm.runInContext("reapplyStatusFilter()", sandbox);
assert(!document.getElementById("proposalList").innerHTML.includes('id="card-EV-0001"'), "EV-0001 should clear after re-applying filter!");

// Verify drop-in, rollback, endogenous promotion & pruning batch commands
vm.runInContext('submitDropIn(); queueRollback("CR-0001"); convertEndogenous("INT-01"); queuePrune(1);', sandbox);
const cmd = document.getElementById("syncCmdPreview").textContent;
assert(cmd.includes("L5_DROP_IN"), "Drop-in command missing");
assert(cmd.includes("ROLLBACK_CR CR-0001"), "Rollback command missing");
assert(cmd.includes("PROMOTE_ENDOGENOUS INT-01"), "Endogenous command missing");
assert(cmd.includes("APPROVE_PRUNE"), "Pruning command missing");

// Verify ambient motion toggle works cleanly
vm.runInContext("toggleAmbientMotion()", sandbox);
assert(document.getElementById("motionToggleBtn").textContent.includes("静态"), "Motion toggle did not switch to static!");
vm.runInContext("toggleAmbientMotion()", sandbox);
assert(document.getElementById("motionToggleBtn").textContent.includes("动态"), "Motion toggle did not switch back to animated!");

console.log("[PASS] Space HTML sync + brand assets + JS syntax + 7-view render + pinned-status & motion toggle tests passed!");
