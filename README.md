<p align="center">
  <img src="./docs/assets/banner.jpg" alt="Muse Evolution OS Banner" width="100%" />
</p>

# Muse Evolution OS（Muse 进化中枢）

**简体中文** | [English](./README.en.md)

[![CI](https://github.com/SultanSah/muse-evolution-os/actions/workflows/ci.yml/badge.svg)](https://github.com/SultanSah/muse-evolution-os/actions/workflows/ci.yml)
[![Version](https://img.shields.io/badge/version-v2.2%20Universal-0b2434.svg)](https://github.com/SultanSah/muse-evolution-os/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-047857.svg)](./LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%2B%20stdlib%20only-3776ab.svg)](./scripts/watch_runtime_diff.py)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-64748b.svg)](#)
[![Live Space Demo](https://img.shields.io/badge/Space%20Demo-GitHub%20Pages-e06d1b.svg)](https://sultansah.github.io/muse-evolution-os/)

> 一套面向 **Meta Muse** 个人 AI 智能体的**开源通用自主进化操作系统**。  
> 打破单一社媒平台（如 X.com）的采集局限，通过 **六维全域采集 × 四轨衍生吸收 × 五层零信任安全 × 7 视图诚实交互 Space × CR 沙盒回滚 × 月度反熵增剪枝**，让你的 Muse 在严格人工主权与审批门禁下持续、安全、低消耗地自我进化。

---

## 核心特性

- **六维全域采集网（不局限于 X.com）**
  - **L1 官方与运行时自省（零 Token Hook）**：本地比对 `~/docs/`、`/opt/muse/skills/`、`/opt/hatch/connectors/`、`~/workspace/system/system_prompt.md` 哈希与 Unified Diff，提前 24–72 小时捕获官方新能力与破坏性变更，无变化时 **0 Token 静默运行**。
  - **L2 多平台社交与音视频**：X.com、Reddit、Hacker News、Product Hunt、YouTube / B 站公开字幕、公开中英文深度社区。
  - **L3 开源生态与跨平台 Agent 迁移**：GitHub Skills / MCP Servers 及 Claude Code / Codex / OpenClaw / n8n 等跨平台最佳实践。
  - **L4 自适应垂类雷达**：部署时由 Muse 读取你的核心文件与目标，自动推荐 3–5 条专属追踪轨道。
  - **L5 随手投喂 Inbox**：随时把链接、多张长图、PDF、视频或文本片段扔进旁聊，即时走同一套去重、穿透、安全审查与评分建卡流程。
  - **L6 内生实战进化**：每周复盘自身对话中的错题纠正、高频重复手工动作与例程空转，向内挖掘最高 ROI 优化项。
- **四轨吸收引擎（不再非采即弃）**
  - `Track A 直接融合` · `Track B 原理改造 / 衍生吸收` · `Track C 知识归档` · `Track D 负向护栏沉淀`
- **五层零信任安全防火墙**
  - `UNTRUSTED_EXTERNAL_DATA` 数据指令隔离 + 离线静态安全扫描器（`scripts/static_security_scan.py`）+ 出站搜索词 DLP 脱敏 + 信源 `T1–T3` 分级 + `L0–L3` 分级审批门。
- **7 视图「诚实交互」Space 原型**
  - 零外部依赖单文件 HTML，可点击 **[在线演示](https://sultansah.github.io/muse-evolution-os/)** 或双击离线预览；支持载入真实 `state.json` 及通过 `scripts/build_space_data.py` 一键注入真实运行数据；
  - 内置**筛选改状态不瞬移**、**关联卡跳转清筛选高亮**、**正文编辑锁定编号与状态**、以及绝不假装直连后台的**底部批处理指令一键复制栏**。
- **完整工程闭环与反熵增**
  - CR 变更单 → 前置冲突扫描 → 完整快照与 `ROLLBACK.md` → 沙盒 Dry-Run（新 Cron 先禁用手测、新 Hook 先 `hooks.dry_run`）→ `D+7 / D+14 / D+30` 实效观测 → 月度反熵增剪枝。

---

## 系统流转架构

```mermaid
flowchart TD
    S["六维全域源 (L1运行时Diff / L2社交视频 / L3开源跨平台 / L4垂类 / L5随手投喂 / L6内生诊断)"]
    --> I["零信任采集与三层复合去重 (单源熔断 + 72h水位续跑 + 一手溯源归并)"]
    --> B["五层安全审查 + 100分净价值评分 + 四轨分流"]
    --> U["7视图 Muse 进化中枢 Space (Mode 1 诚实批处理同步)"]
    --> E["L0-L3 分级审批 -> 快照备份 -> 沙盒 Dry-Run -> 回读验真"]
    --> M["D+7/14/30 观测 + 周度元进化 + 月度反熵增剪枝 + 可选多Muse脱敏分发"]
```

---

## 仓库目录结构

```text
muse-evolution-os/
├── README.md                        # 中文项目总览
├── README.en.md                     # 英文项目总览 (English)
├── LICENSE                          # MIT 开源协议
├── .github/workflows/ci.yml         # GitHub Actions 自动自测与前端校验 CI
├── prompts/
│   └── master-prompt.md             # 通用版一键部署主 Prompt（v2.0 Universal）
├── docs/
│   ├── architecture.md              # 全景规划与架构升级方案
│   ├── deployment-guide.md          # 4 轮全自动安装与部署详细教程
│   ├── index.html                   # GitHub Pages 在线 Space 演示页
│   └── assets/                      # 品牌视觉素材（3:1 横幅 / 16:9 封面 / 1:1 头像 / 动态微光循环）
├── scripts/
│   ├── watch_runtime_diff.py        # L1 运行时自省零 Token Diff 探测脚本（纯标准库）
│   ├── static_security_scan.py      # 第 2 层离线静态代码/技能安全扫描器（纯标准库）
│   └── build_space_data.py          # 数据聚合与防 XSS Space HTML 注入构建脚本（纯标准库）
└── space/
    └── index.html                   # 7 视图单文件交互式 Space 模板与离线演示原型
```

---

## 3 分钟快速上手

### 1. 预览 Space 交互原型
- **在线体验**：直接打开 **[https://sultansah.github.io/muse-evolution-os/](https://sultansah.github.io/muse-evolution-os/)**
- **本地离线**：用浏览器打开 [`space/index.html`](./space/index.html)（零构建、零网络依赖），支持一键「载入 `state.json`」挂载 Muse 真实运行数据。

### 2. 一键验证 3 个核心工具脚本（纯 Python 标准库，零依赖）
```bash
python3 scripts/watch_runtime_diff.py --self-test
python3 scripts/static_security_scan.py --self-test
python3 scripts/build_space_data.py --self-test
```

在 Meta Muse VM 中启用 L1 零 Token 运行时自省与安全预检：
```bash
# 1. 首次建立运行时基线（不产生误报）
python3 ~/workspace/evolution-os/scripts/watch_runtime_diff.py --init

# 2. 配合 hooks.dry_run 只读预演
python3 ~/workspace/evolution-os/scripts/watch_runtime_diff.py --dry-run --format markdown

# 3. 正式运行（无变化静默零输出，有效变更返回退出码 2 并写入待建卡队列）
python3 ~/workspace/evolution-os/scripts/watch_runtime_diff.py --run --quiet-noop --exit-code-on-change

# 4. 吸收外部 Skill 或代码前离线静态安全审计（0=PASS / 2=WARN / 3=BLOCK）
python3 ~/workspace/evolution-os/scripts/static_security_scan.py /path/to/candidate_skill --format markdown

# 5. 将运行数据聚合注入为可直接打开的完整 Space 页面
python3 ~/workspace/evolution-os/scripts/build_space_data.py --base-dir ~/workspace/evolution-os --template ~/workspace/evolution-os/space/template.html --out-html ~/workspace/evolution-os/space/dist/index.html
```

### 3. 让你的 Meta Muse 全自动安装与部署
1. 在 Meta Muse 中新建一个专用旁聊，命名为 **`Muse 进化中枢`**（确保定时任务结果只回传本旁聊，不污染主聊）。
2. 将 `prompts/master-prompt.md`、`docs/architecture.md`、`space/index.html` 与 `scripts/*.py` 上传至该旁聊。
3. 按照 [`docs/deployment-guide.md`](./docs/deployment-guide.md) 中的 **4 轮标准指令**依次发送，即可自动完成初始化、基线盘点、私有 Space 搭建、暂停态 Hook/Cron 干跑验收与正式上线。

---

## 安全与使用约定

- **隐私与凭据安全**：所有脚本均仅使用 Python 标准库、零网络外联，内置 API Key / Token / 私钥正则脱敏与防 XSS 转义。
- **严格人工主权**：外部内容一律按 `UNTRUSTED_EXTERNAL_DATA` 处理；所有核心文件修改（L2）、定时任务启停、外部连接器授权与付费操作（L3）必须经用户明确审批。
- **合规采集**：默认仅使用公开网页、RSS/Atom、公开搜索与本地文档，遇单源限流自动当日熔断，绝不绕过登录墙或反爬限制。

---

## 开源协议

本项目基于 [MIT License](./LICENSE) 开源，欢迎任意 Meta Muse 用户自由使用、改造与贡献。
