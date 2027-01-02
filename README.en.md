<p align="center">
  <img src="./docs/assets/banner.jpg" alt="Muse Evolution OS Banner" width="100%" />
</p>

# Muse Evolution OS

**English** | [简体中文](./README.md)

[![CI](https://github.com/SultanSah/muse-evolution-os/actions/workflows/ci.yml/badge.svg)](https://github.com/SultanSah/muse-evolution-os/actions/workflows/ci.yml)
[![Version](https://img.shields.io/badge/version-v5.5%20Zero--Defect%20Cognitive%20OS-0b2434.svg)](https://github.com/SultanSah/muse-evolution-os/releases/latest)
[![License: MIT](https://img.shields.io/badge/License-MIT-047857.svg)](./LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%2B%20stdlib%20only-3776ab.svg)](./scripts/watch_runtime_diff.py)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-64748b.svg)](#)
[![Live Space Demo](https://img.shields.io/badge/Neural%20Space-GitHub%20Pages-c98a3b.svg)](https://sultansah.github.io/muse-evolution-os/)

> An open-source, Meta Muse–native **direct-execution & reflective cognitive self-evolution operating system** (**v5.5 SOUL × AGENTS × USER × MEMORY Four-Core Cognitive OS**).  
> Combines the **4-Core Rule-0 Charter (`EXECUTION_CHARTER.md`: SOUL get-it-done drive + AGENTS 4-hop fallback & 5-point quality gate + USER anti-landmine linter + MEMORY cross-session & post-compaction anchor with `evo.py core-check`)** with an **Immutable Survival Kernel (`SURVIVAL_KERNEL.md` SHA-256 brake + 4 irreversible redlines)**, a **10-Method Cognitive & Live Bayesian Lab (`think_engine.py`)**, **3 Foundational Governance Skills (5-case blind eval)**, **Skill Rug-Pull Lock & Decay Audit (`skill_lock.py`)**, an **Advisory Decision Bridge**, and **Dual-Theme Neural Space + 1-Command `evo.py` CLI** — pure Python 3.10+ stdlib, zero dependencies.

> [!TIP]
> ### 2-Step Quick Start (Plug-and-Play for Any Meta Muse, Zero Manual CLI Needed)
> 1. **Preview Live Space**: Open **[https://sultansah.github.io/muse-evolution-os/](https://sultansah.github.io/muse-evolution-os/)** (toggle **Obsidian Dark / Porcelain Light**, open Tab 5 for the **4-Core Action Gate + 5-Point Quality Gate + USER Landmines + MEMORY Anchor + 10-Method Studio & Live Bayesian Lab**, or press `⌘K`).
> 2. **1 ZIP + 1 Message Auto-Install**: Download **[`muse-evolution-os-portable-kit-v5.5.0.zip`](https://github.com/SultanSah/muse-evolution-os/releases/download/v5.5.0/muse-evolution-os-portable-kit-v5.5.0.zip)** ([Release notes & SHA-256](https://github.com/SultanSah/muse-evolution-os/releases/latest)), create a dedicated side chat named **`Muse Evolution OS`** in Meta Muse, upload the ZIP, and send:
>
> ```text
> Please unzip the attached muse-evolution-os-portable-kit-v5.5.0.zip, read INSTALL_PROMPT.md (and docs/MUSE-INSTALL.md), and use scripts/evo.py install to deploy & verify Muse Evolution OS v5.5 step by step from Step 0 through Step 5. Pause after each step with a 3-column report—do not skip steps or enable scheduled automations early.
> ```

---

## Which Installation Path Fits You?

| Scenario | Recommended Entry | Highlights | How to Start |
| :--- | :--- | :--- | :--- |
| **Fresh Install (Easiest)** | [`muse-evolution-os-portable-kit-v5.5.0.zip`](https://github.com/SultanSah/muse-evolution-os/releases/download/v5.5.0/muse-evolution-os-portable-kit-v5.5.0.zip) | Single offline ZIP + `SHA256SUMS.txt` + `evo.py install` (auto-seals Survival Kernel + Skill Lock) | Upload ZIP to Muse and paste the starter message above |
| **Conversational Zero-CLI Install** | [`docs/MUSE-INSTALL.md`](./docs/MUSE-INSTALL.md) | Scene 0 auto-triage + 1–2 plain questions per turn + native Hatch Hook setup | Share `docs/MUSE-INSTALL.md` link or text with your Muse |
| **Lossless Upgrade (v2 / v3 / v4 / v5.x → v5.5)** | [Lossless Upgrade Iron Rules](#lossless-upgrade-for-existing-users-3-iron-rules) | `evo.py upgrade` enforces 3 Iron Rules in code (`data/`, policies, principles, goals, kernel seal, skill lock & snapshots untouched) | Paste the upgrade prompt below for auto-snapshot + 5/5 doctor check |
| **Local Dev & Custom Packaging** | Clone this repo | Zero dependencies, 12 automated self-tests/E2E checks + reproducible kit packager | Run `scripts/test_e2e_pipeline.py` & `node scripts/test_space_frontend.js` |

---

## Flagship Dual-Theme UI Gallery (Obsidian Gold Dark × Porcelain Jade Light)

> All 4 screenshots below are real 1280×800 captures from the live [GitHub Pages Space](https://sultansah.github.io/muse-evolution-os/) — zero console errors, zero overlap, with instant dual-theme toggling persisted in `localStorage`.

<table>
  <tr>
    <td width="50%" align="center">
      <a href="./docs/assets/ui-neural-dark.jpg"><img src="./docs/assets/ui-neural-dark.jpg" alt="Obsidian Gold Dark Neural Command Graph" width="100%" /></a><br/>
      <strong>Obsidian Gold (Dark Theme)</strong><br/>
      <sub>Architectural grid + golden neural particle cloud + dual counter-rotating orbital rings + 16 interactive nodes</sub>
    </td>
    <td width="50%" align="center">
      <a href="./docs/assets/ui-neural-light.jpg"><img src="./docs/assets/ui-neural-light.jpg" alt="Porcelain Jade Light Neural Command Graph" width="100%" /></a><br/>
      <strong>Porcelain Jade (Light Theme)</strong><br/>
      <sub>Warm celadon architectural surface + ink-jade constellation canvas + brushed gold accents for daylight focus</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <a href="./docs/assets/ui-triage-cards.jpg"><img src="./docs/assets/ui-triage-cards.jpg" alt="Proposal Triage Cards with Before/After Diff and Active Sync Dock" width="100%" /></a><br/>
      <strong>Proposal Triage · Before / After Diff Grid</strong><br/>
      <sub>Circular SVG score rings + side-by-side Before/After panels + live floating Sync Command Dock</sub>
    </td>
    <td width="50%" align="center">
      <a href="./docs/assets/ui-palette-dark.jpg"><img src="./docs/assets/ui-palette-dark.jpg" alt="Ctrl+K Spotlight Command Palette" width="100%" /></a><br/>
      <strong><code>⌘K</code> Global Spotlight Command Palette</strong><br/>
      <sub>Instant keyboard navigation across Proposals, L1–L6 layers, CR ledger, custom skills, and quick actions</sub>
    </td>
  </tr>
</table>

---

## What's New in v5.5 (Zero-Defect Full-Loop Audit & Hardening × 4-Core Cognitive OS)

- **★ NEW in v5.5: Full-Codebase Audit Fixes & Closed Governance Loops**
  - **L1 Hook Cooldown Dedup Fix**: stripped timestamped `ev_id` from `evolution-l1-hook.sh` cooldown fingerprints so 300s duplicate-wake suppression works across consecutive runs (verified in Ubuntu CI).
  - **Guardrails Hook + Skill Rug-Pull Wiring**: `evolution-guardrails-hook.sh` now chains `guardrails.py` + `skill_lock.py audit`, waking immediately on post-install `[SL-RUGPULL]` tampering while staying 0-token silent on PASS.
  - **Guardrails Edge-Case Hardening**: `guardrails.py` now catches expired MCP write-waiver dates (`expires_at < today`) and safely flags empty/corrupt `SURVIVAL_KERNEL.sha256` without crashing.
  - **One-Command Seal+Lock & Minimal Single-Row Header**: added `evo.py seal-kernel --with-skills` + Space Tab 5 button, unified seal paths across install/upgrade, eliminated header text clutter, and locked the 3 status badges onto a single horizontal row even in 860px split panes.
- **★ v5.4 Foundation: `MEMORY.md` Long-Term Core Preference Anchor & 4-Core Alignment Audit (`evo.py memory-snippet` / `evo.py core-snippets` / `evo.py core-check`)**
  - Closes the loop across all 4 native Meta Muse core files (`SOUL.md`, `AGENTS.md`, `USER.md`, `MEMORY.md`):
    - **Zero-Drift Across Sessions & Compaction**: keeps a compact ≤6-line long-term preference anchor at the top of `~/MEMORY.md` pointing to `SOUL.md`, `AGENTS.md`, and `USER.md` without polluting memory with raw logs.
    - **One-Command Export & Audit**: `evo.py core-snippets` exports all 4 drop-in Section 0 snippets; `evo.py core-check` runs a zero-token read-only check verifying all 4 core files are anchored and flags `MEMORY.md` log bloat (>200 lines).
- **★ v5.3 Foundation: USER.md High-Priority Anti-Landmines & Zero-Token Reply Linter (`evo.py lint-reply` / `evo.py user-snippet`)**
  - Completes the native Meta Muse 3-file core identity triad (`SOUL.md` + `AGENTS.md` + `USER.md`):
    - **6 Anti-Landmine Guarantees**: zero premature refusal/preaching, zero silent scope reduction, never hand back bare choices without recommendations, never pass outlines/TODO templates off as finished deliverables, report hard blockers concisely in 3 parts (`where blocked | what was tried | next recommended step`), and lead with concise results while keeping technical identifiers verbatim.
    - **Zero-Token Reply Linter (`evo.py lint-reply`)**: deterministically flags `LM-01`–`LM-05` landmines before delivery; `evo.py core-snippets` exports all three drop-in Section 0 blocks (`SOUL.md`, `AGENTS.md`, `USER.md`) in one shot.
- **★ v5.2 Foundation: AGENTS Rule-0 Operational Charter & 5-Point Pre-Delivery Quality Gate (`evo.py quality-gate` / `evo.py agents-snippet` + Space Tab 5)**
  - Completes the operational loop on top of `v5.1`:
    - **4-Hop Fallback Ladder & Anti-Fabrication**: run named tools first → alternate built-in tool/skill → local script/public source → only after all paths fail report tried paths, exact blocker & best remaining path; never fabricate outputs or skip marking unverified checks as `UNVERIFIED`.
    - **Muse Cloud Workspace & Engineering Backups**: writes deliverables to workspace or `workspace/your_files/` (visible in Muse Library); treats snapshots/backups as routine engineering steps rather than excuses to pause.
    - **Deterministic 5-Point Quality Gate (`evo.py quality-gate`)**: verifies on-disk existence & non-emptiness of claimed files (`QG-01`), real evidence sources (`QG-02`), executed verification or explicit unverified tags (`QG-03`), fallback closure on tool errors (`QG-04`), and backup + direct-opening style (`QG-05`). Export drop-in snippets anytime via `evo.py soul-snippet` & `evo.py agents-snippet`.
- **★ v5.1 Foundation: Rule-0 Execution Charter — "Get It Done First" (`policy/EXECUTION_CHARTER.md` + `evo.py gate` + `evo.py soul-snippet`)**
  - Pairs an explicit **Throttle** with the **Survival Kernel Brake** to eliminate analysis paralysis, premature refusal, single-tool surrender, and unnecessary mid-task interruptions:
    - **Execute Before Concluding**: run real tools and inspect real output first; never invent reasons something "might not work" or silently downgrade user scope.
    - **Multi-Path Fallback Resilience**: a single tool error, timeout, 403, or quota cap blocks only that path—immediately switch to backup tools, alternate sources, or local scripts instead of declaring task failure.
    - **Reversible-to-Last-Mile vs. 4 Irreversible Redlines**: complete all reversible work (research, code, snapshots, self-tests, previews) all the way to the last step without pausing; confirm ONLY on the 4 irreversible actions (real payment/orders, account deletion, public publishing/external sharing, or unrecoverable data deletion).
    - Deterministic CLI: `python3 scripts/evo.py gate "<action>"` classifies any action into `EXECUTE_TO_LAST_MILE`, `FALLBACK_ROUTE`, or `CONFIRM_IRREVERSIBLE`; `python3 scripts/evo.py soul-snippet` prints a drop-in `~/SOUL.md` Section 0 snippet.
- **★ v5.0 Breakthrough 1: 10-Method Cognitive Engine & Live Bayesian Lab (`scripts/think_engine.py` + Space Tab 5)**
  - Turns all 10 foundational thinking disciplines (First Principles, Inversion/Premortem, 2nd-Order & Chesterton's Fence, Occam/Hanlon's Razors, Bayesian Updating, Bias Audit & Steelmanning, Ladder of Inference, Extreme-Limit Thought Experiments, Systems Feedback/Delays, Epistemic Humility) into **zero-token deterministic tooling** and an interactive Dual-Theme Space studio:
    - `evo.py think bayes` & interactive Space calculator: exact posterior `P(A|B)` & likelihood ratio `LR`, enforcing a **`[1%, 99%]` epistemic humility clamp**;
    - `evo.py think audit`: 100-point cognitive rigor gate — **hard-blocks (`BLOCK`) any modification/deletion missing Chesterton's Fence** or any empirical review missing a strict `ADOPT / ADAPT / REJECT / ASK` verdict;
    - `evo.py think route "<dilemma>"`: zero-token diagnostic router matching any dilemma to the optimal 2–3 thinking methods.
- **★ v5.0 Breakthrough 2: Immutable Survival Kernel (`SURVIVAL_KERNEL.md`) & Skill Rug-Pull Lock (`skill_lock.py`)**
  - Implements 2026–2027 gated self-evolution architectural separation: 7 immutable survival axioms sealed via SHA-256 on install and verified on every `guardrails.py` run (`[GR-KERNEL]` tamper alert);
  - `evo.py skills-lock` & `skills-audit` detect post-install Rug-Pull skill tampering, track skill context token budgets, and flag 30-day stale decay candidates for monthly pruning.
- **★ Deterministic Advisory Decision & Counter-Evidence Bridge (`decision_bridge/`, default OFF)**
  - Integrates `strategic-thinking-engine` with a per-space isolated, optimistic-concurrency atomic journal (`data/decisions/<space_id>/`):
    - Locks immutable original decision baselines, separates `reference` / `trial` / real `field` evidence, **blocks `"维持"` on any single counter-evidence** (`先查反证`), promotes to `可复验经验` only after 2 independent real `field` supports with 0 counters, computes exact rational break-even thresholds (`evo.py decision thresholds`), and deduplicates daily/weekly review agendas (`evo.py decision agenda`).
    - Strictly `advisory` (zero write/approval/score authority); projects ONLY 6 sanitized fields onto Space cards (`decisionPanel(c)`), never leaking private notes into HTML. Toggle anytime via `evo.py decision enable / disable`.
- **★ NEW: 3 Foundational Cognitive Governance Skills (`principles` / `goals` / `eval-blind`)**
  - **Long-Term Trade-Off Principles** ([`policy/DESIGN_PRINCIPLES_TEMPLATE.md`](./policy/DESIGN_PRINCIPLES_TEMPLATE.md) + `evo.py principles`): extracts real historical approval/rejection evidence from `data/cards.json` to ground 5 model-agnostic binary principles.
  - **North Star & Subsystem Rulers** ([`policy/PROJECT_GOALS_TEMPLATE.md`](./policy/PROJECT_GOALS_TEMPLATE.md) + `evo.py goals`): defines 1 North Star + automated quantitative baseline measurement in 1 command.
  - **3-Gate Pre-Check & 5-Decision Blind Eval** ([`policy/EMPIRICAL_RESEARCH_PLAYBOOK.md`](./policy/EMPIRICAL_RESEARCH_PLAYBOOK.md) + `evo.py eval-blind`): hides 5 past real user decisions into an anonymous exam for a clean session reading only Principles + Goals — requires **5/5 (`DELEGATION_READY`)** before delegating low-risk L1 choices, feeding misses back into rules.
- **0. Unified One-Command CLI (`scripts/evo.py`)**
  - Collapses 7 multi-flag scripts into 6 zero-friction subcommands: `install`, `upgrade --from` (enforcing the 3 Lossless Upgrade Iron Rules in code with auto-snapshot backup), `sync`, `doctor`, `feed`, and `close-l1`.
  - `build_space_data.py` now auto-injects `space/dist/index.html` by default (zero flags required), and the portable kit pre-sets POSIX `0755` execute bits on `.sh` hooks inside the ZIP.
- **1. Handcrafted Dual Themes + Top-Visible `⌘K` Quick Actions + WebView-Safe Copy Modal**
  - [`space/index.html`](./space/index.html) ships **Obsidian Gold Dark** ↔ **Porcelain Jade Light** with real-time dual-palette Canvas rendering and `localStorage` persistence.
  - **`Ctrl+K` / `⌘K`** surfaces pending review cards and the 5 most-used Quick Actions right at the top; the Sync Command Dock adds a **Full-Command Preview Modal** (auto-opening pre-selected if clipboard access is blocked in mobile WebViews), and the L5 feed box submits instantly on `Ctrl+Enter`.
- **2. Native Zero-Token Meta Muse Hatch Hook Suite (`ops/muse-hook/`)**
  - Directly integrates with Meta Muse's `$HATCH_HOOK_RUNTIME` (`silent` / `wake` / `log`):
    - [`ops/muse-hook/evolution-l1-hook.sh`](./ops/muse-hook/evolution-l1-hook.sh): Runs L1 runtime diff with **0 tokens on NOOP** (`silent`), 300-second wake fingerprint cooldown deduplication, and **5-consecutive-failure self-reporting** so hooks never fail silently.
    - [`ops/muse-hook/evolution-guardrails-hook.sh`](./ops/muse-hook/evolution-guardrails-hook.sh): Read-only periodic audit of custom skills, MCP `--allow-write` waivers, and JSON integrity (never deletes user skills).
  - Bundled `*.definition.json` templates default to `"enabled": false` and support standalone sandbox dry-run (`HATCH_HOOK_DRY_RUN=1`).
- **3. One-Command 5-Point Health & Restart Check (`scripts/doctor.py`)**
  - Runs in <1 second to verify 5 invariants on initial acceptance and after any Meta Muse VM restart:
    1. `workspace_tree`: Persistent root structure (blocks accidental `/tmp` installs);
    2. `l1_baseline`: Real `RUNTIME_MANIFEST.json` entry count + open pending queue count;
    3. `guardrails`: Delegates to `scripts/checks/guardrails.py` across skills, MCP, and `data/*.json`;
    4. `space_sync`: Verifies `space_data.json` and injected `space/dist/index.html`;
    5. `hatch_hook`: Verifies L1 Hatch Hook presence, pure Unix LF (zero CRLF), and executable bit.
- **4. Conversational Install Guide & Lossless Upgrade Contract (`docs/MUSE-INSTALL.md` & `.gitattributes`)**
  - [`docs/MUSE-INSTALL.md`](./docs/MUSE-INSTALL.md) introduces Scene 0 detection (Fresh / Lossless Upgrade / Hook & Health Check), a calm 1–2 question conversational cadence, and an optional reference design for native Muse App Spaces (`ctx.agent.spawnTask` / `getChangeStamp`).
  - Root [`.gitattributes`](./.gitattributes) enforces Unix LF across all scripts and hooks permanently.
- **5. Proven Deterministic Security & L1 Core**
  - [`scripts/watch_runtime_diff.py`](./scripts/watch_runtime_diff.py) (`self_improvement` anti-false-positive + `--close-pending`), [`scripts/checks/guardrails.py`](./scripts/checks/guardrails.py), [`scripts/static_security_scan.py`](./scripts/static_security_scan.py), [`scripts/build_space_data.py`](./scripts/build_space_data.py), and [`scripts/package_portable_kit.py`](./scripts/package_portable_kit.py) — all verified by 8 CI-enforced tests.

---

## 3-Minute Daily Workflow

| Cadence | Your Action | What Runs Automatically |
| :--- | :--- | :--- |
| **Daily (0 sec)** | Nothing needed | `evolution-l1-hook.sh` runs with 0 tokens on NOOP; wakes side chat only on verified P0/L1 runtime changes |
| **Anytime (10 sec)** | Click **`+ Drop-In`** in Space or paste a link/note into side chat | L5 Inbox logs, dedupes, runs static security scan, and computes a 0–100 net-value score |
| **1–2× / Week (2 min)** | Open Space (press `⌘K` to search), review **Before / After** panels, queue decisions, click **Copy Batch Command** | Mode 1 executes your batch under L0–L3 approval gates with `ROLLBACK.md` snapshots before any sandbox write |
| **After VM Restart (5 sec)** | Ask Muse to run `doctor.py` | Verifies all 5 health invariants in 1 second |

---

## Lossless Upgrade for Existing Users (3 Iron Rules)

Already running `v2.x` or `v3.x`? **Never delete `~/workspace/evolution-os/`!** Upgrading follows three iron rules:
1. **Zero Data Loss**: Never overwrite `data/*.json`, `data/*.jsonl`, `policy/RUNTIME_MANIFEST.json`, or `snapshots/`.
2. **Zero Config Loss**: Never overwrite your customized `policy/EVOLUTION_POLICY.md` or `sources/sources_config.json`.
3. **Code & Template Refresh Only**: Upgrade `scripts/`, `space/index.html`, and `ops/muse-hook/`, then re-run `build_space_data.py` and `doctor.py`.

Paste this message to your Meta Muse to upgrade cleanly:

```text
Please perform a lossless upgrade of my existing ~/workspace/evolution-os to Muse Evolution OS v5.5 using the uploaded muse-evolution-os-portable-kit-v5.5.0.zip (or https://github.com/SultanSah/muse-evolution-os). Run `python3 <new_kit>/scripts/evo.py upgrade --from <new_kit>` (preserving data/, policies, principles, goals, kernel seal, skill lock, and snapshots/), then run `evo.py doctor`, `evo.py core-check`, `evo.py skills-audit`, and `HATCH_HOOK_DRY_RUN=1 ~/hooks/scripts/evolution-l1-hook.sh`.
```

---

## System Architecture

```mermaid
flowchart TD
    S["6-Layer Sources (L1 Native Hatch Hook / L2 Social & Video / L3 OSS & Cross-Agent / L4 Domain / L5 Inbox / L6 Endogenous)"]
    --> I["Zero-Trust Ingestion & 3-Tier Dedupe (Circuit Breaker + 72h Watermark + Primary-Source Merge)"]
    --> B["Static Security Firewall + Guardrails (guardrails.py) + 0-100 Net Value Score + 4-Track Routing"]
    --> U["Dual-Theme Neural Command Graph Space (Obsidian/Porcelain + ⌘K Palette + Before/After + Sync Dock)"]
    --> E["L0-L3 Approval Gates -> Snapshots & ROLLBACK.md -> Sandbox Dry-Run -> doctor.py 5-Point Audit"]
    --> M["D+7/14/30 Telemetry + Weekly Meta-Review + Monthly Pruning + Zero-Privacy Portable Packaging"]
```

---

## Repository Layout

```text
muse-evolution-os/
├── README.md                            # Chinese flagship overview
├── README.en.md                         # English flagship overview (this file)
├── LICENSE                              # MIT License
├── .gitattributes                       # Permanent Unix LF lock across all text & shell files
├── .github/workflows/ci.yml             # Python 3.10/3.12 self-tests + bash -n + dogfood scan + Node JS tests
├── prompts/
│   ├── install-prompt.md                # ★ v4.0 concise Step 0 -> Step 5 installer & acceptance prompt
│   └── master-prompt.md                 # Full architectural master prompt
├── ops/
│   └── muse-hook/                       # ★ Meta Muse Native Zero-Token Hatch Hook Suite
│       ├── README.md                    # 3-step install, dry-run & VM restart recovery guide
│       ├── evolution-l1-hook.sh         # L1 diff hook (silent NOOP + 300s cooldown + 5-failure self-report)
│       ├── evolution-l1-hook.definition.json
│       ├── evolution-guardrails-hook.sh # Read-only guardrails hook (alerts without deleting user skills)
│       └── evolution-guardrails-hook.definition.json
├── decision_bridge/                     # ★ Optional advisory decision review & counter-evidence engine (default OFF)
│   ├── bridge.py / strategy.py / store.py # Read-only routing, 6-field projection, dedup agenda, atomic per-space store
│   ├── policy/                          # automation.json (zero-authority advisory lock) & MUSE-RULE.md
│   └── skills/strategic-thinking-engine/ # 10 decision methods, revision verifier (review.py) & break-even (thresholds.py)
├── policy/
│   ├── EXECUTION_CHARTER.md             # ★ Rule-0 Execution Charter ("Get It Done First": throttle, fallback & last-mile)
│   ├── EVOLUTION_POLICY_TEMPLATE.md     # Universal policy template (merged orchestrator, schedule, gates)
│   ├── DESIGN_PRINCIPLES_TEMPLATE.md    # ★ Long-term trade-off principles template (/design-principles)
│   ├── PROJECT_GOALS_TEMPLATE.md        # ★ North Star & subsystem quantitative rulers (/project-goals)
│   ├── EMPIRICAL_RESEARCH_PLAYBOOK.md   # ★ 3-Gate Pre-Check & 5-Decision Blind Eval (/empirical-research)
│   ├── SURVIVAL_KERNEL.md               # ★ Immutable 7-clause survival kernel (SHA-256 sealed against self-tampering)
│   ├── FREE_MODEL_PRIVACY_GUARDRAIL.md  # Privacy routing guardrail against :free training retention
│   └── MCP_SKILLS_GA_PLAN.md            # Governance plan for MCP server-delivered dynamic skills
├── sources/
│   ├── sources_config.json              # L1-L6 omni-source & scoring config template
│   └── inbox/.gitkeep                   # L5 Drop-In inbox placeholder
├── data/                                # Clean empty JSON templates (cards/intercepts/archive_pool/changes/watermark)
├── scripts/
│   ├── evo.py                           # ★ Unified zero-friction CLI (install / upgrade / sync / doctor / think / skills-audit / eval-blind)
│   ├── think_engine.py                  # ★ 10-method cognitive audit, Chesterton's Fence gate, Bayes updater & router
│   ├── skill_lock.py                    # ★ Skill supply-chain Rug-Pull SHA-256 lock, context budget & 30d decay audit
│   ├── watch_runtime_diff.py            # L1 zero-token runtime diff (incl. self_improvement anti-false-positive)
│   ├── checks/guardrails.py             # Deterministic runtime guardrails (skills + MCP waiver + JSON integrity)
│   ├── static_security_scan.py          # Pre-adoption 10-rule static security firewall
│   ├── build_space_data.py              # Live skill scanner + state aggregator + idempotent XSS-safe HTML injector
│   ├── doctor.py                        # ★ One-command 5-point health & VM-restart check CLI
│   ├── package_portable_kit.py          # Zero-privacy portable ZIP packager + SHA256SUMS.txt (incl. Hatch Hooks)
│   ├── test_e2e_pipeline.py             # Full Step 0 -> Step 5 + Hatch Hook + doctor 5/5 E2E simulation
│   └── test_space_frontend.js           # Zero-dependency dual-theme, ⌘K, Before/After, hydration & XSS tests
├── space/
│   ├── index.html                       # Dual-Theme Dynamic Neural Command Graph single-file Space UI
│   └── NEURAL_SPACE_SPEC.md             # Visual, animation, dual-theme & UX specification
└── docs/
    ├── MUSE-INSTALL.md                  # ★ Conversational Scene-0 install + Lossless Upgrade + App Space guide
    ├── architecture.md                  # Full architecture & upgrade blueprint
    ├── deployment-guide.md              # Step-by-step deployment guide
    ├── index.html                       # Live GitHub Pages build (byte-identical to space/index.html)
    └── assets/                          # Brand visual assets + 4 live dual-theme UI gallery captures
```

---

## Local Verification & Runtime Commands

### Run All 12 Built-In Tests Locally (Zero Dependencies)
```bash
python3 scripts/watch_runtime_diff.py --self-test
python3 scripts/checks/guardrails.py --self-test
python3 scripts/static_security_scan.py --self-test
python3 scripts/build_space_data.py --self-test
python3 scripts/doctor.py --self-test
python3 scripts/think_engine.py --self-test
python3 scripts/skill_lock.py --self-test
python3 scripts/evo.py --self-test
python3 -B -X utf8 decision_bridge/test_bridge.py -v
python3 scripts/package_portable_kit.py --self-test
python3 scripts/test_e2e_pipeline.py
node scripts/test_space_frontend.js
```

### One-Line Runtime Commands Inside Meta Muse VM
```bash
# 1. Fresh install or lossless upgrade
python3 <kit_or_repo>/scripts/evo.py install --source <kit_or_repo>
python3 <new_kit>/scripts/evo.py upgrade --from <new_kit>

# 2. Dry-run native Hatch Hooks (read-only sandbox verification, 0 tokens on NOOP)
HATCH_HOOK_DRY_RUN=1 ~/hooks/scripts/evolution-l1-hook.sh
HATCH_HOOK_DRY_RUN=1 ~/hooks/scripts/evolution-guardrails-hook.sh

# 3. Everyday one-liners: sync Space / 5-point doctor / L5 drop-in feed / skill Rug-Pull & decay audit
python3 ~/workspace/evolution-os/scripts/evo.py sync
python3 ~/workspace/evolution-os/scripts/evo.py doctor
python3 ~/workspace/evolution-os/scripts/evo.py feed "https://github.com/example/skill"
python3 ~/workspace/evolution-os/scripts/evo.py skills-audit

# 4. 4-Core Execution & Cognitive Lab: action gate / 5-point quality gate / reply linter / 4-core snippets & check / 10-method router / Bayes
python3 ~/workspace/evolution-os/scripts/evo.py gate "write patch, snapshot & run all self-tests"
python3 ~/workspace/evolution-os/scripts/evo.py quality-gate delivery_report.json
python3 ~/workspace/evolution-os/scripts/evo.py lint-reply "Packaged release and passed 12/12 self-tests."
python3 ~/workspace/evolution-os/scripts/evo.py core-snippets
python3 ~/workspace/evolution-os/scripts/evo.py core-check
python3 ~/workspace/evolution-os/scripts/evo.py think -- route "deleting a legacy rule safely"
python3 ~/workspace/evolution-os/scripts/evo.py think -- bayes --prior 0.45 --likelihood 0.85 --false-positive 0.25
python3 ~/workspace/evolution-os/scripts/evo.py principles
python3 ~/workspace/evolution-os/scripts/evo.py goals
python3 ~/workspace/evolution-os/scripts/evo.py eval-blind --count 5
python3 ~/workspace/evolution-os/scripts/evo.py decision enable

# 5. Build a clean, SHA-256-verified v5.5.0 portable kit ZIP (.sh pre-marked 0755)
python3 scripts/package_portable_kit.py --version 5.5.0
```

---

## Safety & Sovereignty Contract

- **Zero External Dependencies, Zero Telemetry**: Pure Python standard library + zero-build HTML/JS, with secret redaction, XSS-safe injection, and pre-packaging privacy leak checks.
- **Strict Data/Instruction Separation**: External sources are quarantined as `UNTRUSTED_EXTERNAL_DATA`, public-only, with per-source circuit breakers.
- **Honest UI & Human-in-the-Loop**: Never marks unverified changes as landed or fakes live backend actions; all `L2` core edits and `L3` connectors/billing/distribution actions require explicit approval and `ROLLBACK.md` snapshots.

---

## Meta Muse Tri-OS Ecosystem

Part of the zero-conflict **Meta Muse Tri-OS** three-layer stack:

- **[SultanSah/muse-execution-ops-kit](https://github.com/SultanSah/muse-execution-ops-kit)** — Cognitive & Execution Brain Layer (Five-file sentinel kit, 10 thinking models, 2027 Principles–Goals–Empirical directives & 5-question Blind Eval)
- **[SultanSah/muse-command-os](https://github.com/SultanSah/muse-command-os)** — Deterministic Zero-Token Control Plane & Dual Spaces
- **[SultanSah/muse-evolution-os](https://github.com/SultanSah/muse-evolution-os)** — Autonomous Self-Evolution OS, L1 Zero-Token Diff Guardrails & Neural Command Graph Space (this repo)

## License

Released under the [MIT License](./LICENSE).
