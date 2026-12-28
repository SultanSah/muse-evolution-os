<p align="center">
  <img src="./docs/assets/banner.jpg" alt="Muse Evolution OS Banner" width="100%" />
</p>

# Muse Evolution OS（Muse 进化中枢）

**简体中文** | [English](./README.en.md)

[![CI](https://github.com/SultanSah/muse-evolution-os/actions/workflows/ci.yml/badge.svg)](https://github.com/SultanSah/muse-evolution-os/actions/workflows/ci.yml)
[![Version](https://img.shields.io/badge/version-v3.1%20Universal-0b2434.svg)](https://github.com/SultanSah/muse-evolution-os/releases/latest)
[![License: MIT](https://img.shields.io/badge/License-MIT-047857.svg)](./LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%2B%20stdlib%20only-3776ab.svg)](./scripts/watch_runtime_diff.py)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-64748b.svg)](#)
[![Live Space Demo](https://img.shields.io/badge/Neural%20Space-GitHub%20Pages-c98a3b.svg)](https://sultansah.github.io/muse-evolution-os/)

> 一套面向 **Meta Muse** 的**开源通用自主进化操作系统（v3.1 生产核验版）**。  
> 经过真实 Meta Muse 实例从 Step 0 验包、L1 1,733 文件基线、首轮试扫落地 CR 到 Step 5 全面核验的闭环实战反哺，融合 **全动态神经指挥图 Space × 零隐私可移植安装包（SHA-256 验包）× 确定性护栏套件 × 六维全域采集 × 四轨衍生吸收 × 沙盒回滚与反熵增剪枝**，开箱即用、零第三方依赖。

> [!TIP]
> ### 2 步极速上手（任意 Meta Muse 通用）
> 1. **在线预览效果**：直接打开全动态神经指挥图 Space 演示 → **[https://sultansah.github.io/muse-evolution-os/](https://sultansah.github.io/muse-evolution-os/)**
> 2. **一键自动安装**：直接下载可移植安装包 **[`muse-evolution-os-portable-kit-v3.1.0.zip`](https://github.com/SultanSah/muse-evolution-os/releases/download/v3.1.0/muse-evolution-os-portable-kit-v3.1.0.zip)**（[查看 Release 与 SHA-256](https://github.com/SultanSah/muse-evolution-os/releases/latest)），在 Meta Muse 新建专用旁聊 **`Muse 进化中枢`**，上传该 ZIP 后直接复制发送下面这句话即可：
>
> ```text
> 请解压我上传的 muse-evolution-os-portable-kit-v3.1.0.zip，读取包内的 INSTALL_PROMPT.md，严格按 Step 0 → Step 5 分步为我安装与验收「Muse 进化中枢 OS」。每步完成后停下用三栏汇报并等我拍板，不要跳步，也不要提前开启定时任务。
> ```

---

## v3.1 核心升级亮点（源自真实 Muse 部署与全量核验反哺）

- **全动态神经指挥图 Space（Live Demo）**
  - 打开 **[在线神经指挥图演示](https://sultansah.github.io/muse-evolution-os/)** 或本地直接双击 [`space/index.html`](./space/index.html) 体验：
  - **活体神经舞台**：Canvas 粒子脑云呼吸旋转 + 双刻度轨道环反向转动 + 16 枚双环放射交互节点（外圈提案卡 + 内圈 L1–L5/CR/技能库/自动化）+ 双向脉冲流 + 随机生长突触 + 周期全图激活波 + 悬停邻居点亮与点击涟漪爆发（右上角支持一键切换「全动态 / 静态省电」）。
  - **诚实自动化状态带 & 5 栏遥测面板**：明确区分「待命」与「执行中」（绝不假装在跑），内置周期自动推算的永不过期倒计时、午夜 `00:` 制实时时钟、SVG 圆形评分环、运行日志打字机与 D+7/D+14/D+30 观测倒计时。
  - **10 项 WebView/移动端实测修复内置**：底部节点避让指令坞、筛选/搜索不瞬移、同卡改选决策自动替换防冲突、跨筛选保留选中态、剪贴板失败不假报成功、移动端两列自适应零溢出。
- **开箱即用可移植安装包（Portable Kit + SHA-256 验包）**
  - 在 [Releases](https://github.com/SultanSah/muse-evolution-os/releases/latest) 直接下载 `muse-evolution-os-portable-kit-v3.1.0.zip`，连同 [`prompts/install-prompt.md`](./prompts/install-prompt.md) 发给任意 Meta Muse，即可按 **Step 0（SHA-256 验包）→ Step 5（全面对账验收）** 自动部署；
  - 任何用户也可运行 `python3 scripts/package_portable_kit.py` 一键重打包最新的零隐私校验包（内置隐私防泄漏门禁与空 `data/*.json` 模板）。
- **确定性运行时护栏套件（Prompt → Setup 实测沉淀）**
  - [`scripts/checks/guardrails.py`](./scripts/checks/guardrails.py)：离线只读巡检全部 `custom-skills/*/SKILL.md` 危险模式（自动忽略禁止/反例行）、核查 MCP 写权限是否带 `waiver`、校验 `RUNTIME_MANIFEST.json` 与 `data/*.json` 完整性；
  - [`policy/FREE_MODEL_PRIVACY_GUARDRAIL.md`](./policy/FREE_MODEL_PRIVACY_GUARDRAIL.md)：禁止敏感任务路由至可能留存训练的 `:free` 通道；
  - [`policy/MCP_SKILLS_GA_PLAN.md`](./policy/MCP_SKILLS_GA_PLAN.md)：针对 MCP 服务器动态下发技能的前置来源白名单与只读默认治理预案。
- **L1 零 Token 自省防误报 & 数据—页面闭环同步**
  - [`scripts/watch_runtime_diff.py`](./scripts/watch_runtime_diff.py)：实测修复 `self_improvement` 后台笔记关键词误报 P0 的问题，内置 `--close-pending` 一键研判关闭队列并写审计日志（8 项回归断言）；
  - [`scripts/build_space_data.py`](./scripts/build_space_data.py)：实时扫描技能目录（不写死技能数），聚合 `data/*.json` 输出 `space/space_data.json` 并以幂等、防 XSS 方式直接注入 `space/index.html`，彻底闭合“只刷数据页面不更新”的缺口。

---

## 系统流转架构

```mermaid
flowchart TD
    S["六维全域源 (L1零Token Diff / L2社交视频 / L3开源跨Agent / L4垂类雷达 / L5投喂Inbox / L6内生体检)"]
    --> I["零信任采集与三层复合去重 (单源熔断 + 72h水位续跑 + 一手溯源)"]
    --> B["静态安全扫描 + 确定性护栏(guardrails.py) + 100分净价值路由 + 四轨分流"]
    --> U["全动态神经指挥图 Space (build_space_data.py 闭环注入 + Mode 1 指令坞)"]
    --> E["L0-L3 分级审批 -> 快照与 ROLLBACK.md -> 沙盒 Dry-Run -> Step 5 全面核验"]
    --> M["D+7/14/30 观测 + 周度元复盘 + 月度反熵增剪枝 + 零隐私可移植重打包"]
```

---

## 仓库目录结构

```text
muse-evolution-os/
├── README.md                            # 中文总览
├── README.en.md                         # English Overview
├── LICENSE                              # MIT 开源协议
├── .github/workflows/ci.yml             # 5 套 Python 自测 + 安全狗食测试 + Space 前端与水合测试 CI
├── prompts/
│   ├── install-prompt.md                # ★ v3.1 精简 6 步实操安装与验收 Prompt（Step 0 → Step 5）
│   └── master-prompt.md                 # 完整版一键部署主 Prompt
├── policy/
│   ├── EVOLUTION_POLICY_TEMPLATE.md     # 进化方针模板（合并总管层/节奏/阈值/L4/审批门）
│   ├── FREE_MODEL_PRIVACY_GUARDRAIL.md  # 免费模型通道隐私护栏（敏感任务禁走 :free）
│   └── MCP_SKILLS_GA_PLAN.md            # MCP Skills 动态分发前置治理预案
├── sources/
│   ├── sources_config.json              # L1–L6 通用信源与评分阈值配置模板
│   └── inbox/.gitkeep                   # L5 随手投喂目录占位
├── data/                                # 干净空数据模板（cards/intercepts/archive_pool/changes/watermark）
├── scripts/
│   ├── watch_runtime_diff.py            # L1 零 Token 运行时自省 Diff（含 self_improvement 防误报）
│   ├── checks/guardrails.py             # 确定性护栏巡检（技能扫描 + MCP waiver + JSON 完整性）
│   ├── static_security_scan.py          # 采纳前 10 规则静态安全防火墙
│   ├── build_space_data.py              # 聚合真实数据 + 实扫技能数 + 防 XSS 注入 Space 页面
│   ├── package_portable_kit.py          # 一键打包零隐私可移植安装包 + 生成 SHA256SUMS.txt（强制 Unix LF）
│   ├── test_e2e_pipeline.py             # Step 0 → Step 5 全链路端到端实景集成测试
│   └── test_space_frontend.js           # Node 零依赖前端语法、空态/水合、防 XSS 与零 404 回归测试
├── space/
│   ├── index.html                       # 全动态神经指挥图单文件 Space（支持数据注入与离线演示）
│   └── NEURAL_SPACE_SPEC.md             # 神经指挥图视觉、动效与 10 项避坑规范
└── docs/
    ├── architecture.md                  # 全景规划与架构升级方案
    ├── deployment-guide.md              # 详细部署手册
    ├── index.html                       # GitHub Pages 在线演示（与 space/index.html 字节一致）
    └── assets/                          # 品牌视觉素材（3:1 横幅 / 16:9 封面 / 1:1 头像 / 动态循环）
```

---

## 3 分钟快速上手

### 方式 A：直接下载可移植安装包发给你的 Meta Muse（最推荐）
1. 直接点击下载 **[`muse-evolution-os-portable-kit-v3.1.0.zip`](https://github.com/SultanSah/muse-evolution-os/releases/download/v3.1.0/muse-evolution-os-portable-kit-v3.1.0.zip)**（或前往 [Latest Release](https://github.com/SultanSah/muse-evolution-os/releases/latest) / 本地运行 `python3 scripts/package_portable_kit.py` 自行打包）。
2. 在 Meta Muse 中新建专用旁聊 **`Muse 进化中枢`**，上传该 ZIP（包内已包含 `INSTALL_PROMPT.md` 与 `SHA256SUMS.txt`），发送顶部提示框中的一句话开场指令即可。
3. 让 Muse 严格按 **Step 0 → Step 5** 分步执行（每步停下汇报并等待你拍板），即可自动完成验包、L1 建基线、护栏巡检、私有神经指挥图 Space 搭建、首轮试扫与全面验收。

### 方式 B：在线预览与本地全套自测（纯标准库，零依赖）
- **在线体验全动态神经指挥图**：**[https://sultansah.github.io/muse-evolution-os/](https://sultansah.github.io/muse-evolution-os/)**
- **一键运行全部 7 项自动化自测与端到端集成测试**：
```bash
python3 scripts/watch_runtime_diff.py --self-test
python3 scripts/checks/guardrails.py --self-test
python3 scripts/static_security_scan.py --self-test
python3 scripts/build_space_data.py --self-test
python3 scripts/package_portable_kit.py --self-test
python3 scripts/test_e2e_pipeline.py
node scripts/test_space_frontend.js
```

### 常用运行命令（Meta Muse VM 内）
```bash
# 1. 初始化 L1 基线并干跑验证 NOOP
python3 ~/workspace/evolution-os/scripts/watch_runtime_diff.py --init
python3 ~/workspace/evolution-os/scripts/watch_runtime_diff.py --dry-run --format markdown

# 2. L1 每日 Hook 命令（无变更静默 0 输出，有效变更退出码 2 唤醒；研判后 --close-pending 清零）
python3 ~/workspace/evolution-os/scripts/watch_runtime_diff.py --run --quiet-noop --exit-code-on-change
python3 ~/workspace/evolution-os/scripts/watch_runtime_diff.py --close-pending --decision "说明性更新不建卡"

# 3. 确定性护栏巡检（技能扫描 + MCP 只读核查 + 数据 JSON 校验）
python3 ~/workspace/evolution-os/scripts/checks/guardrails.py --base-dir ~/workspace/evolution-os --skills-dir ~/workspace/custom-skills

# 4. 聚合最新数据 + 实扫技能数，并闭环同步注入 Space 页面
python3 ~/workspace/evolution-os/scripts/build_space_data.py \
  --base-dir ~/workspace/evolution-os \
  --skills-dir ~/workspace/custom-skills \
  --template ~/workspace/evolution-os/space/index.html \
  --out-html ~/workspace/evolution-os/space/dist/index.html

# 5. 生成脱敏可移植安装包（供多 Muse 审批后分发）
python3 scripts/package_portable_kit.py --version 3.1.0
```

---

## 安全与铁律

- **零外部依赖、零后台外联**：全部脚本仅用 Python 标准库，内置凭据脱敏、防 XSS 转义与打包隐私防泄漏门禁。
- **数据与指令隔离**：外部内容一律按 `UNTRUSTED_EXTERNAL_DATA` 对待，仅公开来源、不登录抓取、单源限流立即当日熔断。
- **诚实与人工主权**：未读不说已读、未实测不标已落地、任务状态带诚实区分待命与执行中；所有核心改动（L2）、连接/付费/对外分发（L3）必须经用户逐次拍板并保留 `ROLLBACK.md`。

---

## 开源协议

基于 [MIT License](./LICENSE) 开源，欢迎任意 Meta Muse 用户自由使用、衍生与贡献。
