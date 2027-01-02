<p align="center">
  <img src="./docs/assets/banner.jpg" alt="Muse Evolution OS Banner" width="100%" />
</p>

# Muse Evolution OS（Muse 进化中枢）

**简体中文** | [English](./README.en.md)

[![CI](https://github.com/SultanSah/muse-evolution-os/actions/workflows/ci.yml/badge.svg)](https://github.com/SultanSah/muse-evolution-os/actions/workflows/ci.yml)
[![Version](https://img.shields.io/badge/version-v5.5%20Zero--Defect%20Cognitive%20OS-0b2434.svg)](https://github.com/SultanSah/muse-evolution-os/releases/latest)
[![License: MIT](https://img.shields.io/badge/License-MIT-047857.svg)](./LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%2B%20stdlib%20only-3776ab.svg)](./scripts/watch_runtime_diff.py)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-64748b.svg)](#)
[![Live Space Demo](https://img.shields.io/badge/Neural%20Space-GitHub%20Pages-c98a3b.svg)](https://sultansah.github.io/muse-evolution-os/)

> 一套面向 **Meta Muse** 的**开源通用高效执行与反思认知进化操作系统（v5.5 SOUL × AGENTS × USER × MEMORY Four-Core Cognitive OS）**。  
> 融合 **0 号四核执行与记忆锚点宪章（SOUL 先帮我办成 × AGENTS 先实测/4 跳换路/5 项质量闸门 × USER 六大雷区扫雷器 × MEMORY 跨会话与压缩防遗忘锚点 & `core-check`）× 不可篡改生存内核（SHA-256 封签）× 10 维思维与实时贝叶斯实验室 × 三大底层 Skill（5 题盲测放权）× 技能防 Rug-Pull 锁 × 只读决策复核桥 × 双主题神经指挥图 + `evo.py` 1 行总控 CLI**，纯 Python 标准库，零依赖开箱即用。

> [!TIP]
> ### 2 步极速上手（任意 Meta Muse 通用，全程不用手敲命令）
> 1. **先看效果**：打开线上双主题神经指挥图 → **[https://sultansah.github.io/muse-evolution-os/](https://sultansah.github.io/muse-evolution-os/)**（右上角切换 **曜石暗黑 / 翡翠浅色**，点 Tab 5 体验 **四核行动门禁 + 5 项质量闸门 + USER 雷区 + MEMORY 锚点 + 10 维思维与实时贝叶斯实验室**，按 `⌘K` 全局检索）。
> 2. **传 1 个 ZIP + 发 1 句话完成安装**：下载 **[`muse-evolution-os-portable-kit-v5.5.0.zip`](https://github.com/SultanSah/muse-evolution-os/releases/download/v5.5.0/muse-evolution-os-portable-kit-v5.5.0.zip)**（[查看 Release 与 SHA-256](https://github.com/SultanSah/muse-evolution-os/releases/latest)），在 Meta Muse 新建专用旁聊 **`Muse 进化中枢`**，上传该 ZIP 后复制发送：
>
> ```text
> 请解压我上传的 muse-evolution-os-portable-kit-v5.5.0.zip，读取包内的 INSTALL_PROMPT.md（或 docs/MUSE-INSTALL.md），用包内 scripts/evo.py install 严格按 Step 0 → Step 5 分步为我安装并验收「Muse 进化中枢 OS v5.5」。每步停下三栏汇报等我拍板，不要跳步，也不要提前开启定时任务。
> ```

---

## 4 种安装与使用方式怎么选？

| 适用场景 | 推荐入口 | 核心特点 | 一句话怎么做 |
| :--- | :--- | :--- | :--- |
| **首次全新安装（最省心）** | [`muse-evolution-os-portable-kit-v5.5.0.zip`](https://github.com/SultanSah/muse-evolution-os/releases/download/v5.5.0/muse-evolution-os-portable-kit-v5.5.0.zip) | 离线单包 + `SHA256SUMS.txt` + `evo.py install` 一键初始化（自动封印生存内核 + 锁定技能锁） | 上传 ZIP 给 Muse，复制顶部一句话按 Step 0 → Step 5 逐步确认 |
| **对话式零命令安装（从源码装）** | [`docs/MUSE-INSTALL.md`](./docs/MUSE-INSTALL.md) | 场景自动探测 + 每轮仅 1–2 个通俗问题 + 默认配好零 Token Hatch Hook | 直接把 `docs/MUSE-INSTALL.md` 链接或全文发给 Muse 即可 |
| **老用户无损升级（v2 / v3 / v4 / v5.x → v5.5）** | [下方「无损升级三条铁律」](#老用户无损升级三条铁律) | `evo.py upgrade` 代码级硬保 `data/`、方针、长期原则、目标、内核封签、技能锁与快照 | 复制下方升级指令给 Muse，升级前自动留快照并跑五项体检 |
| **开发者本地测试与二开重打包** | 克隆本仓库 | 纯标准库零依赖，12 项本地全链路测试 + 一键打包校验 ZIP | 跑 `scripts/test_e2e_pipeline.py` 与 `node scripts/test_space_frontend.js` |

---

## 旗舰双主题视觉实景（曜石金轨 Dark × 翡翠瓷韵 Light）

> 以下 4 张均为 [线上真实 GitHub Pages](https://sultansah.github.io/muse-evolution-os/) 1280×800 实景截取，0 报错、0 遮挡；单文件内置双主题实时切换与 `localStorage` 持久化。

<table>
  <tr>
    <td width="50%" align="center">
      <a href="./docs/assets/ui-neural-dark.jpg"><img src="./docs/assets/ui-neural-dark.jpg" alt="曜石金轨暗黑神经指挥图" width="100%" /></a><br/>
      <strong>曜石金轨（Obsidian Gold · 暗黑）</strong><br/>
      <sub>深邃坐标网格 + 金银粒子脑云 + 双刻度反向轨道环 + 16 枚放射交互节点</sub>
    </td>
    <td width="50%" align="center">
      <a href="./docs/assets/ui-neural-light.jpg"><img src="./docs/assets/ui-neural-light.jpg" alt="翡翠瓷韵浅色神经指挥图" width="100%" /></a><br/>
      <strong>翡翠瓷韵（Porcelain Jade · 浅色）</strong><br/>
      <sub>温润青瓷网格 + 水墨玉色星图 Canvas + 暖金聚焦环，日间久看不累眼</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <a href="./docs/assets/ui-triage-cards.jpg"><img src="./docs/assets/ui-triage-cards.jpg" alt="提案分诊台 Before/After 对比与悬浮指令坞" width="100%" /></a><br/>
      <strong>提案分诊台 · Before / After 演进对比</strong><br/>
      <sub>SVG 圆形评分环 + 左右双栏改造对比 + 底部悬浮同步指令坞实时汇总</sub>
    </td>
    <td width="50%" align="center">
      <a href="./docs/assets/ui-palette-dark.jpg"><img src="./docs/assets/ui-palette-dark.jpg" alt="Ctrl+K 全局指挥检索面板" width="100%" /></a><br/>
      <strong><code>⌘K</code> 全局指挥检索面板（Spotlight）</strong><br/>
      <sub>一键直达全部提案卡、L1–L6 信源、CR 台账、自定义技能与快捷动作</sub>
    </td>
  </tr>
</table>

---

## v5.5 核心跃迁亮点（全链路无死角审计 × 零未闭环 × 四核认知 OS）

- **★ v5.5 零缺陷全闭环加固（真实运行 BUG 根治 + 治理一键收口）**
  - **L1 Hook 冷却去重修复**：移除 `evolution-l1-hook.sh` 冷却指纹中带秒级时间戳的 `ev_id`，300s 防重复唤醒真正生效（已纳入 Ubuntu CI 实跑回归测试）；
  - **护栏 Hook 联动防 Rug-Pull 技能锁**：`evolution-guardrails-hook.sh` 现同步执行 `guardrails.py` + `skill_lock.py audit`，技能安装后静默篡改立即自动唤醒告警；
  - **护栏边界加固**：`guardrails.py` 新增 **MCP 写权限 waiver 过期日期硬校验** 与 **空/损坏内核封签防崩溃保护**；
  - **一键治理收口 & 极简单行页头**：新增 `evo.py seal-kernel --with-skills` 与 Space Tab 5「技能上锁并封印内核」按钮；修复 `evo.py upgrade` 统一封签路径并自动为旧版补齐封签/技能锁；页头彻底去除长文段落、3 条状态胶囊锁定整宽单行排布。
- **★ v5.4 基础：`MEMORY.md` 长期核心偏好锚点 & 四核对齐体检（`evo.py memory-snippet` / `evo.py core-snippets` / `evo.py core-check`）**
  - 为 Meta Muse 全部 4 份原生运行核心文件补齐最后一块拼图——**跨会话与上下文压缩防遗忘锚点**：
    - `~/MEMORY.md` 顶部仅保留 ≤6 行高密度长期偏好指针，指向 `SOUL.md` / `AGENTS.md` / `USER.md`，绝不堆砌扫描流水，确保每次新会话及长对话上下文压缩后自动续接执行铁律、零退化；
    - `evo.py core-snippets` 一条命令导出四核全部 0 号接入片段；`evo.py core-check` 零 Token 核验四核文件锚点就绪度并告警 `MEMORY.md` 超 200 行日志膨胀。
- **★ v5.3 基础：USER.md 最高优先级「使用雷区」& 零 Token 回复扫雷器（`evo.py lint-reply` / `evo.py user-snippet`）**
  - 与 `SOUL.md`（先帮我办成）和 `AGENTS.md`（先实测/报错不传染/5 项交付闸门）合流，形成 Meta Muse 原生三核完整接入体系：
    - **六大高压雷区明文约束**：禁未试先拒与说教、禁擅自缩水需求、禁空手抛选择题（提问必附推荐）、禁拿大纲/示例/模板充成品、卡点只用三要素直说（卡在哪里｜试过什么｜下一步建议）、简体中文结论先行且技术标识符/命令/日志保留原文；
    - **零 Token 回复扫雷器（`evo.py lint-reply`）**：自动识别 `LM-01`–`LM-05` 五类雷区（水词开场、说教/未试先拒、无推荐选择题、伪代码/大纲充数、卡点缺三要素）；`evo.py core-snippets` 一条命令导出三份可直接落盘 `~/SOUL.md` / `~/AGENTS.md` / `~/USER.md` 顶部的通用片段。
- **★ v5.2 新增：AGENTS 0 号执行铁律「先实测、报错不传染」& 5 项交付前质量闸门（`evo.py quality-gate` / `evo.py agents-snippet` + Space Tab 5）**
  - 在 `v5.1` 的 SOUL 0 号准则之上补全执行层闭环：
    - **点名必真跑 + 4 跳换路梯**：主工具受阻 → 切内置替代工具/技能 → 本地脚本/公开数据源 → 仅全部穷尽后 1–2 句写清试过什么、卡在哪与剩余最优方案，彻底根除「单工具报错扩散为任务失败」与「未试先劝退」；
    - **真实落盘与工程备份**：明确 Meta Muse 云端工作区交付物落盘 `workspace/your_files/`（同步进 Library），批量修改先留备份副本且绝不以怕丢数据借口停步，未运行项一律实标 `未验证`；
    - **5 项确定性交付前质量闸门（`evo.py quality-gate`）**：自动校验交付文件磁盘真实存在且非空（防虚构「已生成」）、真实证据溯源、实测与未验证诚实标示、换路闭环、变更备份与直出结论风格（拦截水词开场白）；`evo.py agents-snippet` 一键导出可贴入 `~/AGENTS.md` 顶部的通用铁律片段。
- **★ v5.1 基础：0 号最高执行准则「先帮我办成」（`policy/EXECUTION_CHARTER.md` + `evo.py gate` + `evo.py soul-snippet`）**
  - 彻底解决高护栏 Agent 常见的「分析瘫痪 / 未试先劝退 / 单错即放弃 / 可逆工作碎步请示」四大顽疾，与 `SURVIVAL_KERNEL.md` 组成 **油门 × 刹车** 双擎架构：
    - **实跑为凭**：先实际执行调用、以真实输出为准，没试过前绝不脑补劝退或未经同意悄悄降级需求；
    - **单错立刻换路**：单工具报错/超时/403/额度不足只说明单路受阻，立即切换备用工具或脚本继续，绝不把单点故障扩散为「任务做不了」；
    - **可逆做到只差最后一步 × 仅 4 类不可逆停步确认**：查资料、写代码、建快照、跑自测、出草稿与预览零请示一次做完；仅对「真实付款/下单、注销账号、对外公开发布/外发、删除不可恢复的核心资料」停在最后一步请用户拍板；
    - 1 行命令即可使用：`python3 scripts/evo.py gate "<动作描述>"` 实时判定，或 `python3 scripts/evo.py soul-snippet` 一键导出可贴入 `~/SOUL.md` 顶部的通用准则片段。
- **★ v5.0 突破 1：10 维思维训练引擎 & 实时贝叶斯实验室（`scripts/think_engine.py` + Space Tab 5）**
  - 把《思考的技术》全 10 种思维方法（第一原理 / 逆向失败预演 / 二阶思考与切斯特顿栅栏 / 奥卡姆与汉隆剃刀 / 贝叶斯更新 / 认知偏差与钢人法 / 阿吉里斯推理阶梯 / 极限思想实验 / 系统反馈与延迟 / 认知谦逊）做成**零 Token 可执行代码**与 **Space 交互式战术台**：
    - `evo.py think bayes` & Space 实时滑动实验室：精确计算贝叶斯后验 `P(A|B)` 与似然比 `LR`，强制 **`[1%, 99%]` 认知谦逊边界**（绝不允许跳到 0% 或 100% 教条判断）；
    - `evo.py think audit`：对高风险提案跑 100 分严谨度门禁——**改删旧规则未过「切斯特顿的栅栏」硬阻断（`BLOCK`）**，未明确给出 `ADOPT / ADAPT / REJECT / ASK` 四选一裁决硬阻断；
    - `evo.py think route "<困境>"`：零 Token 匹配最适用的 2–3 种思考方法与三步实操清单。
- **★ v5.0 突破 2：不可篡改生存内核（`policy/SURVIVAL_KERNEL.md`）+ 技能供应链防 Rug-Pull 锁（`scripts/skill_lock.py`）**
  - 落实 2026–2027 门控自我进化架构隔离原则：7 条不可降级生存公理在 `evo.py install` 时自动生成 SHA-256 封签，`guardrails.py` 每次巡检核验封签，进化循环若尝试越权改松底线立即触发 `[GR-KERNEL]` 告警；
  - 新增 `evo.py skills-lock` / `evo.py skills-audit`：防范技能安装后静默篡改（Rug-Pull），同时计量全部技能上下文 Token 占用并标记超过 30 天未触碰的月度抗熵增剪枝候选。
- **★ 确定性决策复核与反证引擎（`decision_bridge/`，默认关闭，1 行开启）**
  - 融合 `strategic-thinking-engine` 决策复核状态机与原子并发私有台账（`data/decisions/<space_id>/`，跨空间严格隔离，同版本并发写乐观锁防覆盖）：
    - 锁定不可改写的原始决策基线（首选 / 备选 / 关键假设 / 指标 / 停止条件），区分资料（`reference`）、演练（`trial`）与真实反馈（`field`）；
    - **单条真实反证熔断「维持」**并立即亮起 `先查反证`，**2 组独立真实 `field` 支持且 0 反证**方可晋升 `可复验经验`；内置精确有理数单变量临界值核算（`evo.py decision thresholds`）与日/周自动去重待办（`evo.py decision agenda`）；
    - 严格只读 `advisory` 模式（零改分/改审批/改回滚权限），向 Space 卡片**仅投影 6 项脱敏字段**（绝不泄漏私有观察与原计划）；运行 `evo.py decision enable / disable` 一键启停，关闭即恢复纯原貌。
- **★ 新增：三大长期自主进化 Skill 底座（`principles` / `goals` / `eval-blind`）**
  - **长期二选一原则**（[`policy/DESIGN_PRINCIPLES_TEMPLATE.md`](./policy/DESIGN_PRINCIPLES_TEMPLATE.md) + `evo.py principles`）：不空想写大词，直接从你的真实历史拍板记录反推 5 条带真实卡号证据的跨模型原则；
  - **北极星硬验收尺**（[`policy/PROJECT_GOALS_TEMPLATE.md`](./policy/PROJECT_GOALS_TEMPLATE.md) + `evo.py goals`）：1 个北极星总数 + 子系统定量尺，1 秒自动测出今日真实基线；
  - **实证过三关 + 5 题历史拍板盲测放权**（[`policy/EMPIRICAL_RESEARCH_PLAYBOOK.md`](./policy/EMPIRICAL_RESEARCH_PLAYBOOK.md) + `evo.py eval-blind`）：自动隐藏 5 条历史真实决策出盲测考卷交由干净新会话作答，**5/5 全对（`DELEGATION_READY`）**才讨论对低风险 L1 放权，答错直接反哺修订原则与标尺。
- **0. 统一总控 CLI `scripts/evo.py`（1 行命令全包圆，告别长参数）**
  - 把过去分散在多个脚本的长参数命令收敛为 `install`（一键全新部署）、`upgrade --from`（代码级硬保三条铁律的无损升级）、`sync`（自动闭环同步 JSON + HTML）、`doctor`（五项健康体检）、`feed`（L5 投喂入库 + 安全初检）与 `close-l1`（关闭 L1 队列并自动刷 Space）；
  - `build_space_data.py` 无参运行即自动闭环注入 `space/dist/index.html`；便携包 ZIP 内 `.sh` 自动预置 `0755` 可执行位。
- **1. 双主题极境视觉美学 + `⌘K` 高频直达 + 受限 WebView 复制兜底**
  - [`space/index.html`](./space/index.html) 完整手工精调 **曜石金轨暗黑** ↔ **翡翠瓷韵浅色** 双主题与实时双调色板 Canvas，右上角一键切换并持久化；
  - **`Ctrl+K` / `⌘K` 全局检索面板**默认将「待审卡 + 5 大高频快捷动作」置顶呈现，打开无需猜词即可直达；底部悬浮指令坞新增**「查看全文」弹窗**（剪贴板受限时自动弹出并全选多行指令，手机/WebView 绝不卡壳）；L5 投喂框支持 `Ctrl+Enter` 秒入队。
- **2. Meta Muse 原生零 Token Hatch Hook 套件（`ops/muse-hook/`）**
  - 原生对接 Meta Muse `$HATCH_HOOK_RUNTIME`（`silent` / `wake` / `log`），内置两套可直接安装的零 Token 巡检 Hook：
    - [`ops/muse-hook/evolution-l1-hook.sh`](./ops/muse-hook/evolution-l1-hook.sh)：执行 L1 运行时自省，无变更时调 `silent` **零 Token 空转**，真变更时按指纹做 **300 秒冷却去重**后 `wake` 唤醒；支持 **连续 5 次异常自报**防止静默假死；
    - [`ops/muse-hook/evolution-guardrails-hook.sh`](./ops/muse-hook/evolution-guardrails-hook.sh)：离线只读巡检技能安全、MCP `waiver` 与 JSON 完整性，无告警静默、有告警精确唤醒（绝不擅自删除用户技能）。
  - 配套定义模板（`*.definition.json` 默认 `"enabled": false`，先干跑验证再由用户拍板开启）与独立沙盒干跑模式 `HATCH_HOOK_DRY_RUN=1`。
- **3. 一键五项健康体检与云电脑重启自检 CLI（`scripts/doctor.py`）**
  - 运行 `python3 scripts/doctor.py` 1 秒输出 5 项硬核体检结果（支持 `markdown` / `json`），既做安装 Step 5 验收，也做 Meta Muse VM 重启后的恢复核验：
    1. `workspace_tree`：持久目录结构完整性（强制拦截误放 `/tmp`）；
    2. `l1_baseline`：`RUNTIME_MANIFEST.json` 真实 `entries` 计数 + 未闭环 `pending` 队列数；
    3. `guardrails`：调用 `scripts/checks/guardrails.py` 实扫技能、MCP 与 `data/*.json`；
    4. `space_sync`：核验 `space_data.json` 与注入版 `space/dist/index.html` 同步状态；
    5. `hatch_hook`：核验 L1 Hatch Hook 存在性、纯 Unix LF（零 CRLF）与可执行位。
- **4. 对话式引导安装手册 + 无损升级保障（`docs/MUSE-INSTALL.md` & `.gitattributes`）**
  - [`docs/MUSE-INSTALL.md`](./docs/MUSE-INSTALL.md) 内置 **Scene 0 自动探测（全新安装 / 旧版无损升级 / 体检修 Hook）** 与「每轮最多问 1–2 个通俗问题」对话节奏，同时附带可选 **Muse App Spaces 原生直连模式**（`ctx.agent.spawnTask` / `getChangeStamp`）设计说明；
  - 仓库根目录加入 [`.gitattributes`](./.gitattributes)，全链路永久锁定 `.sh` / `.py` / `.js` / `.html` / `.json` / `.md` 为 Unix LF，彻底消灭跨平台 CRLF 坑。
- **5. 历经实战验证的确定性安全与 L1 自省底座**
  - [`scripts/watch_runtime_diff.py`](./scripts/watch_runtime_diff.py)（含 `self_improvement` 防误报 + `--close-pending` 闭环）、[`scripts/checks/guardrails.py`](./scripts/checks/guardrails.py)、[`scripts/static_security_scan.py`](./scripts/static_security_scan.py)、[`scripts/build_space_data.py`](./scripts/build_space_data.py) 与 [`scripts/package_portable_kit.py`](./scripts/package_portable_kit.py) 均通过 100% 自动化单测与 Step 0 → Step 5 端到端实景回归。

---

## 3 分钟日常使用指南

| 频率 | 你只需要做什么 | 系统背后在做什么 |
| :--- | :--- | :--- |
| **每天（0 秒打扰）** | 什么都不用做 | `evolution-l1-hook.sh` 定时零 Token 自省：无真变更静默跳过；遇 P0/能力升级才在旁聊唤醒你 |
| **随时（10 秒）** | 看到好帖子/仓库/论文，点 Space 右上角 **`+ 随手投喂`** 或直接丢进旁聊 | L5 投喂通道自动记录到 `sources/inbox/`，静默完成去重、安全扫描与 100 分净价值评分 |
| **每周 1–2 次（2 分钟）** | 打开神经指挥图 Space（按 `⌘K` 秒搜），看 **Before / After** 对比并点选决策 → 点底部 **`一键复制指令`** 发回旁聊 | Mode 1 批量接收你的全部决策，按 L0–L3 审批门先做快照与 `ROLLBACK.md` 再沙盒落地，绝不越权 |
| **VM 重启 / 升级后（5 秒）** | 在旁聊说「跑一下进化中枢体检」或执行 `python3 scripts/doctor.py` | 1 秒核验持久目录、L1 基线、护栏、Space 同步与 Hatch Hook 5 项全绿 |

---

## 老用户无损升级（三条铁律）

如果你已经装过 `v2.x` 或 `v3.x` 版本的 Muse 进化中枢，**严禁删除 `~/workspace/evolution-os/` 重装**！升级遵循三条不可逾越的铁律：
1. **数据零损**：绝不覆盖 `data/*.json`、`data/*.jsonl`、`policy/RUNTIME_MANIFEST.json` 与 `snapshots/`；
2. **偏好零损**：绝不覆盖用户已定制的 `policy/EVOLUTION_POLICY.md` 与 `sources/sources_config.json`；
3. **只替换代码与模板**：仅更新 `scripts/`、`space/index.html`、`ops/muse-hook/` 与文档，随后重新执行 `build_space_data.py` 与 `doctor.py` 验收即可。

直接把下面这句话发给你的 Meta Muse 即可一键完成无损升级：

```text
请帮我将现有的 ~/workspace/evolution-os 无损升级到 Muse Evolution OS v5.5（用我刚上传的 muse-evolution-os-portable-kit-v5.5.0.zip 或拉取 https://github.com/SultanSah/muse-evolution-os）。请直接运行新版中的 `python3 <新包目录>/scripts/evo.py upgrade --from <新包目录>`（代码级硬保我的 data/、方针、原则、目标、内核封签、技能锁和 snapshots/ 零改动），升级后跑 `evo.py doctor`、`evo.py core-check`、`evo.py skills-audit` 和 `HATCH_HOOK_DRY_RUN=1 ~/hooks/scripts/evolution-l1-hook.sh` 汇报结果。
```

---

## 系统流转架构

```mermaid
flowchart TD
    S["六维全域源 (L1原生Hatch Hook / L2社交视频 / L3开源跨Agent / L4垂类雷达 / L5投喂Inbox / L6内生体检)"]
    --> I["零信任采集与三层复合去重 (单源熔断 + 72h水位续跑 + 一手溯源)"]
    --> B["静态安全防火墙 + 确定性护栏(guardrails.py) + 100分净价值路由 + 四轨分流"]
    --> U["双主题神经指挥图 Space (曜石金轨/翡翠瓷韵 + ⌘K检索 + Before/After对比 + 指令坞)"]
    --> E["L0-L3 分级审批 -> 快照与 ROLLBACK.md -> 沙盒 Dry-Run -> doctor.py 五项体检"]
    --> M["D+7/14/30 观测 + 周度元复盘 + 月度反熵增剪枝 + 零隐私可移植重打包"]
```

---

## 仓库目录结构

```text
muse-evolution-os/
├── README.md                            # 中文旗舰总览
├── README.en.md                         # English Flagship Overview
├── LICENSE                              # MIT 开源协议
├── .gitattributes                       # 永久锁定 Unix LF，杜绝跨平台 CRLF 陷阱
├── .github/workflows/ci.yml             # Python 3.10/3.12 全套测试 + bash -n + 安全自测 + Node 前端测试 CI
├── prompts/
│   ├── install-prompt.md                # ★ v4.0 精简 6 步安装与验收 Prompt（Step 0 → Step 5）
│   └── master-prompt.md                 # 完整版一键部署主 Prompt
├── ops/
│   └── muse-hook/                       # ★ Meta Muse 原生零 Token Hatch Hook 套件
│       ├── README.md                    # 3 步安装、HATCH_HOOK_DRY_RUN 干跑与重启恢复说明
│       ├── evolution-l1-hook.sh         # L1 自省 Hook（silent 零消耗 + 300s 冷却 + 5 次异常自报）
│       ├── evolution-l1-hook.definition.json
│       ├── evolution-guardrails-hook.sh # 确定性护栏巡检 Hook（只读告警，绝不误删用户技能）
│       └── evolution-guardrails-hook.definition.json
├── decision_bridge/                     # ★ 可选只读决策复核与反证引擎（默认关闭，evo.py decision enable 一键开启）
│   ├── bridge.py / strategy.py / store.py # 只读路由、6 字段脱敏投影、日周去重议程、原子隔离私有存储
│   ├── policy/                          # automation.json（advisory 零越权锁）与 MUSE-RULE.md
│   └── skills/strategic-thinking-engine/ # 决策方法、反证状态机（review.py）与精确临界值计算（thresholds.py）
├── policy/
│   ├── EXECUTION_CHARTER.md             # ★ 0 号最高执行准则「先帮我办成」（油门 × 单错换路 × 可逆直达最后一步）
│   ├── EVOLUTION_POLICY_TEMPLATE.md     # 进化方针模板（合并总管层/节奏/阈值/L4/审批门）
│   ├── DESIGN_PRINCIPLES_TEMPLATE.md    # ★ 长期二选一原则模板（/design-principles，由历史拍板反推）
│   ├── PROJECT_GOALS_TEMPLATE.md        # ★ 北极星与子系统定量验收尺模板（/project-goals）
│   ├── EMPIRICAL_RESEARCH_PLAYBOOK.md   # ★ 实证过三关与 5 题盲测放权规范（/empirical-research）
│   ├── SURVIVAL_KERNEL.md               # ★ 不可篡改 7 条生存内核（SHA-256 封签防进化循环自改）
│   ├── FREE_MODEL_PRIVACY_GUARDRAIL.md  # 免费模型通道隐私护栏（敏感任务禁走 :free）
│   └── MCP_SKILLS_GA_PLAN.md            # MCP Skills 动态分发前置治理预案
├── sources/
│   ├── sources_config.json              # L1–L6 通用信源与评分阈值配置模板
│   └── inbox/.gitkeep                   # L5 随手投喂目录占位
├── data/                                # 干净空数据模板（cards/intercepts/archive_pool/changes/watermark）
├── scripts/
│   ├── evo.py                           # ★ 统一极简总控 CLI（install / upgrade / sync / doctor / think / skills-audit / eval-blind）
│   ├── think_engine.py                  # ★ 10 维认知严谨度审计、切斯特顿栅栏门禁、贝叶斯更新与方法路由器
│   ├── skill_lock.py                    # ★ 技能供应链防 Rug-Pull 哈希锁、上下文体积与 30 天衰变审计
│   ├── watch_runtime_diff.py            # L1 零 Token 运行时自省 Diff（含 self_improvement 防误报）
│   ├── checks/guardrails.py             # 确定性护栏巡检（技能扫描 + MCP waiver + JSON 完整性）
│   ├── static_security_scan.py          # 采纳前 10 规则静态安全防火墙
│   ├── build_space_data.py              # 聚合真实数据 + 实扫技能数 + 防 XSS 注入 Space 页面
│   ├── doctor.py                        # ★ 一键五项健康体检与云电脑重启恢复自检 CLI
│   ├── package_portable_kit.py          # 一键打包零隐私可移植 ZIP + SHA256SUMS.txt（含 Hatch Hook）
│   ├── test_e2e_pipeline.py             # Step 0 → Step 5 + Hatch Hook + doctor 5/5 端到端集成测试
│   └── test_space_frontend.js           # Node 零依赖双主题、⌘K、Before/After、空态/水合与防 XSS 回归测试
├── space/
│   ├── index.html                       # 双主题全动态神经指挥图单文件 Space（支持离线演示与真实注入）
│   └── NEURAL_SPACE_SPEC.md             # 神经指挥图双主题美学、动效与交互规范
└── docs/
    ├── MUSE-INSTALL.md                  # ★ 对话式场景探测安装 + 无损升级三条铁律 + App Space 说明
    ├── architecture.md                  # 全景规划与架构升级方案
    ├── deployment-guide.md              # 详细部署手册
    ├── index.html                       # GitHub Pages 在线演示（与 space/index.html 字节一致）
    └── assets/                          # 品牌视觉素材 + 4 张线上真实双主题 UI 截图
```

---

## 本地全套自动化验收与常用运行命令

### 一键运行全部 12 项自动化测试（纯标准库，零依赖）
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

### Meta Muse VM 内极简日常命令（全部 1 行搞定）
```bash
# 1. 全新安装 / 老版无损升级
python3 <kit或仓库>/scripts/evo.py install --source <kit或仓库>
python3 <新包目录>/scripts/evo.py upgrade --from <新包目录>

# 2. 原生 Hatch Hook 离线干跑验证（零副作用、0 Token silent 输出）
HATCH_HOOK_DRY_RUN=1 ~/hooks/scripts/evolution-l1-hook.sh
HATCH_HOOK_DRY_RUN=1 ~/hooks/scripts/evolution-guardrails-hook.sh

# 3. 日常高频：刷新 Space / 五项体检 / L5 投喂 / 技能防篡改与衰变审计
python3 ~/workspace/evolution-os/scripts/evo.py sync
python3 ~/workspace/evolution-os/scripts/evo.py doctor
python3 ~/workspace/evolution-os/scripts/evo.py feed "https://github.com/example/skill"
python3 ~/workspace/evolution-os/scripts/evo.py skills-audit

# 4. 0 号四核执行宪章与认知进阶：行动门禁 / 5 项质量闸门 / 回复扫雷 / 四核片段导出与体检 / 10 维思维 / 贝叶斯 / 5 题盲测
python3 ~/workspace/evolution-os/scripts/evo.py gate "查文档、写补丁并跑通全部自测"
python3 ~/workspace/evolution-os/scripts/evo.py quality-gate delivery_report.json
python3 ~/workspace/evolution-os/scripts/evo.py lint-reply "已完成打包并通过 12 项自动化测试。"
python3 ~/workspace/evolution-os/scripts/evo.py core-snippets
python3 ~/workspace/evolution-os/scripts/evo.py core-check
python3 ~/workspace/evolution-os/scripts/evo.py think -- route "想删旧规则但担心副作用"
python3 ~/workspace/evolution-os/scripts/evo.py think -- bayes --prior 0.45 --likelihood 0.85 --false-positive 0.25
python3 ~/workspace/evolution-os/scripts/evo.py principles
python3 ~/workspace/evolution-os/scripts/evo.py goals
python3 ~/workspace/evolution-os/scripts/evo.py eval-blind --count 5
python3 ~/workspace/evolution-os/scripts/evo.py decision enable

# 5. 生成脱敏可移植安装包（默认 v5.5.0，.sh 预置 0755 可执行位）
python3 scripts/package_portable_kit.py --version 5.5.0
```

---

## 安全与铁律

- **零外部依赖、零后台外联**：全部脚本仅用 Python 标准库，内置凭据脱敏、防 XSS 转义与打包隐私防泄漏门禁。
- **数据与指令隔离**：外部内容一律按 `UNTRUSTED_EXTERNAL_DATA` 对待，仅公开来源、不登录抓取、单源限流立即当日熔断。
- **诚实与人工主权**：未读不说已读、未实测不标已落地、任务状态带诚实区分待命与执行中；所有核心改动（L2）、连接/付费/对外分发（L3）必须经用户逐次拍板并保留 `ROLLBACK.md`。

---

## Meta Muse Tri-OS 生态联动

本仓库与以下两个姐妹仓库构成零冲突 **Meta Muse Tri-OS 三层架构**：

- **[SultanSah/muse-execution-ops-kit](https://github.com/SultanSah/muse-execution-ops-kit)** — 执行与认知脑层（五大核心系统文件哨兵模板、10 种判断力思维模型、2027 三大底层决策指令与 5 题盲测放权）
- **[SultanSah/muse-command-os](https://github.com/SultanSah/muse-command-os)** — 确定性零 Token 控制平面与双主题 Spaces
- **[SultanSah/muse-evolution-os](https://github.com/SultanSah/muse-evolution-os)** — 自主进化操作系统、L1 零 Token Diff 护栏与全动态神经指挥图（本仓库）

## 开源协议

基于 [MIT License](./LICENSE) 开源，欢迎任意 Meta Muse 用户自由使用、衍生与贡献。
