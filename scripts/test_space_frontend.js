#!/usr/bin/env node
/**
 * test_space_frontend.js — Zero-dependency syntax, interaction & state-hydration test for v3.0 Neural Space UI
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

// 1. Verify space/index.html and docs/index.html are byte-identical and brand assets exist
const spaceBuf = fs.readFileSync(spaceHtmlPath);
const docsBuf = fs.readFileSync(docsHtmlPath);
assert(spaceBuf.equals(docsBuf), "space/index.html and docs/index.html have drifted out of sync!");
for (const asset of ["avatar.jpg", "banner.jpg", "hero.jpg", "hero-loop.mp4"]) {
  const p = path.join(repoRoot, "docs", "assets", asset);
  assert(fs.existsSync(p) && fs.statSync(p).size > 0, `Missing or empty brand asset: docs/assets/${asset}`);
}

// 2. Extract inline <script> and verify JS syntax via `node --check`
const html = spaceBuf.toString("utf8");
const match = html.match(/<script>([\s\S]*?)<\/script>/);
assert(match, "Missing inline <script> block in space/index.html");
const js = match[1];

const tmpJs = path.join(os.tmpdir(), `muse_space_v3_check_${process.pid}.js`);
fs.writeFileSync(tmpJs, js, "utf8");
try {
  execFileSync(process.execPath, ["--check", tmpJs], { stdio: "inherit" });
} finally {
  fs.rmSync(tmpJs, { force: true });
}

// 3. Helper to run space JS in an isolated DOM + Canvas mock
function runInMockDom(injectedState) {
  const elements = new Map();
  const createdNodes = [];
  const noop = () => {};

  function makeClassList() {
    const classes = new Set();
    return {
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
    };
  }

  function makeCanvasCtx() {
    return {
      setTransform: noop,
      clearRect: noop,
      beginPath: noop,
      arc: noop,
      ellipse: noop,
      moveTo: noop,
      lineTo: noop,
      quadraticCurveTo: noop,
      stroke: noop,
      fill: noop,
      setLineDash: noop,
      createRadialGradient: () => ({ addColorStop: noop }),
    };
  }

  function makeEl(id = "") {
    const attrs = {};
    const children = [];
    const el = {
      id,
      value: id === "feed" ? "https://github.com/example/agent-guardrail" : "",
      innerHTML: "",
      textContent: "",
      title: "",
      hidden: false,
      disabled: false,
      offsetWidth: 100,
      offsetHeight: 500,
      style: {},
      dataset: {},
      children,
      classList: makeClassList(),
      addEventListener: noop,
      setAttribute: (k, v) => {
        attrs[k] = String(v);
      },
      getAttribute: (k) => attrs[k] || "",
      hasAttribute: (k) => Object.prototype.hasOwnProperty.call(attrs, k),
      appendChild: (child) => {
        children.push(child);
        if (id === "nodes") createdNodes.push(child);
        return child;
      },
      removeChild: (child) => {
        const idx = children.indexOf(child);
        if (idx >= 0) children.splice(idx, 1);
      },
      querySelector: () => null,
      querySelectorAll: () => [],
      getBoundingClientRect: () => ({ left: 0, top: 0, width: 1100, height: 486, bottom: 486 }),
      getContext: () => makeCanvasCtx(),
      scrollIntoView: noop,
      focus: noop,
      select: noop,
    };
    return el;
  }

  const bodyEl = makeEl("body");
  const document = {
    hidden: false,
    body: bodyEl,
    getElementById(id) {
      if (!elements.has(id)) elements.set(id, makeEl(id));
      return elements.get(id);
    },
    createElement: (tag) => makeEl(tag),
    querySelector: (sel) => {
      if (sel.startsWith('[data-recur=')) return makeEl(sel);
      return makeEl(sel);
    },
    querySelectorAll: () => [],
    addEventListener: noop,
    execCommand: () => true,
  };

  const windowObj = {
    innerWidth: 1280,
    innerHeight: 900,
    devicePixelRatio: 1,
    scrollY: 0,
    scrollTo: noop,
    matchMedia: () => ({ matches: false }),
    addEventListener: noop,
  };
  if (injectedState) windowObj.__EVOLUTION_STATE__ = injectedState;

  const sandbox = {
    window: windowObj,
    document,
    console,
    performance: { now: () => 1000 },
    setTimeout: () => 1,
    clearTimeout: noop,
    setInterval: () => 1,
    clearInterval: noop,
    requestAnimationFrame: () => 1,
    cancelAnimationFrame: noop,
    Intl,
    Date,
    Math,
    JSON,
    Set,
    Array,
    Object,
    String,
    Number,
    parseInt,
  };

  vm.createContext(sandbox);
  vm.runInContext(js, sandbox);
  return { sandbox, document, createdNodes, windowObj };
}

// 4. Default universal demo verification
const demo = runInMockDom(null);
assert.strictEqual(demo.createdNodes.length, 16, `Expected 16 neural orbital nodes, got ${demo.createdNodes.length}`);
assert(demo.document.getElementById("cardList").innerHTML.includes('id="card-EV-0101"'), "Missing EV-0101 card");
assert(demo.document.getElementById("cardList").innerHTML.includes('class="ring"'), "Missing SVG score ring");
assert(demo.document.getElementById("statsGrid").innerHTML.includes("L1 基线文件"), "Missing stats grid");
assert(demo.document.getElementById("teleScores").innerHTML.includes("EV-0101"), "Missing telemetry score bar");
assert(demo.document.getElementById("teleIntercepts").innerHTML.includes("既有机制同等或更强"), "Missing telemetry intercepts");
assert(demo.document.getElementById("l1bars").innerHTML.includes("system_connectors"), "Missing L1 bars");
assert(demo.document.getElementById("layerGrid").innerHTML.includes('id="layer-L1"'), "Missing L1-L6 layers");
assert(demo.document.getElementById("skillList").innerHTML.includes("deterministic-guardrails"), "Missing skill dedup list");
assert(demo.document.getElementById("crContainer").innerHTML.includes("CR-0001"), "Missing CR ledger card");

// Verify same-card decision replacement in Sync Command Dock (no conflicting decisions!)
demo.windowObj.decideCard("EV-0105", "采纳落地");
assert(demo.document.getElementById("qPreview").textContent.includes("EV-0105 决策：采纳落地"), "Decision not queued");
demo.windowObj.decideCard("EV-0105", "暂缓");
const qAfter = demo.document.getElementById("qPreview").textContent;
assert(qAfter.includes("EV-0105 决策：暂缓"), "Updated decision not queued");
assert(!qAfter.includes("EV-0105 决策：采纳落地"), "Old conflicting decision for EV-0105 was not replaced!");
assert.strictEqual(demo.document.getElementById("qCount").textContent, "1 条", "Queue count should remain 1 after replacing same card");

// Verify dynamic neural motion toggle
demo.windowObj.toggleNeuralMotion();
assert(demo.document.body.classList.contains("motion-static"), "Static mode class missing");
assert(demo.document.getElementById("btnMotion").textContent.includes("静态"), "Motion button label did not switch to static");
demo.windowObj.toggleNeuralMotion();
assert(!demo.document.body.classList.contains("motion-static"), "Static mode class did not clear");
assert(demo.document.getElementById("btnMotion").textContent.includes("开"), "Motion button label did not switch back to on");

// 5. Verify window.__EVOLUTION_STATE__ hydration (real build_space_data.py output)
const hydrated = runInMockDom({
  policy_version: "v3.0-live",
  snapshot_label: "2026-12-27 23:40",
  cards: [
    {
      id: "EV-9999",
      short_title: "实测注入卡",
      title: "Hydrated Live Proposal Card",
      status: "待审阅",
      score: 91,
      priority: "P1",
      track: "A",
      risk: "L1",
      layer: "L1",
      cred: "T1",
      url: "https://example.com",
      rec: "Ready to adopt",
    },
  ],
  p0_alerts: [{ id: "P0-LIVE", title: "Live P0 Test", summary: "API deprecation detected", source: "L1" }],
  intercepts: [],
  archive_pool: [],
  changes: [{ id: "CR-LIVE-01", status: "已落地观察", summary: "Live CR test" }],
  skills: ["custom-live-skill-one", "custom-live-skill-two"],
  l1: { total_files: 420, pending_count: 1, breakdown: { docs: 420 } },
});
assert(hydrated.document.getElementById("cardList").innerHTML.includes("EV-9999"), "Hydrated card missing");
assert(hydrated.document.getElementById("p0AlertArea").innerHTML.includes("P0-LIVE"), "Hydrated P0 alert missing");
assert(hydrated.document.getElementById("skillList").innerHTML.includes("custom-live-skill-one"), "Hydrated skill missing");
assert(hydrated.document.getElementById("coreCounts").innerHTML.includes("420 基线"), "Hydrated L1 total missing");

console.log("[PASS] v3.0 Neural Space UI: HTML sync + assets + syntax + 16 nodes + SVG rings + conflict-free queue + motion toggle + live state hydration!");
