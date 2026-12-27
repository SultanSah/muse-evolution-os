<p align="center">
  <img src="./docs/assets/banner.jpg" alt="Muse Evolution OS Banner" width="100%" />
</p>

# Muse Evolution OS

**English** | [简体中文](./README.md)

[![CI](https://github.com/SultanSah/muse-evolution-os/actions/workflows/ci.yml/badge.svg)](https://github.com/SultanSah/muse-evolution-os/actions/workflows/ci.yml)
[![Version](https://img.shields.io/badge/version-v2.2%20Universal-0b2434.svg)](https://github.com/SultanSah/muse-evolution-os/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-047857.svg)](./LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%2B%20stdlib%20only-3776ab.svg)](./scripts/watch_runtime_diff.py)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-64748b.svg)](#)
[![Live Space Demo](https://img.shields.io/badge/Space%20Demo-GitHub%20Pages-e06d1b.svg)](https://sultansah.github.io/muse-evolution-os/)

> An open-source, universal **autonomous self-evolution operating system** for **Meta Muse** personal AI agents.  
> Go far beyond single-platform X.com scraping: combine a **6-layer omni-source radar**, **4-track derivative absorption**, **5-layer zero-trust security firewall**, **7-view honest static Space UI**, **CR sandboxed verification & rollback**, and **monthly anti-entropy pruning** — all under strict human sovereignty and zero external dependencies.

---

## Why Muse Evolution OS?

Most DIY agent-improvement loops suffer from four bottlenecks: they only scrape one social platform, they discard cross-platform ideas that don't fit 1:1, they burn weekly LLM quota checking unchanged docs, and they only *add* rules until the agent becomes bloated.

**Muse Evolution OS** solves all four out of the box:

- **6-Layer Omni-Source Intelligence Radar (Beyond X.com)**
  - **L1 · Official & Runtime Self-Introspection (Zero-Token Hook)**: Locally hashes and diffs `~/docs/`, `/opt/muse/skills/`, `/opt/hatch/connectors/`, and `~/workspace/system/system_prompt.md` — catching breaking changes, deprecations, and new capabilities 24–72h before social media with **0 LLM tokens** on no-op runs.
  - **L2 · Multi-Platform Social & Video**: X.com, Reddit, Hacker News, Product Hunt, public YouTube/Bilibili transcripts, and open community deep dives.
  - **L3 · Open-Source & Cross-Agent Transfer**: GitHub Skills, MCP Servers, and playbooks from Claude Code, Codex, OpenClaw, Grok Bot, Cursor, and n8n.
  - **L4 · Self-Adapting Domain Radar**: Automatically proposes 3–5 personalized topic tracks from your existing Muse files & goals during onboarding.
  - **L5 · Drop-In Inbox**: Paste any URL, multi-image screenshot set, PDF, video link, or snippet anytime into the dedicated side chat for instant evaluation.
  - **L6 · Endogenous Evolution Lab**: Weekly self-audit of your own repeated corrections (Mistake Coach), manual tasks repeated ≥3×/week, and idle/wasteful crons.
- **4-Track Absorption Engine**
  - `Track A · Direct Adopt` · `Track B · Derivative Adaptation` (extract principles from other agent frameworks and map them to native Muse primitives) · `Track C · Knowledge Archive` · `Track D · Negative Guardrail Extraction`.
- **5-Layer Zero-Trust Firewall**
  - `UNTRUSTED_EXTERNAL_DATA` data/instruction isolation + offline static code/skill scanner (`scripts/static_security_scan.py`) + outbound query DLP redaction + `T1–T3` source trust tiering + `L0–L3` approval gates.
- **7-View "Honest UI" Space Prototype**
  - Single-file, zero-dependency HTML dashboard — try it live at **[sultansah.github.io/muse-evolution-os](https://sultansah.github.io/muse-evolution-os/)**.
  - Keeps cards **pinned in place** when changing status under an active filter (prevents jarring jump-away mid-review), jumps & highlights related cards across filters, locks card ID/status during edits, and **never fakes backend buttons** (batches all decisions into a one-click copyable command dock).
- **Change Request (CR) Verification, Rollback & Anti-Entropy Pruning**
  - Pre-flight conflict scan → pre-change snapshots + `ROLLBACK.md` → sandbox Dry-Run (`hooks.dry_run`, new crons created `disabled` and tested manually first) → `D+7 / D+14 / D+30` telemetry → monthly pruning of unused skills and idle crons.

---

## System Architecture

```mermaid
flowchart TD
    S["6-Layer Sources (L1 Runtime Diff / L2 Social & Video / L3 OSS & Cross-Agent / L4 Domain / L5 Drop-In / L6 Endogenous)"]
    --> I["Zero-Trust Ingestion & 3-Tier Dedupe (Per-Source Circuit Breaker + 72h Watermark + Primary-Source Merge)"]
    --> B["5-Layer Security Firewall + Net Value Score (0-100) + 4-Track Routing"]
    --> U["7-View Muse Evolution Space (Honest Mode 1 Batch Sync Dock)"]
    --> E["L0-L3 Approval Gates -> Snapshot Backup -> Sandbox Dry-Run -> Read-Back Verify"]
    --> M["D+7/14/30 Telemetry + Weekly Meta-Tuning + Monthly Anti-Entropy Pruning + Optional Fleet Sync"]
```

---

## Repository Layout

```text
muse-evolution-os/
├── README.md                        # Chinese overview
├── README.en.md                     # English overview (this file)
├── LICENSE                          # MIT License
├── .github/workflows/ci.yml         # Automated Python & Space JS CI verification
├── prompts/
│   └── master-prompt.md             # Universal v2.0 Master Prompt (plug-and-play for any Muse)
├── docs/
│   ├── architecture.md              # Full architecture & upgrade blueprint
│   ├── deployment-guide.md          # 4-turn automated deployment guide for Meta Muse
│   ├── index.html                   # Live GitHub Pages build of the 7-view Space prototype
│   └── assets/                      # Brand visual assets (3:1 banner, 16:9 hero, 1:1 avatar, ambient loop)
├── scripts/
│   ├── watch_runtime_diff.py        # L1 zero-token runtime diff & P0/L1 detector (stdlib only)
│   ├── static_security_scan.py      # Layer-2 offline static code/skill security scanner (stdlib only)
│   └── build_space_data.py          # State aggregator & XSS-safe Space HTML builder (stdlib only)
└── space/
    └── index.html                   # Single-file 7-view interactive Space template
```

---

## 3-Minute Quick Start

### 1. Preview the 7-View Space Prototype
- **Online**: Open **[https://sultansah.github.io/muse-evolution-os/](https://sultansah.github.io/muse-evolution-os/)**
- **Offline**: Open [`space/index.html`](./space/index.html) directly in any browser (zero build step, zero CDN dependencies). Click **Load `state.json`** anytime to inspect real Muse data.

### 2. Run Built-In Zero-Dependency Self-Tests
```bash
python3 scripts/watch_runtime_diff.py --self-test
python3 scripts/static_security_scan.py --self-test
python3 scripts/build_space_data.py --self-test
```

### 3. Enable L1 Zero-Token Runtime Diff Inside Meta Muse VM
```bash
# 1. Initialize baseline manifest (zero false alerts)
python3 ~/workspace/evolution-os/scripts/watch_runtime_diff.py --init

# 2. Dry-run preview (read-only, ideal for hooks.dry_run)
python3 ~/workspace/evolution-os/scripts/watch_runtime_diff.py --dry-run --format markdown

# 3. Production Hook command (silent NOOP on zero change; exit code 2 on P0/L1 change)
python3 ~/workspace/evolution-os/scripts/watch_runtime_diff.py --run --quiet-noop --exit-code-on-change
```

### 4. Auto-Deploy Inside Any Meta Muse Instance
1. Create a dedicated native side chat in Meta Muse named **`Muse Evolution OS`** (or **`Muse 进化中枢`**) so scheduled task reports never pollute your main chat.
2. Upload `prompts/master-prompt.md`, `docs/architecture.md`, `space/index.html`, and `scripts/*.py` into that side chat.
3. Follow the **4-turn deployment sequence** in [`docs/deployment-guide.md`](./docs/deployment-guide.md) to initialize directories, verify self-tests, build your private Space, run a manual 24h dry-run, and enable automations only after inspection.

---

## Safety & Design Guardrails

- **Zero Secrets & Zero Telemetry**: All scripts use Python standard library only, make zero outbound network requests, and redact secret patterns (`API keys`, `tokens`, `private keys`) before writing diff excerpts.
- **Human-in-the-Loop Sovereignty**: External content is strictly quarantined as data; core file edits (`L2`) and external connectors/billing/publishing (`L3`) always require explicit confirmation and pre-change rollback snapshots.
- **Respectful Public Ingestion**: Public pages, RSS/Atom, and local runtime docs only — never bypass login walls, rate limits, or ToS.

---

## License

Released under the [MIT License](./LICENSE).
