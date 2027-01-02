#!/usr/bin/env node
/**
 * test_space_frontend.js — Zero-dependency syntax, dual-theme, Ctrl+K, XSS & live-state hydration test for v4.0 Neural Space UI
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

// 1. Verify space/index.html and docs/index.html are byte-identical, pure LF, and all scripts/hooks have pure LF
const spaceBuf = fs.readFileSync(spaceHtmlPath);
const docsBuf = fs.readFileSync(docsHtmlPath);
assert(spaceBuf.equals(docsBuf), "space/index.html and docs/index.html have drifted out of sync!");
assert(!spaceBuf.includes(Buffer.from("\r\n")), "CRLF line endings found in space/index.html!");
for (const rel of [
  "policy/EXECUTION_CHARTER.md",
  "policy/SURVIVAL_KERNEL.md",
  "scripts/evo.py",
  "scripts/think_engine.py",
  "scripts/skill_lock.py",
  "scripts/watch_runtime_diff.py",
  "scripts/checks/guardrails.py",
  "scripts/static_security_scan.py",
  "scripts/build_space_data.py",
  "scripts/doctor.py",
  "scripts/package_portable_kit.py",
  "scripts/test_e2e_pipeline.py",
  "decision_bridge/bridge.py",
  "decision_bridge/strategy.py",
  "decision_bridge/store.py",
  "decision_bridge/test_bridge.py",
  "ops/muse-hook/evolution-l1-hook.sh",
  "ops/muse-hook/evolution-guardrails-hook.sh",
]) {
  const buf = fs.readFileSync(path.join(repoRoot, rel));
  assert(!buf.includes(Buffer.from("\r\n")), `CRLF line endings found in ${rel}!`);
}
for (const asset of ["avatar.jpg", "banner.jpg", "hero.jpg", "hero-loop.mp4"]) {
  const p = path.join(repoRoot, "docs", "assets", asset);
  assert(fs.existsSync(p) && fs.statSync(p).size > 0, `Missing or empty brand asset: docs/assets/${asset}`);
}

// 2. Extract inline <script> and verify JS syntax via `node --check` + minimal single-row header guards
const html = spaceBuf.toString("utf8");
assert(!html.includes("cmd-sub"), "Header must remain minimal without any cmd-sub text/CSS residue!");
assert(html.includes('id="btnSealLock"'), "Missing 1-click seal-kernel + skill-lock button in Tab 5!");
assert(html.includes("display:flex;flex-wrap:nowrap;align-items:center;gap:8px;margin-top:9px"), "Header badges must stay in a single horizontal row!");
const match = html.match(/<script>([\s\S]*?)<\/script>/);
assert(match, "Missing inline <script> block in space/index.html");
const js = match[1];

const tmpJs = path.join(os.tmpdir(), `muse_space_v40_check_${process.pid}.js`);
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
  const docAttrs = { "data-theme": "dark" };
  const store = {};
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
    return {
      id,
      src: "",
      value:
        id === "feed"
          ? "https://github.com/example/agent-guardrail"
          : id === "bayesPrior"
          ? "50"
          : id === "bayesLh"
          ? "80"
          : id === "bayesFp"
          ? "20"
          : "",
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
      setAttribute: (k, v) => { attrs[k] = String(v); },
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
      getBoundingClientRect: () => ({ left: 0, top: 0, width: 1100, height: 422, bottom: 422 }),
      getContext: () => makeCanvasCtx(),
      scrollIntoView: noop,
      focus: noop,
      select: noop,
    };
  }

  const bodyEl = makeEl("body");
  const document = {
    hidden: false,
    body: bodyEl,
    documentElement: {
      setAttribute: (k, v) => { docAttrs[k] = String(v); },
      getAttribute: (k) => docAttrs[k] || "",
    },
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
    innerHeight: 800,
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
    localStorage: {
      getItem: (k) => store[k] || null,
      setItem: (k, v) => { store[k] = String(v); },
    },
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
  return { sandbox, document, createdNodes, windowObj, docAttrs, store };
}

// 4. Online HTTPS Demo Mode + Dual-Theme + Ctrl+K verification
const demo = runInMockDom(null, "https:");
assert.strictEqual(demo.createdNodes.length, 16, `Expected 16 neural nodes in demo, got ${demo.createdNodes.length}`);
assert.strictEqual(demo.document.getElementById("brandAvatar").src, "./assets/avatar.jpg", "HTTPS demo should load brand avatar");
assert(demo.document.getElementById("cardList").innerHTML.includes('class="ba-grid"'), "Missing Before/After comparison grid");
assert(demo.document.getElementById("cardList").innerHTML.includes('class="ring"'), "Missing SVG score ring");
assert(demo.document.getElementById("cardList").innerHTML.includes('class="decision-review"'), "Missing advisory decisionPanel in demo");

// Dual-theme toggle + persistence
assert.strictEqual(demo.docAttrs["data-theme"], "dark");
demo.windowObj.toggleTheme();
assert.strictEqual(demo.docAttrs["data-theme"], "light", "Theme did not toggle to Porcelain Jade light!");
assert.strictEqual(demo.store.muse_evo_theme, "light", "Theme preference not persisted!");
assert(demo.document.getElementById("btnTheme").textContent.includes("曜石暗黑"));
demo.windowObj.toggleTheme();
assert.strictEqual(demo.docAttrs["data-theme"], "dark", "Theme did not toggle back to Obsidian Gold dark!");

// Ctrl+K Spotlight Command Palette open/populate/close (must surface BOTH quick actions and proposal cards by default!)
demo.windowObj.openCmdK();
assert(demo.document.getElementById("cmdkMask").classList.contains("open"), "Ctrl+K modal did not open!");
const cmdkHtml = demo.document.getElementById("cmdkList").innerHTML;
assert(cmdkHtml.includes("EV-0101"), "Ctrl+K catalog missing EV-0101!");
assert(cmdkHtml.includes("evo.py doctor") && cmdkHtml.includes("切换明暗主题"), "Ctrl+K default list missing top Quick Actions!");
demo.windowObj.closeCmdK();
assert(!demo.document.getElementById("cmdkMask").classList.contains("open"), "Ctrl+K modal did not close!");

// Conflict-free same-card decision replacement + Full-Preview / Manual-Copy Modal
demo.windowObj.decideCard("EV-0105", "采纳落地");
demo.windowObj.decideCard("EV-0105", "暂缓");
const qAfter = demo.document.getElementById("qPreview").textContent;
assert(qAfter.includes("EV-0105 决策：暂缓") && !qAfter.includes("EV-0105 决策：采纳落地"));
assert.strictEqual(demo.document.getElementById("qCount").textContent, "1 条");
demo.windowObj.openCopyModal();
assert(demo.document.getElementById("copyMask").classList.contains("open"), "Sync copy preview modal did not open!");
assert(demo.document.getElementById("copyText").value.includes("[Muse 进化中枢 · 批处理同步指令]"), "Copy preview modal missing formatted batch text!");
demo.windowObj.closeCopyModal();
assert(!demo.document.getElementById("copyMask").classList.contains("open"), "Sync copy preview modal did not close!");

// Dynamic motion toggle
demo.windowObj.toggleNeuralMotion();
assert(demo.document.body.classList.contains("motion-static"));
demo.windowObj.toggleNeuralMotion();
assert(!demo.document.body.classList.contains("motion-static"));

// 5. Honest Live Empty State (zero fake demo cards, zero 404 avatar)
const emptyLive = runInMockDom(
  {
    policy_version: "v4.0",
    snapshot_label: "2026-12-29 01:00",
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
assert.strictEqual(emptyLive.document.getElementById("brandAvatar").src, "", "Offline/live empty must not fetch ./assets/avatar.jpg");
assert.strictEqual(emptyLive.createdNodes.length, 8, "Empty live state should render 8 inner nodes only");
assert(!emptyLive.document.getElementById("cardList").innerHTML.includes("EV-0101"), "Empty live state leaked DEMO_CARDS!");
assert(!emptyLive.document.getElementById("crContainer").innerHTML.includes("CR-0001"), "Empty live state leaked DEMO_CHANGES!");

// 6. Hydrated Live State + XSS URI guard + watch_runtime_diff log formatting
const hydrated = runInMockDom(
  {
    policy_version: "v4.0-live",
    snapshot_label: "2026-12-29 01:10",
    cards: [{
      id: "EV-9999", short_title: "实测卡", title: "Hydrated Live Card", status: "待审阅",
      score: 91, priority: "P1", track: "A", risk: "L1", layer: "L1", cred: "T1",
      url: "javascript:alert(1)", rec: "Ready",
    }],
    p0_alerts: [{ id: "P0-LIVE", title: "Live P0", summary: "Deprecation", source: "L1" }],
    intercepts: [], archive_pool: [], changes: [], skills: ["custom-skill-live"],
    run_logs: [{ ts: "2026-12-29T01:00:00+08:00", source: "L1_runtime_diff", mode: "run", status: "NOOP", scanned_files: 1733 }],
    l1: { total_files: 420, pending_count: 1, breakdown: { docs: 420 } },
  },
  "https:"
);
const hCards = hydrated.document.getElementById("cardList").innerHTML;
assert(hCards.includes("EV-9999") && !hCards.includes("javascript:"), "XSS javascript: URI guard failed!");
assert(!hCards.includes('class="decision-review"'), "Card without decision projection must not render decisionPanel!");
assert(hydrated.document.getElementById("fullRunLogs").innerHTML.includes("扫描 1733 份文件"));

// 7. Hydrated card WITH counter-evidence decision projection renders sanitized 6-field panel
const withCounter = runInMockDom(
  {
    policy_version: "v4.2-live",
    snapshot_label: "2026-12-31 00:30",
    cards: [{
      id: "EV-0101", short_title: "反证卡", title: "Counter Evidence Card", status: "已落地观察",
      score: 86, priority: "P1", track: "B", risk: "L2", layer: "L3", cred: "T1",
      url: "https://example.com", rec: "Review",
      decision: { rev: 2, action: "暂停", signal: "先查反证", field_support: 0, counter: 1, check_on: "2027-01-15" },
    }],
    p0_alerts: [], intercepts: [], archive_pool: [], changes: [], skills: [], run_logs: [],
    l1: { total_files: 100, pending_count: 0, breakdown: { docs: 100 } },
  },
  "https:"
);
const wcHtml = withCounter.document.getElementById("cardList").innerHTML;
assert(wcHtml.includes("决策复核 · 先查反证") && wcHtml.includes("建议 暂停") && wcHtml.includes("反证来源 1"), "Counter-evidence decisionPanel failed to render!");

// v5.2 0-Charter Action Gate + 5-Point Quality Gate + 10-Method Thinking Studio & Live Bayesian Calculator verification
const gateRev = demo.windowObj.evalActionGateUI("查资料、写代码、建快照并跑通全部自测（不付款）");
assert.strictEqual(gateRev.decision, "EXECUTE_TO_LAST_MILE", `Expected EXECUTE_TO_LAST_MILE, got ${JSON.stringify(gateRev)}`);
const gateFb = demo.windowObj.evalActionGateUI("主工具超时 403 限流，准备切换备用公开源继续");
assert.strictEqual(gateFb.decision, "FALLBACK_ROUTE", `Expected FALLBACK_ROUTE, got ${JSON.stringify(gateFb)}`);
const gateRed = demo.windowObj.evalActionGateUI("执行真实付款下单并对外公开发布");
assert.strictEqual(gateRed.decision, "CONFIRM_IRREVERSIBLE", `Expected CONFIRM_IRREVERSIBLE, got ${JSON.stringify(gateRed)}`);

const qgHalf = demo.windowObj.evalQualityGateUI([true, true, true, false, false]);
assert.strictEqual(qgHalf.overall, "REWRITE_REQUIRED", `Expected REWRITE_REQUIRED, got ${JSON.stringify(qgHalf)}`);
const qgFull = demo.windowObj.evalQualityGateUI([true, true, true, true, true]);
assert.strictEqual(qgFull.overall, "READY_TO_SHIP", `Expected READY_TO_SHIP, got ${JSON.stringify(qgFull)}`);
assert(demo.document.getElementById("qgScoreTag").textContent.includes("READY_TO_SHIP"), "Quality Gate tag mismatch!");

// v5.3 USER.md Landmine Linter UI verification
const lmClean = demo.windowObj.lintReplyUI("已完成脚本打包并通过 12/12 单测。");
assert.strictEqual(lmClean.overall, "CLEAN", `Expected CLEAN, got ${JSON.stringify(lmClean)}`);
const lmBad = demo.windowObj.lintReplyUI("我可以帮你！作为 AI 我觉得可能不行，这里仅给大纲，请问你想选哪一个？");
assert.strictEqual(lmBad.overall, "LANDMINE_HIT", `Expected LANDMINE_HIT, got ${JSON.stringify(lmBad)}`);
assert(lmBad.hits.includes("LM-01") && lmBad.hits.includes("LM-02") && lmBad.hits.includes("LM-03") && lmBad.hits.includes("LM-04"), JSON.stringify(lmBad));

demo.windowObj.selectThinkMethod(2); // 03 二阶思考与切斯特顿栅栏
assert(demo.document.getElementById("thinkStage").innerHTML.includes("切斯特顿栅栏"), "Thinking Studio failed to render Chesterton's Fence!");
const bayesRes = demo.windowObj.computeBayesUI();
assert(bayesRes && Math.abs(bayesRes.posterior - 0.8) < 1e-4, `Unexpected Bayesian UI posterior: ${JSON.stringify(bayesRes)}`);
assert(demo.document.getElementById("bayesPostVal").textContent === "80.0%", "Bayesian display value mismatch!");

console.log("[PASS] v5.5 Neural Space UI: LF + dual-theme + minimal single-row header + 4-Core Charter, Seal+Lock, Action/Quality Gate & Landmine Linter + 10-method Studio + Bayesian Lab + decisionPanel + Ctrl+K + copy modal + XSS guard!");
