# Muse 进化中枢 OS——通用版自动安装与部署详细教程

> **适用对象**：任意 Meta Muse 用户（个人主力 Muse、协作/垂类 Muse 或团队分发复用）。  
> **目标**：无需手敲任何 Linux 命令——在任意 Muse 中新建专用旁聊、上传配套 4 个文件、按顺序发送 **4 轮标准指令**，Muse 即可自动完成目录初始化、脚本安装自测、用户现状自适配盘点、私有 Space 搭建、暂停态定时任务与零 Token Hook 配置、首轮试扫验收与正式上线。  
> **预计全程耗时**：约 10–15 分钟（用户实际操作约 3 分钟）。

---

## 部署流程总览

```mermaid
flowchart LR
    P0["准备阶段\n建专用旁聊「Muse 进化中枢」\n上传 4 份通用配套文件"] --> T1["第 1 轮指令\n自动装目录/跑L1自测\n自适配盘点并提≤5问"]
    T1 --> T2["第 2 轮指令\n定稿方针 + 建私有Space\n建暂停态Hook与Cron并干跑"]
    T2 --> T3["第 3 轮指令\n手动24h全域试扫\n+ L5随手投喂实测"]
    T3 --> T4["第 4 轮指令\n验收Space批处理回写\n正式解锁启用定时任务"]
    T4 --> RUN["日常静默运行\n无事零打扰·有新卡5行摘要\n随时随手投喂"]
```

## 快速路线选择

- **路线 A（最推荐 · 1 个 ZIP 搞定）**：直接下载 Release 中的 **`muse-evolution-os-portable-kit-v3.1.0.zip`**，连同 [`prompts/install-prompt.md`](../prompts/install-prompt.md) 发给你的 Meta Muse，按 **Step 0 → Step 5** 自动完成验包、建基线、护栏体检、神经指挥图 Space 搭建与全面核验。
- **路线 B（手动分步上传 · 4 轮对话法）**：按下方准备阶段与 4 轮指令逐步推进。

---

## 准备阶段（1 分钟）：建旁聊 + 上传通用文件

### 1. 必须新建一个专用旁聊（Side Chat）
- 在 Meta Muse 客户端或 `muse.ai` 网页版新建一个原生旁聊，命名为：**`Muse 进化中枢`**。
- **原因**：Meta Muse 会将在某旁聊中创建的定时任务、Hook 与监控结果自动回传至该旁聊。在专用旁聊中部署可天然隔离日常主聊与其他专项旁聊，做到互不干扰。

### 2. 准备好通用配套文件
直接将以下文件（或直接上传 **`muse-evolution-os-portable-kit-v3.1.0.zip`**）拖拽至 **`Muse 进化中枢`** 旁聊窗口即可（无需开启额外桥接或电脑接管权限）：
1. `prompts/master-prompt.md`（或精简 6 步版 `prompts/install-prompt.md`）
2. `docs/architecture.md`（完整架构参考）
3. `space/index.html` 与 `space/NEURAL_SPACE_SPEC.md`（全动态神经指挥图诚实静态前端模板与规格）
4. `scripts/watch_runtime_diff.py`、`scripts/checks/guardrails.py`、`scripts/static_security_scan.py`、`scripts/build_space_data.py`

---

## 第 1 轮：自动落盘文件 + L1/护栏脚本自测 + 自适应现状盘点

> **操作**：将上述文件附在消息里，复制下面整段指令发送给 **`Muse 进化中枢`** 旁聊。

```text
我已上传「Muse 进化中枢 OS（通用版 v3.1）」的全套规划、主 Prompt、神经指挥图 Space 前端模板与核心脚本。
请你严格遵循主 Prompt 与架构文档的全部规范，自动适配我的当前环境并开始安装部署。

本轮（Phase 1 · Step 1）先只执行以下 4 件事，做完后停下来汇报，不要跳步，也不要擅自开启任何定时任务：

1. 建立持久化目录树：在 ~/workspace/evolution-os/ 下创建完整子目录：
   policy/、sources/inbox/、data/l1_events/、data/meta_reviews/、snapshots/、scripts/checks/、space/
   严禁把任何持久状态放进 /tmp，也严禁把流水和候选列表写入 ~/MEMORY.md。

2. 安装并实测 L1 与护栏脚本：
   - 将脚本归位至 ~/workspace/evolution-os/scripts/ 并赋可执行权限；
   - 运行 `python3 ~/workspace/evolution-os/scripts/watch_runtime_diff.py --self-test`（8 项断言 PASS）；
   - 运行 `python3 ~/workspace/evolution-os/scripts/watch_runtime_diff.py --init` 建立当前 Muse VM 的真实基线清单；
   - 运行 `python3 ~/workspace/evolution-os/scripts/watch_runtime_diff.py --dry-run --format markdown` 验证返回 NOOP；
   - 运行 `python3 ~/workspace/evolution-os/scripts/checks/guardrails.py --base-dir ~/workspace/evolution-os --skills-dir ~/workspace/custom-skills` 如实汇报既有技能扫描告警（绝不擅自删除）。

3. 归档参考文档与前端模板：
   - 将架构方案、策略模板与主 Prompt 存入 ~/workspace/evolution-os/policy/；
   - 将 space/index.html 与 space/NEURAL_SPACE_SPEC.md 存入 ~/workspace/evolution-os/space/，作为构建真实 Space 的标准模板与微交互基准。

4. 执行自适应现状基线盘点（零重复提问）：
   - 通读我现有的核心文件（IDENTITY.md / SOUL.md / AGENTS.md / USER.md / MEMORY.md）、~/memory/（如有）、~/workspace/custom-skills/、cron.list、hooks.list、已有 Spaces、Goals 及我的本地时区；
   - 整理出 8 维现状盘点摘要，并据此初步推荐 3–5 条适合我的 L4 垂类追踪方向；
   - 仅就真正查不到或需我拍板的配置项提出最多 5 个问题，且每一题必须附你的明确推荐选项与简短理由。

汇报格式严格分三栏：「已完成（附真实命令输出/文件路径）｜未完成或受阻（附原因）｜需要我拍板（附推荐）」。
```

### 第 1 轮验收卡点（30 秒核对）
- [ ] `watch_runtime_diff.py --self-test` 明确回报 **`[PASS]`**，且 `--init` 报告了真实扫描到的本地文件数。
- [ ] `guardrails.py` 准确报告了真实 L1 清单条目数与自定义技能实扫数。
- [ ] 盘点结果基于你当前的真实记忆和工具，没有编造不存在的技能，也没有重复提问已知事实。
- [ ] 提出的问题 ≤ 5 个且每题带推荐理由，此时未开启任何定时任务。

---

## 第 2 轮：定稿进化方针 + 搭建私有 Space + 创建暂停态自动化并 Dry-Run

> **操作**：简短回答 Muse 第 1 轮的问题（如果认可全部推荐，直接写“第 1 轮问题全部按你的推荐执行”），接上下方整段指令发送。

```text
第 1 轮确认意见：[全部按你的推荐执行 / 或在这里写你的补充与修改]。

现在继续推进自动化部署（Phase 1 · Step 2 至 Step 4），完成后停下给我验收：

1. 定稿并保存基线宪法：
   - 写入 ~/workspace/evolution-os/policy/EVOLUTION_POLICY.md（标明日期与 v1.0 版本号）；
   - 写入 ~/workspace/evolution-os/policy/BASELINE_INVENTORY.json 与 ~/workspace/evolution-os/sources/sources_config.json（首发启用 L1 运行时自省 + L2 公开社交/字幕 + L3 GitHub/跨Agent生态 + L4 垂类 + L5 随手投喂；L6 内生先建好配置位，Phase 2 按周复盘扩容）。

2. 搭建并交付私有 Space「Muse 进化中枢」：
   - 运行 `python3 ~/workspace/evolution-os/scripts/build_space_data.py --base-dir ~/workspace/evolution-os --skills-dir ~/workspace/custom-skills --template ~/workspace/evolution-os/space/index.html --out-html ~/workspace/evolution-os/space/dist/index.html` 聚合真实数据并同步注入神经指挥图页面（空态诚实显示 0 卡，不伪造假数据）；
   - 使用你的 Space/artifact 工具正式创建私有 Space「Muse 进化中枢」；
   - 铁律：Space 保持完全私有，严禁设为公开或生成对外公开链接。

3. 创建自动化任务（一律先保持暂停态 disabled，严禁提前开启）：
   - 创建 L1 运行时自省 Hook：调用 `python3 ~/workspace/evolution-os/scripts/watch_runtime_diff.py --run --quiet-noop --exit-code-on-change`，建完先执行一次 `hooks.dry_run` 并把真实预演输出贴给我看（此时保持未启用）；
   - 先用 `cron.list` 检查避免时间撞车，优先把元复盘与剪枝并入既有周检/月度例程（不双轨），再新建 L2–L4 全域深扫定时任务（默认周二/周五本地 09:00，暂停态 disabled，正文须含「刷新数据后调用 build_space_data.py 同步 Space 页面」、单源熔断、无新卡静默，路由目标锁定本旁聊「Muse 进化中枢」）；
   - 建完后用 `cron.view` 与 `hooks.list` 回读确认状态。

同样按三栏汇报，并直接附上「Muse 进化中枢」Space 的私有打开链接。
```

### 第 2 轮验收卡点（1 分钟核对）
- [ ] 点开 Space 链接：确认**私有未公开**、神经舞台与 6 个页签正常切换、顶部显示「实机快照」与诚实空态、控制台零 404 报错、底部指令坞工作正常。
- [ ] 看到真实的 `hooks.dry_run` 输出结果。
- [ ] 3 个 Cron 在 `cron.list` 中均处于**暂停态（disabled）**，送达旁聊为「Muse 进化中枢」。

---

## 第 3 轮：手动实跑首轮 24h 全域采集 + L5 随手投喂演练

> **操作**：先手动实跑一次真数据验收质量，确认无误再解锁自动化。复制发送下方指令：

```text
Space 和暂停态任务已收到。现在先不开定时，请手动执行一次完整试跑验收（Step 5 & Step 6）：

1. 执行首次 24 小时全域试扫：
   - 按 L1（本地运行时核查）+ L2（X.com / Reddit / Hacker News 等公开源）+ L3（GitHub Agent Skills / MCP / 跨平台 Playbook）做真实公开采集；
   - 严格执行：原文穿透核查（未读项写原因）、三层去重（命中我现有能力的直接拦截写进拦截日志）、净价值 100 分硬天花板评分、五层安全检查与四轨分流；
   - 如某单个平台遇限流或访问受阻，当场熔断该单源并如实记录，不要硬绕，继续完成其余信源。

2. 同步做 1 次 L5 随手投喂 + Track B 衍生吸收实测：
   - 从本次扫到的 1 条非 Muse 原生高价值开源项目或跨平台 Agent 工作流出发，实际生成至少 1 张 Track B 衍生吸收提案卡，验证去重、改前/改后对比与本土化改造方案字段完整度。

3. 刷新数据并交付：
   - 运行 build_space_data.py 更新「Muse 进化中枢」Space 的真实数据；
   - 在本旁聊按《通知纪律》发送首份 3–5 行极简摘要（实际查阅数、判重拦截数、新增卡数、告警数、Top1 推荐标题+分数+一句理由 + Space 链接），不要把长报告全文贴进聊天。
```

### 第 3 轮验收卡点（2 分钟核对）
1. **数据真实**：卡片原文链接真实可打开，查不到的点赞/收藏老实写 `UNKNOWN`。
2. **打分克制**：无具体步骤或未验证条目严格被压在 `≤55` / `≤68` 分，每张卡均有具体打分依据和推荐结论。
3. **跨平台生效**：包含非 X.com 公开来源（如 GitHub / HN / Reddit / 官方文档）与至少 1 条 Track B 衍生方案。
4. **防重可见**：在「3. 进化宪法与基线」页签能看到「自动判重拦截日志」。
5. **微交互达标**：在「待审阅」筛选状态下点一张卡的 `暂缓` 或 `深度商谈`，卡片**保留原位不瞬移**，底部弹出「待同步指令队列」。
6. **记忆干净**：确认 `~/MEMORY.md` 未被塞入候选列表或运行日志。

---

## 第 4 轮：实测一次批处理回写 + 正式解锁启用自动化

> **操作**：
> 1. 在 Space 中对首轮真实卡片点选你的第一批真实决策（如采纳/商谈/暂缓/婉拒）。
> 2. 点击页面底部 **`一键复制指令`**。
> 3. 粘贴进「Muse 进化中枢」旁聊，并在末尾附上以下正式放行口令发送：

```text
（此处粘贴你从 Space 底部复制出来的 [Muse 进化中枢 · 批处理同步指令]）

---
首轮试跑与 Space 验收通过。我现在正式批准以下动作：
1. 按上述批处理指令执行本批卡片的状态更新与对应流程（涉及 L2/L3 改动仍须先给我 4 行 Diff 预览并等我二次确认，动手前必留快照）；
2. 正式启用 L1 运行时自省 Hook；
3. 正式启用「每日全域巡检」「每周元进化复盘」「每月反熵增剪枝」三个定时任务；
4. 启用后请用 `hooks.list` 与 `cron.view` 回读核验并把最终生效清单（任务名｜周期｜状态｜送达旁聊）用表格回告我。
```

---

## 日常使用速查卡

| 场景 | 你的操作 | Muse 的闭环动作 |
| --- | --- | --- |
| **每日巡检后** | 无消息 = 今日无高价值新项（彻底静默）；收到 5 行摘要 → 进 Space 批量勾选决策 → 底部一键复制粘回旁聊 | 批量处理全部审批；采纳前给 4 行 Diff 预览、自动备份快照、沙盒验真后落盘更新 Space |
| **平时随手投喂（L5）** | 把任意 URL（X / GitHub / YouTube / B站 / Reddit / 文章）、截图组、PDF 或文字直接丢进旁聊，附一句 **`投喂吸收`** | 即刻执行去重 → 原文/字幕/图片穿透 → 安全检查 → 评分与衍生改造 → 建卡入库 |
| **每周日复盘** | 1 分钟审阅周度元复盘与信源 ROI，决定是否批准调整词表/权重/信源开关 | 统计采纳共性、婉拒原因、D+7/14 实效与 L6 内生错题；未经批准绝不自改标准 |
| **月末周日剪枝** | 审核月度反熵增清单，清理 30 天零用 Skill / 空转 Cron / 过期规则 | 先快照再瘦身，确保 Muse 越用越轻快 |
| **多 Muse 协同（可选）** | 如拥有多个协同 Muse，在页签 7 勾选已达 `Evergreen` 稳定态的能力包，复制指令粘回 | 自动剥离个人敏感信息、按最新源码重打包并待你最终确认后同步 |

---

## 常见卡点排查与应急指令

- **VM 升级重启后快速体检**：在旁聊发 `体检进化中枢：核查 ~/workspace/evolution-os/ 完整性、hooks.list、cron.list 与最近 3 条 run_logs.jsonl。`
- **单源限流/报错**：系统仅熔断该单一信源当日抓取，其他渠道照常运行；可在 Space 页签 2 随时停用或切换单源试扫。
- **改动不如预期一键回滚**：在 Space 页签 4「CR 变更与回滚库」点对应 `CR-XXXX` 的 **`生成回滚指令`**，粘回旁聊即可按 `ROLLBACK.md` 完整还原并回读校验。
- **一键全面暂停**：在旁聊发 `立即暂停 Muse 进化中枢名下所有 Cron 和 Hook，保留 ~/workspace/evolution-os/ 全部历史数据，并用 cron.list / hooks.list 回读确认已全部停用。`
