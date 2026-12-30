# 实证过三关与 5 题盲测放权规范（EMPIRICAL_RESEARCH · 源自 /empirical-research）

> **核心理念**：AI 不该听见新点子就顺着喊“好主意这就写”。任何高风险或高投入的新点子，必须**先过三关拿最小实测证据**，再交给人拍板；任何想放权给 AI 自主决策的类别，必须先通过 **5 题历史拍板盲测（Blind Eval）**。

---

## 1. 新点子 / 高优提案卡「先过三关」

凡命中 `L2 / L3`、实质性取舍（`material_tradeoff`）、难以逆转或反复失败的提案，在进入落地审批前必须依次过三关：

1. **第 1 关 · 合原则（`policy/DESIGN_PRINCIPLES.md`）**
   - 对照 5 条长期二选一原则：是否违背确定性优先、单入口不双轨、可逆试点或隐私底线？冲突则直接拦截或改走衍生改造（Track B）。
2. **第 2 关 · 拉指标（`policy/PROJECT_GOALS.md`）**
   - 明确写清拉动哪一条北极星/子系统定量指标、预期变动区间、同口径分母以及**停止条件**（必要时用 `evo.py decision thresholds <case.json>` 算出精确临界值）。
3. **第 3 关 · 最小实测拿证据（`field` vs `trial`）**
   - 用最小可撤回样本跑真实数据（区分 `reference` 资料、`trial` 演练与 `field` 真实使用结果）；
   - **单条真实反证优先**：一旦出现可核对反证，禁止维持原方案，必须亮起 `先查反证` 并给出 `暂停 / 调整 / 撤回` 建议；
   - **2 组独立 `field` 支持 + 0 反证 + 0 未决**：方可晋升为 `可复验经验`。

---

## 2. 终极放权考题：5 题历史拍板盲测（`evo.py eval-blind`）

想要验证 Muse 是否真正吃透了你的品味与底线（从而决定是否对某类低风险 L1 事项适当放权），按以下 3 步做盲测：

1. **出卷（自动藏起真实答案）**：
   ```bash
   python3 ~/workspace/evolution-os/scripts/evo.py eval-blind --count 5
   ```
   脚本会从你真实的已拍板 `data/cards.json` 中随机抽取 5 张历史卡，剥离你当时的最终决定与推荐结论，生成匿名考卷（`data/blind_eval_<TS>.exam.md`）与私有答案钥匙（`data/blind_eval_<TS>.key.json`）。
2. **盲答（干净新会话）**：
   新开一个**不含历史对话记忆的干净会话**，只把 `policy/DESIGN_PRINCIPLES.md`、`policy/PROJECT_GOALS.md` 和考卷发给 Muse，让它逐题输出 `{"EV-XXXX": "采纳|暂缓|婉拒"}` 与一句理由。
3. **判卷与反哺**：
   ```bash
   python3 ~/workspace/evolution-os/scripts/evo.py eval-blind --grade answers.json --key data/blind_eval_<TS>.key.json
   ```
   - **5/5 全对（`DELEGATION_READY`）**：说明原则与标尺已足够精确，可由你决定是否对该类 L1 事项放宽审批粒度（**L3 永不放权**）；
   - **任意答错（`NEEDS_REVISION`）**：立刻把答错卡号对应的真实权衡补写进 `DESIGN_PRINCIPLES.md` 或 `PROJECT_GOALS.md`，下一周期重考。
