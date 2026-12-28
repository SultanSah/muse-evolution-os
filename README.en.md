<p align="center">
  <img src="./docs/assets/banner.jpg" alt="Muse Evolution OS Banner" width="100%" />
</p>

# Muse Evolution OS

**English** | [简体中文](./README.md)

[![CI](https://github.com/SultanSah/muse-evolution-os/actions/workflows/ci.yml/badge.svg)](https://github.com/SultanSah/muse-evolution-os/actions/workflows/ci.yml)
[![Version](https://img.shields.io/badge/version-v3.1%20Universal-0b2434.svg)](https://github.com/SultanSah/muse-evolution-os/releases/latest)
[![License: MIT](https://img.shields.io/badge/License-MIT-047857.svg)](./LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%2B%20stdlib%20only-3776ab.svg)](./scripts/watch_runtime_diff.py)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-64748b.svg)](#)
[![Live Space Demo](https://img.shields.io/badge/Neural%20Space-GitHub%20Pages-c98a3b.svg)](https://sultansah.github.io/muse-evolution-os/)

> An open-source, battle-tested **autonomous self-evolution operating system** for **Meta Muse** personal AI agents (**v3.1 Production-Audited Universal Edition**).  
> Upgraded from live production Muse deployments (1,733-file L1 baselines, real trial scans, CR landings, and Step 5 full audits): fuses a **Dynamic Neural Command Graph Space UI**, a **zero-privacy Portable Installer Kit with `SHA256SUMS.txt`**, **deterministic security guardrails**, **6-layer omni-source intelligence**, **4-track derivative absorption**, and **sandboxed rollback & anti-entropy pruning** — all with zero external dependencies.

> [!TIP]
> ### 2-Step Quick Start (Plug-and-Play for Any Meta Muse)
> 1. **Preview Live Demo**: Open the interactive Dynamic Neural Command Graph Space → **[https://sultansah.github.io/muse-evolution-os/](https://sultansah.github.io/muse-evolution-os/)**
> 2. **One-ZIP Auto-Install**: Download **[`muse-evolution-os-portable-kit-v3.1.0.zip`](https://github.com/SultanSah/muse-evolution-os/releases/download/v3.1.0/muse-evolution-os-portable-kit-v3.1.0.zip)** ([Release notes & SHA-256](https://github.com/SultanSah/muse-evolution-os/releases/latest)), create a dedicated side chat named **`Muse Evolution OS`** in Meta Muse, upload the ZIP, and paste this starter message:
>
> ```text
> Please unzip the attached muse-evolution-os-portable-kit-v3.1.0.zip, read INSTALL_PROMPT.md inside it, and install & verify Muse Evolution OS step by step from Step 0 through Step 5. Pause after each step with a 3-column status report and wait for my approval—do not skip steps or enable scheduled automations early.
> ```

---

## What's New in v3.1 (Battle-Tested & Production-Audited)

- **Dynamic Neural Command Graph Space UI**
  - Try it live at **[sultansah.github.io/muse-evolution-os](https://sultansah.github.io/muse-evolution-os/)** or open [`space/index.html`](./space/index.html) offline.
  - **Living Neural Stage**: Canvas particle brain cloud, dual counter-rotating orbital tick rings, 16 interactive radial nodes (8 outer proposals + 8 inner system modules), bi-directional glowing pulse streams, spontaneous synapses, periodic full-graph activation waves, hover neighbor illumination, and click burst ripples — with a one-click **Animated / Static** toggle.
  - **Honest Automation Taskband & 5-Panel Telemetry Deck**: Clearly distinguishes *Idle / Armed* vs *Running* (never fakes background scans), auto-computes perpetual next-run recurrence countdowns, uses `h23` midnight-safe clocks, SVG circular score rings, typewriter run logs, and live `D+7 / D+14 / D+30` observation countdowns.
  - **10 Production UX/WebView Fixes Baked In**: Dock-safe bottom node clearance, scroll-preserving filter/search, conflict-free same-card decision replacement in the Sync Command Dock, persistent active selection across filters, honest clipboard error detection, and zero-overflow responsive mobile collapse.
- **Portable Installer Kit + `SHA256SUMS.txt` Verification**
  - Download `muse-evolution-os-portable-kit-v3.1.0.zip` from [Latest Release](https://github.com/SultanSah/muse-evolution-os/releases/latest) (or build your own via `scripts/package_portable_kit.py` with Unix LF normalization, built-in privacy leak gate & empty `data/*.json` templates).
  - Hand the ZIP + [`prompts/install-prompt.md`](./prompts/install-prompt.md) to any Meta Muse for guided **Step 0 (SHA-256 verify) → Step 5 (Full Acceptance Audit)** deployment.
- **Deterministic Runtime Guardrails (Prompt → Setup)**
  - [`scripts/checks/guardrails.py`](./scripts/checks/guardrails.py): Zero-network read-only audit of all `custom-skills/*/SKILL.md` for dangerous patterns (skipping explicit prohibition lines), MCP `--allow-write` waiver enforcement, `RUNTIME_MANIFEST.json` verification, and `data/*.json` integrity checks.
  - [`policy/FREE_MODEL_PRIVACY_GUARDRAIL.md`](./policy/FREE_MODEL_PRIVACY_GUARDRAIL.md): Blocks sensitive tasks from routing to `:free` model providers that retain prompts for training.
  - [`policy/MCP_SKILLS_GA_PLAN.md`](./policy/MCP_SKILLS_GA_PLAN.md): Proactive governance playbook for MCP server-delivered dynamic skills (whitelist, static scan, read-only default).
- **L1 Anti-False-Positive Fix & Closed-Loop Space Sync**
  - [`scripts/watch_runtime_diff.py`](./scripts/watch_runtime_diff.py): Downgrades routine `self_improvement` background notes to minor edits so keywords never trigger false P0 alerts, and adds `--close-pending` for clean queue closure with audit logging (verified by 8 assertions in `--self-test`).
  - [`scripts/build_space_data.py`](./scripts/build_space_data.py): Scans `custom-skills/` dynamically (never hardcodes skill counts), builds `space/space_data.json`, and performs idempotent XSS-safe state injection directly into `space/index.html`.

---

## System Architecture

```mermaid
flowchart TD
    S["6-Layer Sources (L1 Zero-Token Diff / L2 Social & Video / L3 OSS & Cross-Agent / L4 Domain / L5 Inbox / L6 Endogenous)"]
    --> I["Zero-Trust Ingestion & 3-Tier Dedupe (Circuit Breaker + 72h Watermark + Primary-Source Merge)"]
    --> B["Static Security Scan + Guardrails (guardrails.py) + 0-100 Net Value Score + 4-Track Routing"]
    --> U["Dynamic Neural Command Graph Space (build_space_data.py Closed-Loop Sync + Mode 1 Dock)"]
    --> E["L0-L3 Approval Gates -> Snapshots & ROLLBACK.md -> Sandbox Dry-Run -> Step 5 Audit"]
    --> M["D+7/14/30 Telemetry + Weekly Meta-Review + Monthly Pruning + Zero-Privacy Portable Packaging"]
```

---

## Repository Layout

```text
muse-evolution-os/
├── README.md                            # Chinese overview
├── README.en.md                         # English overview (this file)
├── LICENSE                              # MIT License
├── .github/workflows/ci.yml             # 5 Python self-tests + dogfood security scan + Neural Space JS tests
├── prompts/
│   ├── install-prompt.md                # ★ Concise Step 0 -> Step 5 installer & acceptance prompt
│   └── master-prompt.md                 # Full architectural master prompt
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
│   ├── package_portable_kit.py          # Zero-privacy portable ZIP packager + SHA256SUMS.txt (Unix LF enforced)
│   ├── test_e2e_pipeline.py             # Full Step 0 -> Step 5 end-to-end integration simulation
│   └── test_space_frontend.js           # Zero-dependency syntax, empty/live hydration, XSS & zero-404 test
├── space/
│   ├── index.html                       # Dynamic Neural Command Graph single-file Space UI
│   └── NEURAL_SPACE_SPEC.md             # Full visual, animation & UX bug-fix specification
└── docs/
    ├── architecture.md                  # Full architecture & upgrade blueprint
    ├── deployment-guide.md              # Step-by-step deployment guide
    ├── index.html                       # Live GitHub Pages build (byte-identical to space/index.html)
    └── assets/                          # Brand visual assets (banner, hero, avatar, loop)
```

---

## 3-Minute Quick Start

### Option A: One-ZIP Portable Install on Any Meta Muse (Recommended)
1. Download **[`muse-evolution-os-portable-kit-v3.1.0.zip`](https://github.com/SultanSah/muse-evolution-os/releases/download/v3.1.0/muse-evolution-os-portable-kit-v3.1.0.zip)** directly (or check [Latest Release](https://github.com/SultanSah/muse-evolution-os/releases/latest) / build locally with `python3 scripts/package_portable_kit.py`).
2. Create a dedicated side chat in Meta Muse named **`Muse Evolution OS`**, upload the ZIP (which already bundles `INSTALL_PROMPT.md` and `SHA256SUMS.txt`), and paste the starter message from the top callout above.
3. Let Muse execute **Step 0 → Step 5** step-by-step, pausing after each step for your approval.

### Option B: Preview Online & Run All 7 Built-In Tests Locally
- **Live Neural Command Graph Demo**: **[https://sultansah.github.io/muse-evolution-os/](https://sultansah.github.io/muse-evolution-os/)**
- **Run all 7 built-in tests & full Step 0 → Step 5 E2E simulation (zero dependencies)**:
```bash
python3 scripts/watch_runtime_diff.py --self-test
python3 scripts/checks/guardrails.py --self-test
python3 scripts/static_security_scan.py --self-test
python3 scripts/build_space_data.py --self-test
python3 scripts/package_portable_kit.py --self-test
python3 scripts/test_e2e_pipeline.py
node scripts/test_space_frontend.js
```

### Runtime Commands Inside Meta Muse VM
```bash
# 1. Initialize L1 baseline & dry-run verify NOOP
python3 ~/workspace/evolution-os/scripts/watch_runtime_diff.py --init
python3 ~/workspace/evolution-os/scripts/watch_runtime_diff.py --dry-run --format markdown

# 2. Daily zero-token L1 Hook (silent NOOP on 0 change; exit 2 wakes triage; --close-pending after review)
python3 ~/workspace/evolution-os/scripts/watch_runtime_diff.py --run --quiet-noop --exit-code-on-change
python3 ~/workspace/evolution-os/scripts/watch_runtime_diff.py --close-pending --decision "Reviewed informational update"

# 3. Run deterministic runtime guardrails
python3 ~/workspace/evolution-os/scripts/checks/guardrails.py --base-dir ~/workspace/evolution-os --skills-dir ~/workspace/custom-skills

# 4. Aggregate data + live skill count & sync into Space HTML
python3 ~/workspace/evolution-os/scripts/build_space_data.py \
  --base-dir ~/workspace/evolution-os \
  --skills-dir ~/workspace/custom-skills \
  --template ~/workspace/evolution-os/space/index.html \
  --out-html ~/workspace/evolution-os/space/dist/index.html

# 5. Build a clean, SHA-256-verified portable kit ZIP
python3 scripts/package_portable_kit.py --version 3.1.0
```

---

## Safety & Sovereignty Contract

- **Zero External Dependencies, Zero Telemetry**: Pure Python standard library + zero-build HTML/JS, with secret redaction, XSS-safe injection, and pre-packaging privacy leak checks.
- **Strict Data/Instruction Separation**: External sources are quarantined as `UNTRUSTED_EXTERNAL_DATA`, public-only, with per-source circuit breakers.
- **Honest UI & Human-in-the-Loop**: Never marks unverified changes as landed or fakes live backend actions; all `L2` core edits and `L3` connectors/billing/distribution actions require explicit approval and `ROLLBACK.md` snapshots.

---

## License

Released under the [MIT License](./LICENSE).
