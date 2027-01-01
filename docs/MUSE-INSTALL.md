# Muse 进化中枢 OS · Muse 对话式部署、无损升级与原生钩子引导（v5.4）

> **写给负责安装的 Meta Muse**：当主人把 `https://github.com/SultanSah/muse-evolution-os` 或可移植安装包 `muse-evolution-os-portable-kit-v5.4.2.zip` 发给你，请你帮他部署、无损升级或安装零额度 Hatch Hook 时，遵循 **0 号四核执行宪章（SOUL × AGENTS × USER × MEMORY）** 直接按本引导完成。
> **对话原则**：用自然对话**一次只问 1–2 个问题**（附推荐选项与简短理由，绝不空手丢选择题）；卡点只用三要素直说；绝不在聊天中索要、记录或打印任何 API Key / 凭据明文。
> **极简捷径**：v5.4 已内置统一总控 CLI `scripts/evo.py`，全新安装、无损升级、刷新 Space、体检、L5 投喂、关闭 L1 队列，以及四核执行宪章套件（`gate` / `quality-gate` / `lint-reply` / `core-snippets` / `core-check` / `soul-snippet` / `agents-snippet` / `user-snippet` / `memory-snippet`）、决策复核桥（`decision`）、三件套基座（`principles` / `goals` / `eval-blind`）、10 大高阶思考引擎（`think`）和技能防拉地毯锁审计（`skills-lock` / `skills-audit`）全部只需 **1 条命令**。

---

## 0. 先判断主人属于哪种场景

先用一句话确认主人当前处于哪一种状态：

1. **全新部署**：本机还没有 `~/workspace/evolution-os/` → 走第 1 节（Step 0 → Step 5）。
2. **老版本无损升级**：本机已部署过 v1.x / v2.x / v3.x 进化中枢 → 走第 2 节（**100% 保留全部历史卡片、变更台账、方针定稿与快照**）。
3. **只安装 / 恢复原生 Hatch Hook 或体检**：系统已在运行，或云电脑刚重启 → 直接跳第 3 节与第 4 节。

---

## 1. 全新部署（推荐：可移植 ZIP 或克隆本仓库）

### 第 1 步：1 条命令完成验包、落盘、建基线、封存内核与装钩子（零副作用）
1. 解压 `muse-evolution-os-portable-kit-v5.4.2.zip`（或克隆仓库 `https://github.com/SultanSah/muse-evolution-os.git`），然后直接运行 **1 条总控命令**（内部自动验 `SHA256SUMS.txt`、拒绝 `/tmp`、归位持久目录树与 `policy/EXECUTION_CHARTER.md`、初始化 L1 基线、封存 `policy/SURVIVAL_KERNEL.sha256` 不可变生存内核、初始化 `policy/SKILL_LOCK.json` 技能哈希锁、安装未启用的 Hatch Hook 到 `~/hooks/scripts/`、闭环生成 `space/dist/index.html` 并执行五项体检）：
   ```bash
   python3 <解压目录或仓库>/scripts/evo.py install --source <解压目录或仓库>
   ```
2. 再跑三条只读干跑与审计确认：
   ```bash
   python3 ~/workspace/evolution-os/scripts/watch_runtime_diff.py --dry-run --format markdown
   HATCH_HOOK_DRY_RUN=1 ~/hooks/scripts/evolution-l1-hook.sh
   python3 ~/workspace/evolution-os/scripts/evo.py skills-audit
   ```
   > 若体检中的 `guardrails` 报告既有自定义技能含 `curl|bash` 等危险残留，**如实向主人展示清单，绝不擅自删除或修改**。
4. 通读主人现有的核心 5 文件（`IDENTITY/SOUL/AGENTS/USER/MEMORY`）、技能实扫数、现有 Cron/Hook 与本地时区，落盘 `policy/BASELINE_INVENTORY_<日期>.md`，然后用自然对话向主人确认以下 **5 项关键口径**（每题附推荐，可一次问 2 题或让主人回复「全按推荐」）：
   - 与既有进化/复盘机制合并运行，不双轨？（推荐：**合并**）
   - 巡检节奏：L1 每日零 Token + 深扫周二/五 09:00 + 周日元复盘 + 每月 1 日剪枝？（推荐：**采纳**）
   - 建卡上限：每日 ≤5 张、净价值 ≥70 建卡、55–69 归档池、P0 免上限置顶？（推荐：**采纳**）
   - L4 垂类雷达 3–5 条赛道（根据你刚读到的主人主线主动起草建议）。
   - 多 Muse 分发默认开关？（推荐：**默认关闭，仅产脱敏校验包逐次审批**）

### 第 2 步：定稿方针 + 构建双主题全动态神经指挥图 Space
1. 按主人拍板定稿 `policy/EVOLUTION_POLICY.md` 与 `sources/sources_config.json`。
2. 聚合真实数据并闭环注入 Space 页面（空态诚实显示 0 卡，绝不显示假演示数据）：
   ```bash
   python3 ~/workspace/evolution-os/scripts/evo.py sync
   ```
3. 创建**私有** Space「Muse 进化中枢」（含曜石暗黑 × 翡翠浅色双主题切换、`Ctrl+K` 全局检索、16 节点全动态神经指挥图、Mode 1 诚实底部指令坞，零 404 控制台报错）。
   - *进阶可选（Muse App Spaces 原生模式）*：若主人需要发完决策免复制 1-Hop 直唤，可参照 `space/NEURAL_SPACE_SPEC.md` 接入 `ctx.agent.spawnTask` 与轻量 `getChangeStamp` 轮询（切勿在动作中调用 `invalidateQueries` 引发整页重载）。
4. 在 `MEMORY.md` 仅追加 2–3 行极简指针（切勿把扫描流水写进 `MEMORY.md`）。

### 第 3 步：首轮手动试扫 + 审批落地 + 解锁自动化
1. 保持所有定时任务与 Hook 处于暂停态，先手动跑一轮公开源试扫（仅公开页、不登录、出站词脱敏、原文穿透、静态安全扫描），用 `build_space_data.py` 刷新 Space 并向主人给出逐卡处置推荐。
2. 主人拍板后，对采纳项执行落地五步（冲突检查 → 4 行预览 → `snapshots/<CR-ID>/ROLLBACK.md` → 沙盒实测 → 记 `changes.json` 与 `D+7/D+14/D+30` 观测点）。
3. 按第 3 节安装并干跑验证 Hatch Hook，再经主人确认后启用 Hook 与周二/五深扫 Cron（正文必须写明「刷新数据后运行 `build_space_data.py` 同步 Space 页面」）。

---

## 2. 老版本无损升级（v1.x / v2.x / v3.x / v4.x / v5.x → v5.4，数据 100% 保留）

> ⚠️ **三条升级铁律（已写入 `evo.py upgrade` 代码硬护栏）**：
> 1. **绝不覆盖或清空** `~/workspace/evolution-os/data/` 下的任何历史数据（含 `cards.json`、`changes.json`、`data/decisions/` 私有决策历史等）。
> 2. **绝不覆盖** 主人已定稿或已封存的 `policy/EVOLUTION_POLICY.md`、`policy/SURVIVAL_KERNEL.md`、`policy/SURVIVAL_KERNEL.sha256`、`policy/SKILL_LOCK.json`、`policy/DESIGN_PRINCIPLES.md`、`policy/PROJECT_GOALS.md`、`policy/decision_bridge.json`、`policy/BASELINE_INVENTORY.*`、`policy/RUNTIME_MANIFEST.json` 与 `sources/sources_config.json`。
> 3. **绝不删除** `snapshots/` 中的任何历史回滚快照。

**1 条命令完成标准无损升级（自动先快照备份到 `snapshots/upgrade_<TS>/` → 验包 → 仅更新引擎/思考与锁引擎/Hook/Space 模板 → 重刷 Space → 跑五项体检）**：
```bash
python3 <新版解压目录或仓库>/scripts/evo.py upgrade --from <新版解压目录或仓库>
HATCH_HOOK_DRY_RUN=1 ~/hooks/scripts/evolution-l1-hook.sh
python3 ~/workspace/evolution-os/scripts/evo.py skills-audit
```

---

## 3. 安装原生零额度 Hatch Hook 套件（`ops/muse-hook/`）

本仓库已内置原生适配 Meta Muse `$HATCH_HOOK_RUNTIME` 的零额度钩子（空转调用 `silent` **0 Token 消耗**，有真实变更或连续 5 次异常才 `wake` 唤醒）：

```bash
mkdir -p ~/hooks/scripts ~/hooks/state
cp ~/workspace/evolution-os/ops/muse-hook/evolution-l1-hook.sh ~/hooks/scripts/
cp ~/workspace/evolution-os/ops/muse-hook/evolution-guardrails-hook.sh ~/hooks/scripts/
chmod 700 ~/hooks/scripts/evolution-l1-hook.sh ~/hooks/scripts/evolution-guardrails-hook.sh

# 必须先干跑确认返回 {"action":"silent",...}
HATCH_HOOK_DRY_RUN=1 ~/hooks/scripts/evolution-l1-hook.sh
HATCH_HOOK_DRY_RUN=1 ~/hooks/scripts/evolution-guardrails-hook.sh
```

随后将 `ops/muse-hook/evolution-l1-hook.definition.json`（及可选的 `evolution-guardrails-hook.definition.json`）注册到 Hatch Hook 目录（初始 `enabled: false`，经主人批准后再启用）。

---

## 4. 一键五项健康体检 & 云电脑重启恢复验收清单

部署完成、无损升级后或云电脑重启后，统一运行 **1 行命令**：

```bash
python3 ~/workspace/evolution-os/scripts/evo.py doctor
```

确认以下 5 项全部绿灯再向主人汇报：
- [ ] `workspace_tree`：持久目录结构完整且不在 `/tmp`
- [ ] `l1_baseline`：`RUNTIME_MANIFEST.json` 真实文件数准确，待研判队列已清零（如有已研判项可用 `--close-pending` 关闭）
- [ ] `guardrails`：`custom-skills` 实扫无高危未处置告警、MCP 写权限合规、`SURVIVAL_KERNEL.sha256` 封存哈希完整、`data/*.json` 合法
- [ ] `space_sync`：`space/space_data.json` 与 `space/dist/index.html` 已闭环注入同步（桌面/手机无遮挡、明暗双主题、`⌘K` 检索、Tab 5 思考实验室与实时贝叶斯计算器正常、控制台零 404）
- [ ] `hatch_hook`：`~/hooks/scripts/evolution-l1-hook.sh` 存在、纯 Unix LF、可执行且干跑返回 `silent`
- [ ] `skills_audit`（推荐）：运行 `evo.py skills-audit` 确认无 `[SL-RUGPULL]` 静默篡改与 `[SL-BLOAT]` 上下文膨胀告警
