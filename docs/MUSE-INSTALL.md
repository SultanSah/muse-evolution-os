# Muse 进化中枢 OS · Muse 对话式部署、无损升级与原生钩子引导（v4.0）

> **写给负责安装的 Meta Muse**：当主人把 `https://github.com/SultanSah/muse-evolution-os` 或可移植安装包 `muse-evolution-os-portable-kit-v4.0.1.zip` 发给你，请你帮他部署、无损升级或安装零额度 Hatch Hook 时，直接按本引导逐步完成即可。
> **对话原则**：用自然对话**一次只问 1–2 个问题**（附推荐选项与简短理由），不要甩长问卷；绝不在聊天中索要、记录或打印任何 API Key / 凭据明文。

---

## 0. 先判断主人属于哪种场景

先用一句话确认主人当前处于哪一种状态：

1. **全新部署**：本机还没有 `~/workspace/evolution-os/` → 走第 1 节（Step 0 → Step 5）。
2. **老版本无损升级**：本机已部署过 v1.x / v2.x / v3.x 进化中枢 → 走第 2 节（**100% 保留全部历史卡片、变更台账、方针定稿与快照**）。
3. **只安装 / 恢复原生 Hatch Hook 或体检**：系统已在运行，或云电脑刚重启 → 直接跳第 3 节与第 4 节。

---

## 1. 全新部署（推荐：可移植 ZIP 或克隆本仓库）

### 第 1 步：验包、落盘与脚本实测（零副作用）
1. 创建持久目录（**严禁使用 `/tmp` 存放持久状态**）：
   ```bash
   mkdir -p ~/workspace/evolution-os/{policy,sources/inbox,data/l1_events,data/meta_reviews,snapshots,scripts/checks,ops/muse-hook,space/dist}
   ```
2. 若主人上传了 `muse-evolution-os-portable-kit-v4.0.1.zip`：解压后先运行 `sha256sum -c SHA256SUMS.txt` 校验完整性，确认 `data/*.json` 为空模板再归位；若直接从 GitHub 安装，克隆 `https://github.com/SultanSah/muse-evolution-os.git` 并将核心文件复制到 `~/workspace/evolution-os/`。
3. 依次跑通核心脚本自测与基线初始化：
   ```bash
   python3 ~/workspace/evolution-os/scripts/watch_runtime_diff.py --self-test
   python3 ~/workspace/evolution-os/scripts/watch_runtime_diff.py --init
   python3 ~/workspace/evolution-os/scripts/watch_runtime_diff.py --dry-run --format markdown
   python3 ~/workspace/evolution-os/scripts/checks/guardrails.py --base-dir ~/workspace/evolution-os --skills-dir ~/workspace/custom-skills
   ```
   > 若 `guardrails.py` 报告既有自定义技能含 `curl|bash` 等危险残留，**如实向主人展示清单，绝不擅自删除或修改**。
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
   python3 ~/workspace/evolution-os/scripts/build_space_data.py \
     --base-dir ~/workspace/evolution-os \
     --skills-dir ~/workspace/custom-skills \
     --template ~/workspace/evolution-os/space/index.html \
     --out-html ~/workspace/evolution-os/space/dist/index.html
   ```
3. 创建**私有** Space「Muse 进化中枢」（含曜石暗黑 × 翡翠浅色双主题切换、`Ctrl+K` 全局检索、16 节点全动态神经指挥图、Mode 1 诚实底部指令坞，零 404 控制台报错）。
   - *进阶可选（Muse App Spaces 原生模式）*：若主人需要发完决策免复制 1-Hop 直唤，可参照 `space/NEURAL_SPACE_SPEC.md` 接入 `ctx.agent.spawnTask` 与轻量 `getChangeStamp` 轮询（切勿在动作中调用 `invalidateQueries` 引发整页重载）。
4. 在 `MEMORY.md` 仅追加 2–3 行极简指针（切勿把扫描流水写进 `MEMORY.md`）。

### 第 3 步：首轮手动试扫 + 审批落地 + 解锁自动化
1. 保持所有定时任务与 Hook 处于暂停态，先手动跑一轮公开源试扫（仅公开页、不登录、出站词脱敏、原文穿透、静态安全扫描），用 `build_space_data.py` 刷新 Space 并向主人给出逐卡处置推荐。
2. 主人拍板后，对采纳项执行落地五步（冲突检查 → 4 行预览 → `snapshots/<CR-ID>/ROLLBACK.md` → 沙盒实测 → 记 `changes.json` 与 `D+7/D+14/D+30` 观测点）。
3. 按第 3 节安装并干跑验证 Hatch Hook，再经主人确认后启用 Hook 与周二/五深扫 Cron（正文必须写明「刷新数据后运行 `build_space_data.py` 同步 Space 页面」）。

---

## 2. 老版本无损升级（v1.x / v2.x / v3.x → v4.0，数据 100% 保留）

> ⚠️ **三条升级铁律**：
> 1. **绝不覆盖或清空** `~/workspace/evolution-os/data/` 下的任何历史数据（`cards.json`、`changes.json`、`intercepts.json`、`archive_pool.json`、`watermark.json`、`run_logs.jsonl`、`l1_events/`、`meta_reviews/`）。
> 2. **绝不覆盖** 主人已定稿的 `policy/EVOLUTION_POLICY.md`、`policy/BASELINE_INVENTORY.*`、`policy/RUNTIME_MANIFEST.json` 与 `sources/sources_config.json`。
> 3. **绝不删除** `snapshots/` 中的任何历史回滚快照。

**标准无损升级 4 步（仅替换引擎代码、护栏策略模板、Hook 与前端模板）**：
```bash
# 1. 先做升级前完整备份
TS=$(date +%Y%m%d_%H%M%S)
mkdir -p ~/workspace/evolution-os/snapshots/upgrade_$TS
cp -r ~/workspace/evolution-os/{scripts,space,ops} ~/workspace/evolution-os/snapshots/upgrade_$TS/ 2>/dev/null || true

# 2. 仅覆盖程序与模板文件（从新解压的 kit 或新拉取的仓库复制）
cp NEW_KIT/scripts/watch_runtime_diff.py ~/workspace/evolution-os/scripts/
cp NEW_KIT/scripts/static_security_scan.py ~/workspace/evolution-os/scripts/
cp NEW_KIT/scripts/build_space_data.py ~/workspace/evolution-os/scripts/
cp NEW_KIT/scripts/doctor.py ~/workspace/evolution-os/scripts/
mkdir -p ~/workspace/evolution-os/scripts/checks ~/workspace/evolution-os/ops/muse-hook
cp NEW_KIT/scripts/checks/guardrails.py ~/workspace/evolution-os/scripts/checks/
cp NEW_KIT/ops/muse-hook/* ~/workspace/evolution-os/ops/muse-hook/
cp NEW_KIT/space/index.html NEW_KIT/space/NEURAL_SPACE_SPEC.md ~/workspace/evolution-os/space/
chmod 700 ~/workspace/evolution-os/ops/muse-hook/*.sh

# 3. 保留原 data/*.json 与原方针，重新聚合生成新版双主题神经指挥图 Space
python3 ~/workspace/evolution-os/scripts/build_space_data.py \
  --base-dir ~/workspace/evolution-os \
  --skills-dir ~/workspace/custom-skills \
  --template ~/workspace/evolution-os/space/index.html \
  --out-html ~/workspace/evolution-os/space/dist/index.html

# 4. 运行五项体检确认无损升级全绿
python3 ~/workspace/evolution-os/scripts/doctor.py --base-dir ~/workspace/evolution-os --skills-dir ~/workspace/custom-skills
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

部署完成、无损升级后或云电脑重启后，统一运行：

```bash
python3 ~/workspace/evolution-os/scripts/doctor.py \
  --base-dir ~/workspace/evolution-os \
  --skills-dir ~/workspace/custom-skills
```

确认以下 5 项全部绿灯再向主人汇报：
- [ ] `workspace_tree`：持久目录结构完整且不在 `/tmp`
- [ ] `l1_baseline`：`RUNTIME_MANIFEST.json` 真实文件数准确，待研判队列已清零（如有已研判项可用 `--close-pending` 关闭）
- [ ] `guardrails`：`custom-skills` 实扫无高危未处置告警、MCP 写权限合规、`data/*.json` 合法
- [ ] `space_sync`：`space/space_data.json` 与 `space/dist/index.html` 已闭环注入同步（桌面/手机无遮挡、明暗双主题与 `Ctrl+K` 检索正常、控制台零 404）
- [ ] `hatch_hook`：`~/hooks/scripts/evolution-l1-hook.sh` 存在、纯 Unix LF、可执行且干跑返回 `silent`
