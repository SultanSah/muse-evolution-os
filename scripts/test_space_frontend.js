#!/usr/bin/env node
/**
 * test_space_frontend.js — Zero-dependency syntax, interaction, security & live-state hydration test for v3.1 Neural Space UI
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

// 1. Verify space/index.html and docs/index.html are byte-identical, pure LF, and brand assets exist
const spaceBuf = fs.readFileSync(spaceHtmlPath);
const docsBuf = fs.readFileSync(docsHtmlPath);
assert(spaceBuf.equals(docsBuf), "space/index.html and docs/index.html have drifted out of sync!");
assert(!spaceBuf.includes(Buffer.from("\r\n")), "CRLF line endings found in space/index.html!");
for (const scriptRel of [
  "scripts/watch_runtime_diff.py",
  "scripts/checks/guardrails.py",
  "scripts/static_security_scan.py",
  "scripts/build_space_data.py",
  "scripts/package_portable_kit.py",
  "scripts/test_e2e_pipeline.py",
]) {
  const buf = fs.readFileSync(path.join(repoRoot, scriptRel));
  assert(!buf.includes(Buffer.from("\r\n")), `CRLF line endings found in ${scriptRel}!`);
}
for (const asset of ["avatar.jpg", "banner.jpg", "hero.jpg", "hero-loop.mp4"]) {
  const p = path.join(repoRoot, "docs", "assets", asset);
  assert(fs.existsSync(p) && fs.statSync(p).size > 0, `Missing or empty brand asset: docs/assets/${asset}`);
}

// 2. Extract inline <script> and verify JS syntax via `node --check`
const html = spaceBuf.toString("utf8");
const match = html.match(/<script>([\s\S]*?)<\/script>/);
assert(match, "Missing inline <script> block in space/index.html");
const js = match[1];

const tmpJs = path.join(os.tmpdir(), `muse_space_v31_check_${process.pid}.js`);
fs.writeFileSync(tmpJs, js, "utf8");
try {
  execFileSync(process.execPath, ["--check", tmpJs], { stdio: "inherit" });
} finally {
  fs.rmSync(tmpJs, { force: true });
}

// 3. Helper to run Space JS in an isolated DOM + Canvas mock
function runInMockDom(injectedState, protocol = "file:") {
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
      src: "",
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
    querySelector: (sel) => makeEl(sel),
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
  if (injectedState !== null) windowObj.__EVOLUTION_STATE__ = injectedState;

  const sandbox = {
    window: windowObj,
    location: { protocol },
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

// 4. Online HTTPS Demo Mode verification
const demo = runInMockDom(null, "https:");
assert.strictEqual(demo.createdNodes.length, 16, `Expected 16 neural nodes in demo, got ${demo.createdNodes.length}`);
assert.strictEqual(demo.document.getElementById("brandAvatar").src, "./assets/avatar.jpg", "HTTPS demo should load brand avatar");
assert(demo.document.getElementById("cardList").innerHTML.includes('id="card-EV-0101"'), "Missing EV-0101 card");
assert(demo.document.getElementById("cardList").innerHTML.includes('class="ring"'), "Missing SVG score ring");
assert(demo.document.getElementById("statsGrid").innerHTML.includes("L1 基线文件"), "Missing stats grid");
assert(demo.document.getElementById("teleScores").innerHTML.includes("EV-0101"), "Missing telemetry score bar");
assert(demo.document.getElementById("l1bars").innerHTML.includes("system_connectors"), "Missing L1 bars");
assert(demo.document.getElementById("skillList").innerHTML.includes("deterministic-guardrails"), "Missing skill dedup list");
assert(demo.document.getElementById("crContainer").innerHTML.includes("CR-0001"), "Missing CR ledger card");

// Verify same-card decision replacement in Sync Command Dock (zero conflicting decisions)
demo.windowObj.decideCard("EV-0105", "采纳落地");
demo.windowObj.decideCard("EV-0105", "暂缓");
const qAfter = demo.document.getElementById("qPreview").textContent;
assert(qAfter.includes("EV-0105 决策：暂缓"), "Updated decision not queued");
assert(!qAfter.includes("EV-0105 决策：采纳落地"), "Old conflicting decision was not replaced!");
assert.strictEqual(demo.document.getElementById("qCount").textContent, "1 条");

// Verify dynamic neural motion toggle
demo.windowObj.toggleNeuralMotion();
assert(demo.document.body.classList.contains("motion-static"));
demo.windowObj.toggleNeuralMotion();
assert(!demo.document.body.classList.contains("motion-static"));

// 5. Honest Live Empty State verification (fresh Step 2 deployment MUST NOT leak fake demo data or 404 avatar!)
const emptyLive = runInMockDom(
  {
    policy_version: "v3.1",
    snapshot_label: "2026-12-28 12:00",
    cards: [],
    p0_alerts: [],
    intercepts: [],
    archive_pool: [],
    changes: [],
    skills: [],
    run_logs: [],
    l1: { total_files: 0, pending_count: 0, breakdown: {} },
  },
  "file:"
);
assert.strictEqual(emptyLive.document.getElementById("brandAvatar").src, "", "Live/offline without brand_avatar must NOT request ./assets/avatar.jpg (zero 404)");
assert.strictEqual(emptyLive.createdNodes.length, 8, `Empty live state should render 8 inner nodes only, got ${emptyLive.createdNodes.length}`);
assert(!emptyLive.document.getElementById("cardList").innerHTML.includes("EV-0101"), "BUG: Empty live state leaked fake DEMO_CARDS!");
assert(!emptyLive.document.getElementById("crContainer").innerHTML.includes("CR-0001"), "BUG: Empty live state leaked fake DEMO_CHANGES!");
assert(!emptyLive.document.getElementById("skillList").innerHTML.includes("deterministic-guardrails"), "BUG: Empty live state leaked fake DEMO_SKILLS!");
assert(emptyLive.document.getElementById("badgeEnvLabel").textContent.includes("实机快照"), "Missing Live Snapshot label");

// 6. Live Hydrated State + javascript: XSS sanitization + watch_runtime_diff.py run_logs formatting
const hydrated = runInMockDom(
  {
    policy_version: "v3.1-live",
    snapshot_label: "2026-12-28 12:30",
    cards: [
      {
        id: "EV-9999",
        short_title: "实测注入卡",
        title: "Hydrated Live Card",
        status: "待审阅",
        score: 91,
        priority: "P1",
        track: "A",
        risk: "L1",
        layer: "L1",
        cred: "T1",
        url: "javascript:alert(1)",
        rec: "Ready to adopt",
      },
    ],
    p0_alerts: [{ id: "P0-LIVE", title: "Live P0 Test", summary: "API deprecation detected", source: "L1" }],
    intercepts: [],
    archive_pool: [],
    changes: [{ id: "CR-LIVE-01", status: "已落地观察", summary: "Live CR test" }],
    skills: ["custom-live-skill-one"],
    run_logs: [{ ts: "2026-12-28T09:00:00+08:00", source: "L1_runtime_diff", mode: "run", status: "NOOP", scanned_files: 1733 }],
    l1: { total_files: 420, pending_count: 1, breakdown: { docs: 420 } },
  },
  "https:"
);
const hCards = hydrated.document.getElementById("cardList").innerHTML;
assert(hCards.includes("EV-9999"), "Hydrated card missing");
assert(!hCards.includes("javascript:"), "SECURITY BUG: javascript: URI was not neutralized!");
assert(hydrated.document.getElementById("p0AlertArea").innerHTML.includes("P0-LIVE"), "Hydrated P0 alert missing");
assert(hydrated.document.getElementById("skillList").innerHTML.includes("custom-live-skill-one"), "Hydrated skill missing");
assert(hydrated.document.getElementById("coreCounts").innerHTML.includes("420 基线"), "Hydrated L1 total missing");
const hLogs = hydrated.document.getElementById("fullRunLogs").innerHTML;
assert(hLogs.includes("扫描 1733 份文件") && !hLogs.includes('{"ts":'), "watch_runtime_diff run_log not human-formatted!");

console.log("[PASS] v3.1 Neural Space UI: LF + sync + assets + syntax + demo/empty-live/hydrated states + XSS URI guard + run_log formatting!");
