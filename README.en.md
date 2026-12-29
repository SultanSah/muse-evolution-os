<p align="center">
  <img src="./docs/assets/banner.jpg" alt="Muse Evolution OS Banner" width="100%" />
</p>

# Muse Evolution OS

**English** | [简体中文](./README.md)

[![CI](https://github.com/SultanSah/muse-evolution-os/actions/workflows/ci.yml/badge.svg)](https://github.com/SultanSah/muse-evolution-os/actions/workflows/ci.yml)
[![Version](https://img.shields.io/badge/version-v4.0%20Universal-0b2434.svg)](https://github.com/SultanSah/muse-evolution-os/releases/latest)
[![License: MIT](https://img.shields.io/badge/License-MIT-047857.svg)](./LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%2B%20stdlib%20only-3776ab.svg)](./scripts/watch_runtime_diff.py)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-64748b.svg)](#)
[![Live Space Demo](https://img.shields.io/badge/Neural%20Space-GitHub%20Pages-c98a3b.svg)](https://sultansah.github.io/muse-evolution-os/)

> An open-source, Meta Muse–native **autonomous self-evolution operating system** (**v4.0 Flagship Dual-Theme & Native Hatch Hook Edition**).  
> Combines a **Dual-Theme Dynamic Neural Command Graph Space (Obsidian Gold × Porcelain Jade) + `⌘K` Spotlight Palette**, **native zero-token Meta Muse Hatch Hooks**, a **5-point `doctor.py` health & restart CLI**, **3 Lossless Upgrade Iron Rules**, a **SHA-256 verified Portable Installer Kit**, and **deterministic security guardrails** — built purely on Python 3.10+ stdlib and zero-build HTML/JS.

> [!TIP]
> ### 2-Step Quick Start (Plug-and-Play for Any Meta Muse)
> 1. **Explore the Live Dual-Theme Space**: Open **[https://sultansah.github.io/muse-evolution-os/](https://sultansah.github.io/muse-evolution-os/)** (toggle **Obsidian Dark / Porcelain Light** top-right, or press `Ctrl+K` / `⌘K` for the global Spotlight palette).
> 2. **One-ZIP Auto-Install**: Download **[`muse-evolution-os-portable-kit-v4.0.1.zip`](https://github.com/SultanSah/muse-evolution-os/releases/download/v4.0.1/muse-evolution-os-portable-kit-v4.0.1.zip)** ([Release notes & SHA-256](https://github.com/SultanSah/muse-evolution-os/releases/latest)), create a dedicated side chat named **`Muse Evolution OS`** in Meta Muse, upload the ZIP, and send:
>
> ```text
> Please unzip the attached muse-evolution-os-portable-kit-v4.0.1.zip, read INSTALL_PROMPT.md (and docs/MUSE-INSTALL.md), and install & verify Muse Evolution OS v4.0 step by step from Step 0 through Step 5. Pause after each step with a 3-column status report and wait for my approval—do not skip steps or enable scheduled automations early.
> ```

---

## Which Installation Path Fits You?

| Scenario | Recommended Entry | Highlights | How to Start |
| :--- | :--- | :--- | :--- |
| **Fresh Install (Easiest)** | [`muse-evolution-os-portable-kit-v4.0.1.zip`](https://github.com/SultanSah/muse-evolution-os/releases/download/v4.0.1/muse-evolution-os-portable-kit-v4.0.1.zip) | Single offline ZIP + `SHA256SUMS.txt` + pure Unix LF + clean empty data templates | Upload ZIP to Muse and paste the starter message above |
| **Conversational Zero-CLI Install** | [`docs/MUSE-INSTALL.md`](./docs/MUSE-INSTALL.md) | Scene 0 auto-triage + 1–2 plain questions per turn + native Hatch Hook setup | Share `docs/MUSE-INSTALL.md` link or text with your Muse |
| **Lossless Upgrade (v2 / v3 → v4.0)** | [Lossless Upgrade Iron Rules](#lossless-upgrade-for-existing-users-3-iron-rules) | Strictly preserves `data/`, `EVOLUTION_POLICY.md`, `sources_config.json` & snapshots | Paste the upgrade prompt below and verify 5/5 PASS via `doctor.py` |
| **Local Dev & Custom Packaging** | Clone this repo | Zero dependencies, 8 automated self-tests/E2E checks + reproducible kit packager | Run `scripts/test_e2e_pipeline.py` & `node scripts/test_space_frontend.js` |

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

## What's New in v4.0 (Meta Muse Native × Flagship Visual Craft)

- **1. Handcrafted Dual Themes + `⌘K` Spotlight Palette + Before/After Comparison Cards**
  - [`space/index.html`](./space/index.html) ships two first-class visual systems (**Obsidian Gold Dark** ↔ **Porcelain Jade Light**) complete with live dual-palette Canvas rendering and `localStorage` persistence.
  - Press **`Ctrl+K` / `⌘K`** anywhere to jump to Proposal Cards, L1–L6 source modules, CR records, custom skills, or trigger theme switch, motion toggle, `doctor.py` command generation, and L5 drop-in feeding.
  - Upgraded Proposal Cards feature left-edge status luminance accents and side-by-side **BEFORE / AFTER** comparison blocks alongside 10 battle-tested WebView/UX guarantees (dock-safe spacing, conflict-free decision replacement, honest live empty state, `javascript:` URI XSS guard).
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
Please perform a lossless upgrade of my existing ~/workspace/evolution-os to Muse Evolution OS v4.0 (from https://github.com/SultanSah/muse-evolution-os or the uploaded v4.0.1 kit). Strictly follow the 3 Lossless Upgrade Iron Rules in docs/MUSE-INSTALL.md: never overwrite data/, policy/EVOLUTION_POLICY.md, sources/sources_config.json, or snapshots/. Only update scripts/, space/index.html, and ops/muse-hook/, then dry-run HATCH_HOOK_DRY_RUN=1 and run scripts/doctor.py to report all 5 health checks.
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
├── policy/
│   ├── EVOLUTION_POLICY_TEMPLATE.md     # Universal policy template (merged orchestrator, schedule, gates)
│   ├── FREE_MODEL_PRIVACY_GUARDRAIL.md  # Privacy routing guardrail against :free training retention
│   └── MCP_SKILLS_GA_PLAN.md            # Governance plan for MCP server-delivered dynamic skills
├── sources/
│   ├── sources_config.json              # L1-L6 omni-source & scoring config template
│   └── inbox/.gitkeep                   # L5 Drop-In inbox placeholder
├── data/                                # Clean empty JSON templates (cards/intercepts/archive_pool/changes/watermark)
├── scripts/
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

### Run All 8 Built-In Tests Locally (Zero Dependencies)
```bash
python3 scripts/watch_runtime_diff.py --self-test
python3 scripts/checks/guardrails.py --self-test
python3 scripts/static_security_scan.py --self-test
python3 scripts/build_space_data.py --self-test
python3 scripts/doctor.py --self-test
python3 scripts/package_portable_kit.py --self-test
python3 scripts/test_e2e_pipeline.py
node scripts/test_space_frontend.js
```

### Runtime Commands Inside Meta Muse VM
```bash
# 1. Initialize L1 baseline & dry-run verify NOOP
python3 ~/workspace/evolution-os/scripts/watch_runtime_diff.py --init
python3 ~/workspace/evolution-os/scripts/watch_runtime_diff.py --dry-run --format markdown

# 2. Dry-run native Hatch Hooks (read-only sandbox verification, 0 tokens on NOOP)
HATCH_HOOK_DRY_RUN=1 bash ~/hooks/scripts/evolution-l1-hook.sh
HATCH_HOOK_DRY_RUN=1 bash ~/hooks/scripts/evolution-guardrails-hook.sh

# 3. Close reviewed L1 pending alerts
python3 ~/workspace/evolution-os/scripts/watch_runtime_diff.py --close-pending --decision "Reviewed informational update"

# 4. Aggregate live data + skills & inject into the Dual-Theme Space HTML
python3 ~/workspace/evolution-os/scripts/build_space_data.py \
  --base-dir ~/workspace/evolution-os \
  --skills-dir ~/workspace/custom-skills \
  --template ~/workspace/evolution-os/space/index.html \
  --out-html ~/workspace/evolution-os/space/dist/index.html

# 5. Run the 5-point health & VM-restart doctor check
python3 ~/workspace/evolution-os/scripts/doctor.py \
  --base-dir ~/workspace/evolution-os \
  --skills-dir ~/workspace/custom-skills \
  --hook-script ~/hooks/scripts/evolution-l1-hook.sh

# 6. Build a clean, SHA-256-verified v4.0.0 portable kit ZIP
python3 scripts/package_portable_kit.py --version 4.0.1
```

---

## Safety & Sovereignty Contract

- **Zero External Dependencies, Zero Telemetry**: Pure Python standard library + zero-build HTML/JS, with secret redaction, XSS-safe injection, and pre-packaging privacy leak checks.
- **Strict Data/Instruction Separation**: External sources are quarantined as `UNTRUSTED_EXTERNAL_DATA`, public-only, with per-source circuit breakers.
- **Honest UI & Human-in-the-Loop**: Never marks unverified changes as landed or fakes live backend actions; all `L2` core edits and `L3` connectors/billing/distribution actions require explicit approval and `ROLLBACK.md` snapshots.

---

## License

Released under the [MIT License](./LICENSE).
