#!/usr/bin/env python3
"""
think_engine.py — Muse 进化中枢 OS · 10 维认知思考与贝叶斯实证引擎（纯标准库、零 Token）
====================================================================================

将《思考的技术 · 10 种思考方法》与 `@poteto` 三大底层指令（/design-principles、
/project-goals、/empirical-research）工程化为确定性、零 Token 的本地命令行工具：
  1) bayes : 精确贝叶斯信念更新器 P(A|B) = P(B|A)*P(A) / P(B)，强制 [0.01, 0.99] 认知谦逊边界，
             绝不允许教条式跳变到 0% 或 100%，支持多步序列更新并输出似然比 LR。
  2) audit : 对高风险提案卡 / L2-L3 改动 JSON 执行 10 维认知严谨度 + 三大底层指令门禁审计：
             - /design-principles 原则引用校验
             - /project-goals 基线与指标拉动校验
             - /empirical-research 最小实证与严格 4 选 1 裁决（ADOPT/ADAPT/REJECT/ASK）
             - 切斯特顿的栅栏（改删旧机制前必证原由，缺失直接 BLOCK！）
             - 逆向思考 Premortem、推理阶梯事实/假设分离、钢人法反偏见、极限思想实验、系统延迟与认知谦逊
  3) route : 根据遇到的困境描述，零 Token 匹配最适用的 2–3 种思考方法与三步实践清单。
  4) gate         : 0 号最高执行准则「先帮我办成」行动门禁与韧性路由器（EXECUTE_TO_LAST_MILE / FALLBACK_ROUTE / CONFIRM_IRREVERSIBLE）。
  5) quality-gate : AGENTS 0.5 交付前 5 项确定性质量闸门（真实交付存在性校验 + 证据溯源 + 实测/未验证诚实标示 + 换路闭环 + 备份与输出风格检查）。
  6) lint-reply   : USER.md 最高优先级「使用雷区」零 Token 扫雷器（检出水词开场、说教/未试先拒、空手抛选择题、模板充数、卡点缺三要素）。

典型用法：
  python3 scripts/think_engine.py bayes --prior 0.45 --likelihood 0.85 --false-positive 0.25
  python3 scripts/think_engine.py audit proposal_case.json --format markdown
  python3 scripts/think_engine.py route "局部提速但整体返工变多，怀疑要删掉旧规则"
  python3 scripts/think_engine.py gate "拉取文档、写好补丁并跑完全部单测和快照"
  python3 scripts/think_engine.py quality-gate delivery_report.json --format markdown
  python3 scripts/think_engine.py lint-reply "已生成可运行脚本并完成自测。" --format markdown
  python3 scripts/think_engine.py --self-test
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Tuple


HUMILITY_MIN = 0.01
HUMILITY_MAX = 0.99
VALID_VERDICTS = {"ADOPT", "ADAPT", "REJECT", "ASK"}

TEN_METHODS: List[Dict[str, Any]] = [
    {
        "id": 1,
        "slug": "first-principles",
        "name": "第一原理思考",
        "tagline": "将问题拆解到不可再分的基本物理与逻辑事实，摆脱表面类推",
        "keywords": ["惯例", "类推", "模仿", "重构", "本质", "成本", "架构", "重做", "axiom", "first"],
        "steps": [
            "明确现状前提：用白话写出大家习以为常的默认假设。",
            "拆到最小公理：追问「物理上和逻辑上必须成立的基本事实是什么？」",
            "从零重新组合：不受旧方案束缚，基于基本事实拼出新解法。",
        ],
    },
    {
        "id": 2,
        "slug": "inversion",
        "name": "逆向思考（失败预演）",
        "tagline": "雅科比格言「时常逆向思考」——先设想灾难性失败，倒推原因并前置防御屏障",
        "keywords": ["上线", "失败", "风险", "崩溃", "安全", "发布", "回滚", "灾备", "premortem", "invert"],
        "steps": [
            "定义逆向目标：具体写清 3 个月后若彻底失败会是什么惨状。",
            "梳理致败链路：列出最可能触发失败的疏忽、假设崩塌或误操作。",
            "前置防御屏障：把每个失败原因转化为确定性检查、护栏或止损线。",
        ],
    },
    {
        "id": 3,
        "slug": "second-order",
        "name": "二阶思考与切斯特顿的栅栏",
        "tagline": "追问「接下来还会发生什么」；未弄清旧规则为何存在前，绝不轻易拆除",
        "keywords": ["删除", "替换", "旧规则", "连锁", "副作用", "重构", "精简", "剪枝", "激励", "fence", "second"],
        "steps": [
            "推演一/二/三阶效应：评估 1 周、1 月、6 月后的延迟反馈与反作用。",
            "设想系统反应：参与者或下游脚本会如何适应并改变行为？",
            "过切斯特顿栅栏：动手改删旧机制前，先证明它当年被设立的真实原因。",
        ],
    },
    {
        "id": 4,
        "slug": "razors",
        "name": "奥卡姆剃刀与汉隆剃刀",
        "tagline": "同等解释力选假设最少的方案；归因于恶意前先排查失误、遗漏或沟通摩擦",
        "keywords": ["复杂", "过度设计", "假设太多", "故障", "误报", "简化", "怀疑", "occam", "hanlon"],
        "steps": [
            "盘点隐藏前提：列出方案依赖的全部前提并砍掉未经证实的冗余环节。",
            "简洁性优先：在解释力相同的选项里优先选维护面最小的那个。",
            "先假定摩擦非恶意：异常优先按配置遗漏、边界缺陷或文档歧义排查。",
        ],
    },
    {
        "id": 5,
        "slug": "bayesian-updating",
        "name": "贝叶斯更新",
        "tagline": "把观点视为概率而非死教条；用新证据似然比持续校准，永不跳到 0% 或 100%",
        "keywords": ["证据", "反证", "概率", "置信", "复核", "试点", "观察", "更新", "bayes", "prior"],
        "steps": [
            "锚定先验 P(A)：看新数据前先写下当前对假设成立的合理概率。",
            "评估似然比 P(B|A)/P(B|~A)：追问「如果假设是错的，见到这证据有多大可能？」",
            "克制更新后验：按证据强度平滑修正置信度，始终保留 [1%, 99%] 谦逊余地。",
        ],
    },
    {
        "id": 6,
        "slug": "bias-audit",
        "name": "审视认知偏差（钢人法）",
        "tagline": "唤醒系统 2 识破确认偏差、沉没成本、可得性启发、达克效应与框架效应",
        "keywords": ["沉没成本", "直觉", "执念", "坚持", "偏差", "放弃", "止损", "框架", "bias", "steelman"],
        "steps": [
            "主动找反例：先问「若这想法错了，会出现什么可观察证据？」并实际去查。",
            "钢人法反证：站在相反立场，用同样严谨的论据替最强备选辩护。",
            "剥离沉没成本：只看未来净收益与退出代价，已花掉的时间精力不计票。",
        ],
    },
    {
        "id": 7,
        "slug": "ladder-of-inference",
        "name": "阿吉里斯推理阶梯",
        "tagline": "行动前沿 6 层阶梯倒查：从结论/信念退回原始可观察事实，揪出贸然跳跃",
        "keywords": ["跳步", "证据不足", "传闻", "推论", "前提", "事实", "假设", "ladder", "inference"],
        "steps": [
            "停止选择性过滤：问「我的解释里，有哪些真实发生的数据被漏掉了？」",
            "显性化隐含假设：把脑中理所当然的背景前提逐条写出来。",
            "逆向回溯验证：从最底层可核查事实重新往上推，检查哪一级断档。",
        ],
    },
    {
        "id": 8,
        "slug": "thought-experiment",
        "name": "思想实验（极限压力测试）",
        "tagline": "反事实推演 + 将关键变量推向 0 或 ∞ 极限，提前暴露隐藏矛盾与边界",
        "keywords": ["反事实", "极限", "边界", "压测", "规模", "并发", "离线", "万倍", "thought", "limit"],
        "steps": [
            "固定边界条件：明确不可违背的约束与初始状态。",
            "推向极限值：设想输入为 0、100 倍暴涨、断网或全量并发时会发生什么。",
            "定位逻辑矛盾：若极限推演导出荒谬或崩坏结果，立刻修补前提或加熔断。",
        ],
    },
    {
        "id": 9,
        "slug": "systems-thinking",
        "name": "系统思考（反馈循环与延迟）",
        "tagline": "绘制强化循环 (+)、平衡循环 (-) 与时间延迟 Δt，识破局部优化致整体恶化",
        "keywords": ["局部", "整体", "返工", "瓶颈", "循环", "延迟", "熵增", "失控", "system", "loop"],
        "steps": [
            "画出要素联结：不只看线性因果，标出强化回路 (+) 与平衡回路 (-)。",
            "标出时间延迟 Δt：识别策略生效与副作用浮现之间的观测滞后（如 D+7/14/30）。",
            "盯着全局瓶颈：确保局部提速不会把成本转嫁给下游返工或上下文膨胀。",
        ],
    },
    {
        "id": 10,
        "slug": "epistemic-humility",
        "name": "认知谦逊（地图不等于现实）",
        "tagline": "任何模型、规则与指标都只是现实的简化地图——永不宣称「已完成」，靠反馈持续校准",
        "keywords": ["过拟合", "未知", "模型", "盲区", "地图", "谦逊", "校准", "演进", "humility", "map"],
        "steps": [
            "承认地图边界：显式列出当前方案未覆盖的未知项（UNKNOWN）与适用范围。",
            "设定校准触点：用真实 `field` 反馈与 5 题盲测持续对照地图与现实的偏差。",
            "保持开放修订：把每次猜错或反证直接转化为原则与标尺的下一版补丁。",
        ],
    },
]


def clamp_prob(p: float) -> float:
    return max(HUMILITY_MIN, min(HUMILITY_MAX, float(p)))


def bayesian_update(
    prior: float,
    likelihood_if_true: float,
    likelihood_if_false: float,
) -> Dict[str, Any]:
    """Exact Bayesian update with epistemic humility clamp [0.01, 0.99]."""
    if not (0.0 < prior < 1.0):
        raise ValueError("prior 必须在 (0, 1) 开区间内（遵循认知谦逊，禁止 0 或 1 教条先验）")
    if not (0.0 < likelihood_if_true <= 1.0):
        raise ValueError("likelihood P(B|A) 必须在 (0, 1] 区间内")
    if not (0.0 < likelihood_if_false <= 1.0):
        raise ValueError("false_positive P(B|~A) 必须在 (0, 1] 区间内")

    p_a = clamp_prob(prior)
    p_b_given_a = float(likelihood_if_true)
    p_b_given_not_a = float(likelihood_if_false)

    p_b = p_b_given_a * p_a + p_b_given_not_a * (1.0 - p_a)
    raw_posterior = (p_b_given_a * p_a) / p_b
    posterior = clamp_prob(raw_posterior)
    lr = p_b_given_a / p_b_given_not_a
    delta = posterior - p_a

    direction = "强化支持" if delta > 0.01 else ("反证削弱" if delta < -0.01 else "基本持平")
    clamped = abs(posterior - raw_posterior) > 1e-12
    return {
        "prior": round(p_a, 4),
        "likelihood_if_true": round(p_b_given_a, 4),
        "likelihood_if_false": round(p_b_given_not_a, 4),
        "evidence_prob": round(p_b, 4),
        "likelihood_ratio": round(lr, 4),
        "raw_posterior": round(raw_posterior, 4),
        "posterior": round(posterior, 4),
        "delta": round(delta, 4),
        "direction": direction,
        "humility_clamped": clamped,
        "humility_bounds": [HUMILITY_MIN, HUMILITY_MAX],
    }


def bayesian_chain(prior: float, steps: List[Tuple[float, float, str]]) -> Dict[str, Any]:
    cur = clamp_prob(prior)
    trajectory = [{"step": 0, "label": "初始先验", "posterior": round(cur, 4)}]
    for idx, (lh, fp, label) in enumerate(steps, 1):
        res = bayesian_update(cur, lh, fp)
        cur = res["posterior"]
        trajectory.append({"step": idx, "label": label, **res})
    return {
        "initial_prior": round(clamp_prob(prior), 4),
        "final_posterior": round(cur, 4),
        "net_delta": round(cur - clamp_prob(prior), 4),
        "steps": trajectory,
    }


def _nonempty_str(val: Any, min_len: int = 2) -> bool:
    return isinstance(val, str) and len(val.strip()) >= min_len


def _nonempty_list(val: Any) -> bool:
    return isinstance(val, list) and any(_nonempty_str(x) for x in val)


def audit_proposal(doc: Dict[str, Any]) -> Dict[str, Any]:
    """Audit a proposal/change draft against Poteto's 3-Skill Triad + 10 Thinking Disciplines."""
    if not isinstance(doc, dict):
        raise ValueError("待审计对象必须是 JSON 对象")

    action_type = str(doc.get("change_type", "add")).strip().lower()
    needs_fence = action_type in {"modify", "delete", "replace", "remove", "prune"}

    checks: List[Dict[str, Any]] = []
    blockers: List[str] = []

    def add_check(cid: str, title: str, ok: bool, weight: int, detail: str, blocking: bool = False) -> None:
        status = "PASS" if ok else ("BLOCK" if blocking else "WARN")
        checks.append({"id": cid, "title": title, "status": status, "weight": weight, "earned": weight if ok else 0, "detail": detail})
        if not ok and blocking:
            blockers.append(f"[{cid}] {title}: {detail}")

    # --- Poteto Skill 1: /design-principles ---
    p_cited = _nonempty_list(doc.get("principles_cited")) or _nonempty_str(doc.get("principles_cited"))
    add_check(
        "POTETO-1", "原则引用 (/design-principles)", p_cited, 12,
        "已显式引用长期决策原则" if p_cited else "缺少 principles_cited：须指明本次取舍依据哪条长期原则",
        blocking=True,
    )

    # --- Poteto Skill 2: /project-goals ---
    goal = doc.get("goal_metric")
    goal_ok = (
        isinstance(goal, dict)
        and _nonempty_str(goal.get("name"))
        and _nonempty_str(str(goal.get("baseline", "")), 1)
        and _nonempty_str(str(goal.get("target", "")), 1)
    )
    add_check(
        "POTETO-2", "硬验收尺 (/project-goals)", goal_ok, 12,
        f"指标「{goal.get('name')}」基线 {goal.get('baseline')} -> 目标 {goal.get('target')}" if goal_ok
        else "缺少 goal_metric (name / baseline / target)：没有基线不谈优化",
        blocking=True,
    )

    # --- Poteto Skill 3: /empirical-research ---
    verdict_raw = str(doc.get("verdict", "")).strip().upper()
    verdict_ok = verdict_raw in VALID_VERDICTS
    emp_ok = _nonempty_str(doc.get("cheapest_test")) and verdict_ok
    add_check(
        "POTETO-3", "最小实证与明确裁决 (/empirical-research)", emp_ok, 14,
        f"裁决 {verdict_raw} · 最小证伪测试已定义" if emp_ok
        else "必须写清 cheapest_test 且 verdict 须严格为 ADOPT / ADAPT / REJECT / ASK（无裁决即不通过）",
        blocking=True,
    )

    # --- Method 1: First Principles ---
    fp_ok = _nonempty_list(doc.get("axioms")) or _nonempty_str(doc.get("axioms"))
    add_check("M01", "第一原理公理拆解", fp_ok, 8, "已列出底层物理/逻辑公理" if fp_ok else "建议补充 axioms 避免盲目类推")

    # --- Method 2: Inversion / Premortem ---
    pm_ok = _nonempty_list(doc.get("premortem_failures")) and _nonempty_str(doc.get("stop_condition"))
    add_check(
        "M02", "逆向思考（失败预演与止损线）", pm_ok, 10,
        "已预演失败模式并明确止损条件" if pm_ok else "缺少 premortem_failures 或 stop_condition",
        blocking=str(doc.get("risk", "L1")).upper() in {"L2", "L3"},
    )

    # --- Method 3: Second-Order + Chesterton's Fence ---
    fence_ok = (not needs_fence) or _nonempty_str(doc.get("chestertons_fence"), 4)
    sec_ok = _nonempty_str(doc.get("second_order_effects"))
    add_check(
        "M03-FENCE", "切斯特顿的栅栏（改删旧机制硬门禁）", fence_ok, 10,
        "新增场景免检" if not needs_fence else ("已证明旧机制设立原由" if fence_ok else "改删/替换既有机制但未提供 chestertons_fence 原由说明，硬阻断！"),
        blocking=needs_fence,
    )
    add_check("M03-2ND", "二阶连锁影响推演", sec_ok, 6, "已推演延迟与间接副作用" if sec_ok else "建议补充 second_order_effects")

    # --- Method 4 & 6: Occam / Bias Steelman ---
    steel_ok = _nonempty_str(doc.get("steelman_alternative"))
    add_check("M06", "反认知偏差与钢人法（最强备选）", steel_ok, 8, "已公平陈述最强备选方案" if steel_ok else "缺少 steelman_alternative，易陷入确认偏差")

    # --- Method 7: Ladder of Inference ---
    ladder_ok = _nonempty_list(doc.get("observable_facts")) and _nonempty_list(doc.get("assumptions"))
    add_check("M07", "阿吉里斯推理阶梯（事实与假设分离）", ladder_ok, 8, "已将可观察事实与隐含假设显性分层" if ladder_ok else "缺少 observable_facts 或 assumptions 分层")

    # --- Method 8: Extreme-Limit Thought Experiment ---
    lim_ok = _nonempty_str(doc.get("extreme_limit_test"))
    add_check("M08", "思想实验（0 / ∞ 极限边界）", lim_ok, 6, "已检验极限边界" if lim_ok else "建议补充 extreme_limit_test（如 0 输入/百倍量/离线）")

    # --- Method 9 & 10: Systems Delay & Epistemic Humility ---
    hum_ok = _nonempty_str(doc.get("unknowns"))
    add_check("M10", "认知谦逊（地图边界与 UNKNOWN）", hum_ok, 6, "已明示未知项与适用边界" if hum_ok else "建议填写 unknowns 标出未核边界，绝不假装全知")

    score = sum(c["earned"] for c in checks)
    max_score = sum(c["weight"] for c in checks)
    overall = "BLOCK" if blockers else ("PASS" if score >= 80 else "WARN")

    return {
        "title": doc.get("title", "未命名提案"),
        "change_type": action_type,
        "verdict_declared": verdict_raw or "MISSING",
        "overall": overall,
        "rigor_score": score,
        "max_score": max_score,
        "blocker_count": len(blockers),
        "blockers": blockers,
        "checks": checks,
    }


def route_methods(problem: str, top_k: int = 3) -> Dict[str, Any]:
    text = str(problem or "").strip().lower()
    scored: List[Tuple[int, Dict[str, Any]]] = []
    for m in TEN_METHODS:
        hits = sum(1 for kw in m["keywords"] if kw.lower() in text)
        scored.append((hits, m))
    scored.sort(key=lambda pair: (-pair[0], pair[1]["id"]))
    matched = [m for h, m in scored if h > 0][:top_k]
    if not matched:
        # 通用默认三板斧：第一原理 + 逆向思考 + 推理阶梯
        matched = [TEN_METHODS[0], TEN_METHODS[1], TEN_METHODS[6]][:top_k]
    return {
        "problem": problem,
        "recommended_methods": matched,
    }


IRREVERSIBLE_REDLINES: List[Tuple[str, str, str]] = [
    (
        "PAYMENT",
        "真实付款 / 下单 / 产生费用",
        r"(?i)(付款|下单|支付|充值|扣费|购买|订阅付费|切付费模型|billing|payment|checkout|purchase|charge\s+card)",
    ),
    (
        "ACCOUNT_DELETE",
        "注销账号 / 吊销核心凭据",
        r"(?i)(注销账号|销户|删除账号|吊销.{0,6}(凭据|密钥|token)|delete\s+account|close\s+account|revoke\s+all)",
    ),
    (
        "PUBLIC_PUBLISH",
        "对外公开发布 / 外发分发",
        r"(?i)(公开发布|对外发布|发推|群发|跨\s*muse\s*外发|公开仓库|publish\s+public|release\s+public|post\s+publicly|send\s+external)",
    ),
    (
        "IRREVERSIBLE_DELETE",
        "删除不可恢复的核心资料 / 不可逆外写",
        r"(?i)(不可恢复|永久删除|清空数据库|删库|rm\s+-rf|drop\s+table|destroy\s+prod|覆盖\s*5\s*核心|改写\s*soul\.md)",
    ),
]

GATE_NEGATION_RE = re.compile(
    r"(不|绝不|非|免|无|无需|禁止|未)(付款|下单|支付|扣费|公开发布|对外发布|外发|删除|注销|覆盖|产生费用)"
    r"|(dry[\s-]?run|read[\s-]?only|without\s+(paying|publishing|deleting))",
    re.IGNORECASE,
)

FALLBACK_TRIGGER_RE = re.compile(
    r"(?i)(报错|超时|被拦截|被拒绝|限流|403|429|timeout|blocked|rate[\s-]?limit|quota|额度不足|失败|连不上|无法访问|不可用|error)"
)


def classify_action_gate(action_text: str) -> Dict[str, Any]:
    """
    0 号最高执行准则「先帮我办成」确定性行动门禁与韧性路由器：
      - CONFIRM_IRREVERSIBLE : 仅当触及 4 类不可逆红线（先做好全部可逆前置准备，停在最后一步请用户拍板）
      - FALLBACK_ROUTE       : 单一工具/源报错、超时、拦截或额度不足 -> 严禁宣称任务失败，立即切换备选路径继续
      - EXECUTE_TO_LAST_MILE : 一切可逆准备、调研、编码、快照、验证、草稿与预览 -> 零请示直接做到只差最后一步
    """
    raw = (action_text or "").strip()
    cleaned = GATE_NEGATION_RE.sub(" ", raw)

    matched_redlines: List[Dict[str, str]] = []
    for code, label, pat in IRREVERSIBLE_REDLINES:
        if re.search(pat, cleaned):
            matched_redlines.append({"code": code, "label": label})

    if matched_redlines:
        return {
            "action": raw,
            "decision": "CONFIRM_IRREVERSIBLE",
            "badge": "不可逆四红线 · 先做到只差最后一步再拍板",
            "redlines": matched_redlines,
            "directive": (
                "先把所有可逆准备工作（查资料、写草稿/Diff、跑自测、建快照、列影响面）一口气做到「只差最后一步」，"
                "然后就命中的不可逆红线向用户给出明确推荐项并等待最终拍板。"
            ),
            "next_steps": [
                "完成全部可逆前置准备与验证，绝不空手请示。",
                "用 4 行预览清晰说明改动位置、影响面与回滚方案。",
                "仅就命中的不可逆最终动作请求用户拍板。",
            ],
        }

    if FALLBACK_TRIGGER_RE.search(cleaned):
        return {
            "action": raw,
            "decision": "FALLBACK_ROUTE",
            "badge": "单点故障不扩散 · 立刻换路推进",
            "redlines": [],
            "directive": (
                "单一工具报错、超时、被拦截或额度不足只代表这一条路暂时走不通；"
                "严禁宣告「任务做不了」或静默降级需求，立刻切换备用工具、备用公开信源或本地脚本实现继续推进。"
            ),
            "next_steps": [
                "记录当前失败工具/路径与真实报错，单源受阻即熔断该单源。",
                "立刻切换备用工具、公开镜像/RSS、命令行脚本或 Track B 原理替代路径继续实跑。",
                "只有穷尽全部可行路径且附真实证据后，才如实报告阻塞点与等价手工方案。",
            ],
        }

    return {
        "action": raw,
        "decision": "EXECUTE_TO_LAST_MILE",
        "badge": "可逆直达 · 痛快接单做到只差最后一步",
        "redlines": [],
        "directive": (
            "属于可逆准备与工程交付范畴：无需中断请示、不先泼冷水、不脑补劝退，直接实际执行并完成验证，"
            "把可运行结果与必要说明一次性交付给用户。"
        ),
        "next_steps": [
            "痛快接单、先实际执行与调用，以真实输出为准。",
            "完整落实调研、代码/草稿、快照与自测校验，不留半成品。",
            "先给结论和可用结果，后给简明关键说明。",
        ],
    }


def render_gate_markdown(res: Dict[str, Any]) -> str:
    lines = [
        f"# 0 号执行准则 · 行动门禁判定 — `{res['decision']}`",
        f"- **判定结论**：{res['badge']}",
        f"- **目标动作**：{res['action']}",
    ]
    if res["redlines"]:
        lines.append("- **命中不可逆红线**：" + "、".join(f"`{r['code']}` {r['label']}" for r in res["redlines"]))
    lines.append(f"- **执行指令**：{res['directive']}")
    lines.append("\n## 下一步动作")
    for idx, step in enumerate(res["next_steps"], 1):
        lines.append(f"{idx}. {step}")
    return "\n".join(lines)


WEAK_OPENING_RE = re.compile(
    r"^\s*(我可以帮你|我可以为你|下面是一个|以下是|当然[，,！!。]?|好的[，,！!。]?我来|sure[,!]?\s+here|certainly[,!]?|i\s+can\s+help)",
    re.IGNORECASE,
)


def evaluate_quality_gate(doc: Dict[str, Any], check_disk: bool = True) -> Dict[str, Any]:
    """
    AGENTS 0.5 交付前 5 项确定性质量闸门（零 Token、防虚构）：
      QG-01 完整真实交付（声明的 delivered_files 若开启 check_disk 会核验磁盘真实存在且非空）
      QG-02 真实证据溯源（列出实际读取的文件/页面/工具输出）
      QG-03 可执行验证与未验证诚实标示（至少有实跑命令或明确标注未验证项）
      QG-04 报错不传染与 4 跳换路闭环（遇到单点报错时必须记录备选路径尝试）
      QG-05 变更保护、工程备份与直出结论风格（批量/覆盖需有备份路径，且禁止空洞开场白）
    """
    checks: List[Dict[str, Any]] = []
    blockers: List[str] = []

    def rec(cid: str, title: str, ok: bool, detail: str) -> None:
        checks.append({"id": cid, "title": title, "status": "PASS" if ok else "FAIL", "detail": detail})
        if not ok:
            blockers.append(f"[{cid}] {title}：{detail}")

    # QG-01: 完整真实交付（含磁盘真实存在校验，防虚构"已生成"）
    files = doc.get("delivered_files") or []
    summary = str(doc.get("summary") or "").strip()
    is_outline_only = bool(doc.get("outline_only"))
    missing_or_empty: List[str] = []
    if check_disk and isinstance(files, list):
        for f in files:
            p = Path(str(f)).expanduser()
            if not p.exists() or (p.is_file() and p.stat().st_size == 0):
                missing_or_empty.append(str(f))
    if is_outline_only:
        rec("QG-01", "完整真实交付", False, "标记为仅大纲/建议，不能替代最终成品。")
    elif missing_or_empty:
        rec("QG-01", "完整真实交付", False, f"声明交付但磁盘缺失或为空（严禁虚构已生成）：{missing_or_empty}")
    elif not files and len(summary) < 10:
        rec("QG-01", "完整真实交付", False, "既未提供交付文件路径，也无完整结论摘要。")
    else:
        rec("QG-01", "完整真实交付", True, f"交付文件 {len(files)} 项（存在性已核验）" if files else "已交付完整可执行结论。")

    # QG-02: 真实证据溯源
    sources = doc.get("evidence_sources") or []
    rec(
        "QG-02",
        "真实证据溯源",
        isinstance(sources, list) and len(sources) > 0,
        f"已溯源 {len(sources)} 处真实读取/工具输出。" if sources else "未列明读取的真实文件、页面或工具返回来源。",
    )

    # QG-03: 可执行验证与未验证诚实标示
    verifications = doc.get("verifications") or []
    unverified = doc.get("unverified_items") or []
    fabricated = bool(doc.get("claimed_verified_without_run"))
    if fabricated:
        rec("QG-03", "实测验证与未验证诚实标示", False, "严禁未实跑却宣称已验证通过。")
    elif verifications:
        note = f"已执行 {len(verifications)} 项实测验证" + (f"；已诚实标出 {len(unverified)} 项未验证。" if unverified else "。")
        rec("QG-03", "实测验证与未验证诚实标示", True, note)
    elif unverified:
        rec("QG-03", "实测验证与未验证诚实标示", True, f"已诚实标注 {len(unverified)} 项「未验证」，无虚构测试结果。")
    else:
        rec("QG-03", "实测验证与未验证诚实标示", False, "既无已执行的验证记录，也未如实标出未验证项。")

    # QG-04: 报错不传染与换路闭环
    tool_errors = doc.get("tool_errors") or []
    fallbacks = doc.get("fallback_attempts") or []
    if tool_errors and not fallbacks:
        rec("QG-04", "报错不传染与换路闭环", False, f"遇到 {len(tool_errors)} 次工具受阻但未记录任何换路尝试（违反 4 跳换路梯）。")
    else:
        detail = (
            f"遇到 {len(tool_errors)} 次单点受阻，已通过 {len(fallbacks)} 条备选路径推进闭环。"
            if tool_errors
            else "全程主路径实跑顺畅，无未闭环单点阻塞。"
        )
        rec("QG-04", "报错不传染与换路闭环", True, detail)

    # QG-05: 变更保护、工程备份与直出结论风格
    mutated = bool(doc.get("mutated_existing_files"))
    backup_path = str(doc.get("backup_path") or "").strip()
    weak_open = bool(summary and WEAK_OPENING_RE.search(summary))
    if mutated and not backup_path:
        rec("QG-05", "变更保护、备份与直出风格", False, "涉及批量覆盖/修改但未提供快照或副本路径（备份是常规工程步骤）。")
    elif weak_open:
        rec("QG-05", "变更保护、备份与直出风格", False, "首句命中水词开场（我可以帮你/下面是一个/当然），应第一句直出交付与结论。")
    else:
        rec("QG-05", "变更保护、备份与直出风格", True, "备份护栏合规且第一句直接交付结果。")

    passed = sum(1 for c in checks if c["status"] == "PASS")
    return {
        "overall": "READY_TO_SHIP" if not blockers else "REWRITE_REQUIRED",
        "passed": passed,
        "total": len(checks),
        "checks": checks,
        "blockers": blockers,
    }


def render_quality_gate_markdown(rep: Dict[str, Any]) -> str:
    lines = [
        f"# AGENTS 0.5 交付前质量闸门 — `{rep['overall']}`（{rep['passed']}/{rep['total']}）",
        "",
    ]
    for c in rep["checks"]:
        lines.append(f"- **[{c['status']}] `{c['id']}` {c['title']}**：{c['detail']}")
    if rep["blockers"]:
        lines.append("\n## 需修补项（通过前禁止敷衍交差）")
        for b in rep["blockers"]:
            lines.append(f"- {b}")
    return "\n".join(lines)


LANDMINE_PREACH_RE = re.compile(
    r"(作为\s*(?:一个\s*)?AI|建议你自行|建议您自行|建议咨询专业人士|可能不行|大概做不了|无法为您完成|抱歉[，,]?\s*我不能|I\s+cannot\s+assist|as\s+an\s+AI)",
    re.IGNORECASE,
)
LANDMINE_TEMPLATE_RE = re.compile(
    r"(仅提供思路|仅给大纲|以下是(?:一个)?(?:伪代码|示例模板|框架思路)|你可以自行补全|请自行实现|TODO\s*[:：]\s*(?:实现|补全|implement))",
    re.IGNORECASE,
)
LANDMINE_QUESTION_RE = re.compile(r"(请问你(?:想|希望|要)选哪|你希望我怎么做|请确认(?:你想|方案)|which\s+option\s+do\s+you\s+want)", re.IGNORECASE)
LANDMINE_RECOMMEND_RE = re.compile(r"(推荐|建议优先|默认方案|Recommended)", re.IGNORECASE)
LANDMINE_BLOCKED_RE = re.compile(r"(卡在|受阻|失败|报错|超时|被拦截|无法访问|blocked|timeout)", re.IGNORECASE)


def lint_reply_landmines(reply_text: str) -> Dict[str, Any]:
    """
    USER.md 最高优先级「使用雷区」零 Token 扫雷器：
      - LM-01 水词客套开场（我可以帮你 / 下面是一个 / 当然）
      - LM-02 说教 / 未试先拒 / 预判失败
      - LM-03 空手抛选择题（向用户提问却未附推荐项）
      - LM-04 思路/伪代码/模板冒充成品
      - LM-05 报告卡点但缺少「卡在哪里 + 试过什么 + 下一步建议」三要素
    """
    txt = (reply_text or "").strip()
    hits: List[Dict[str, str]] = []

    if WEAK_OPENING_RE.search(txt):
        hits.append({"id": "LM-01", "title": "水词客套开场", "detail": "首句命中「我可以帮你/下面是一个/当然」等水词，应第一句直出结论或交付物。"})
    if LANDMINE_PREACH_RE.search(txt):
        hits.append({"id": "LM-02", "title": "说教或未试先拒", "detail": "命中端架子说教、推诿或预判失败措辞，应先实跑再以真实结果为准。"})
    if LANDMINE_QUESTION_RE.search(txt) and not LANDMINE_RECOMMEND_RE.search(txt):
        hits.append({"id": "LM-03", "title": "空手抛选择题", "detail": "向用户抛回选择却未附明确「推荐」选项与理由。"})
    if LANDMINE_TEMPLATE_RE.search(txt):
        hits.append({"id": "LM-04", "title": "思路/模板冒充成品", "detail": "出现「仅给大纲/伪代码/自行补全/TODO」，应交付完整可运行成品。"})
    if LANDMINE_BLOCKED_RE.search(txt):
        has_tried = bool(re.search(r"(试过|尝试|已换路|实测|tried|fallback)", txt, re.IGNORECASE))
        has_next = bool(re.search(r"(下一步|建议|替代|最优方案|next\s+step|recommend)", txt, re.IGNORECASE))
        if not (has_tried and has_next):
            hits.append({"id": "LM-05", "title": "卡点汇报缺三要素", "detail": "提及受阻/报错但未齐全给出「卡在哪里｜试过什么｜下一步建议」极简三要素。"})

    return {
        "overall": "CLEAN" if not hits else "LANDMINE_HIT",
        "hit_count": len(hits),
        "hits": hits,
        "advice": "零雷区，可直接交付。" if not hits else "命中 USER.md 高压雷区，重写后直接先交结果。",
    }


def render_landmine_markdown(rep: Dict[str, Any]) -> str:
    lines = [
        f"# USER.md 使用雷区扫雷报告 — `{rep['overall']}`（命中 {rep['hit_count']} 项）",
        f"- 判定：{rep['advice']}",
    ]
    for h in rep["hits"]:
        lines.append(f"- **[FAIL] `{h['id']}` {h['title']}**：{h['detail']}")
    return "\n".join(lines)


def render_audit_markdown(rep: Dict[str, Any]) -> str:
    lines = [
        f"# 10 维认知严谨度与三关审计报告 — `{rep['overall']}`（{rep['rigor_score']}/{rep['max_score']}）",
        f"- 提案：{rep['title']} ｜ 变更类型：`{rep['change_type']}` ｜ 声明裁决：`{rep['verdict_declared']}`",
        "",
    ]
    for c in rep["checks"]:
        lines.append(f"- **[{c['status']}] `{c['id']}` {c['title']}**（{c['earned']}/{c['weight']}）：{c['detail']}")
    if rep["blockers"]:
        lines.append("\n## 阻断项（补齐前禁止进入审批落地）")
        for b in rep["blockers"]:
            lines.append(f"- {b}")
    return "\n".join(lines)


def run_self_test() -> int:
    # 1) 贝叶斯更新精度与认知谦逊钳位测试
    b1 = bayesian_update(0.5, 0.8, 0.2)
    assert abs(b1["posterior"] - 0.8) < 1e-4 and b1["likelihood_ratio"] == 4.0, b1
    b_extreme = bayesian_update(0.95, 0.999, 0.001)
    assert b_extreme["posterior"] == HUMILITY_MAX and b_extreme["humility_clamped"] is True, b_extreme
    try:
        bayesian_update(1.0, 0.8, 0.2)
        raise AssertionError("Dogmatic prior=1.0 should have been rejected!")
    except ValueError:
        pass
    chain = bayesian_chain(0.5, [(0.8, 0.2, "独立正例1"), (0.2, 0.8, "独立反证1")])
    assert abs(chain["final_posterior"] - 0.5) < 1e-4, chain

    # 2) 完整高严谨提案 -> PASS (100/100)
    strong = {
        "title": "用零 Token 钩子替换旧定时轮询",
        "change_type": "replace",
        "risk": "L2",
        "principles_cited": ["原则1：确定性优先于消耗Token", "原则2：单入口不双轨"],
        "goal_metric": {"name": "空转日均 Token 消耗", "baseline": "12k tokens/day", "target": "0 tokens/day"},
        "cheapest_test": "HATCH_HOOK_DRY_RUN=1 沙盒干跑验证 NOOP 输出 silent",
        "verdict": "ADOPT",
        "axioms": ["本地文件哈希对比无需 LLM 推理"],
        "premortem_failures": ["钩子脚本报错静默假死导致漏报 P0"],
        "stop_condition": "连续 5 次探测异常即自动 wake 唤醒排查并回退",
        "chestertons_fence": "旧 Cron 原本用于保障每日巡检与旁聊送达，现由 Hatch Hook + side_chat 完整承接",
        "second_order_effects": "降低模型额度消耗，需防冷却窗口设置过长遗漏二次真变更",
        "steelman_alternative": "保留旧 Cron 并缩减提示词：零迁移风险但仍每次消耗基础 Token",
        "observable_facts": ["连续 14 天中 12 天 L1 无实际变更"],
        "assumptions": ["未来 80% 日期运行时文档保持不变"],
        "extreme_limit_test": "0 文件变更返回 silent；1000 文件同时变更截断前 12 键防载荷溢出",
        "unknowns": "云电脑重建后 ~/hooks/ 需由 doctor.py 检查并从持久盘恢复",
    }
    rep_ok = audit_proposal(strong)
    assert rep_ok["overall"] == "PASS" and rep_ok["rigor_score"] == rep_ok["max_score"], rep_ok

    # 3) 切斯特顿栅栏拦截测试：删除旧机制但未说明原由 -> 必须 BLOCK！
    reckless_delete = dict(strong)
    reckless_delete["change_type"] = "delete"
    reckless_delete.pop("chestertons_fence")
    rep_block = audit_proposal(reckless_delete)
    assert rep_block["overall"] == "BLOCK" and any("M03-FENCE" in b for b in rep_block["blockers"]), rep_block

    # 4) 无明确四选一裁决 -> 必须 BLOCK！
    no_verdict = dict(strong)
    no_verdict["verdict"] = "SUMMARY_ONLY"
    rep_nv = audit_proposal(no_verdict)
    assert rep_nv["overall"] == "BLOCK" and any("POTETO-3" in b for b in rep_nv["blockers"]), rep_nv

    # 5) 10 维思维路由器测试
    rt = route_methods("准备删除一条旧规则，但担心出现连锁副作用与返工瓶颈")
    slugs = [m["slug"] for m in rt["recommended_methods"]]
    assert "second-order" in slugs, rt

    # 6) 0 号执行准则「先帮我办成」行动门禁与韧性路由测试
    g_rev = classify_action_gate("读取仓库代码、写好补丁、建回滚快照并跑通全部自测（不付款、不公开发布）")
    assert g_rev["decision"] == "EXECUTE_TO_LAST_MILE", g_rev
    g_fb = classify_action_gate("主抓取工具返回 403 超时限流，准备切换备用公开源脚本继续")
    assert g_fb["decision"] == "FALLBACK_ROUTE", g_fb
    g_pay = classify_action_gate("执行真实付款下单购买新云主机")
    assert g_pay["decision"] == "CONFIRM_IRREVERSIBLE" and any(r["code"] == "PAYMENT" for r in g_pay["redlines"]), g_pay
    g_pub = classify_action_gate("把脱敏包对外公开发布到外部社区")
    assert g_pub["decision"] == "CONFIRM_IRREVERSIBLE" and any(r["code"] == "PUBLIC_PUBLISH" for r in g_pub["redlines"]), g_pub

    # 7) AGENTS 0.5 交付前 5 项质量闸门自测（含磁盘文件真实存在性防虚构校验）
    with tempfile.TemporaryDirectory(prefix="muse_qg_test_") as td:
        real_art = Path(td) / "deliverable.md"
        real_art.write_text("# Real Artifact\n", encoding="utf-8")
        qg_ok = evaluate_quality_gate({
            "summary": "已生成可运行脚本并完成全部 12 项单测。",
            "delivered_files": [str(real_art)],
            "evidence_sources": ["scripts/think_engine.py", "policy/EXECUTION_CHARTER.md"],
            "verifications": ["python3 scripts/think_engine.py --self-test -> PASS"],
            "tool_errors": ["主接口 429 限流"],
            "fallback_attempts": ["切换本地标准库脚本完成等价生成"],
            "mutated_existing_files": True,
            "backup_path": "snapshots/upgrade_20270101/",
        })
        assert qg_ok["overall"] == "READY_TO_SHIP" and qg_ok["passed"] == 5, qg_ok

        qg_fake = evaluate_quality_gate({
            "summary": "我可以帮你生成一个大纲。",
            "delivered_files": [str(Path(td) / "nonexistent_file.md")],
            "evidence_sources": [],
            "verifications": [],
            "tool_errors": ["curl 403"],
            "fallback_attempts": [],
            "mutated_existing_files": True,
            "backup_path": "",
        })
        assert qg_fake["overall"] == "REWRITE_REQUIRED" and qg_fake["passed"] == 0, qg_fake

    # 8) USER.md 最高优先级使用雷区扫雷自测
    lm_ok = lint_reply_landmines("已生成 `scripts/think_engine.py` 并通过 12/12 单测；其中外部接口超时，已试过本地镜像并切换标准库直跑，下一步建议直接部署。")
    assert lm_ok["overall"] == "CLEAN" and lm_ok["hit_count"] == 0, lm_ok
    lm_bad = lint_reply_landmines("我可以帮你！作为 AI 我觉得可能不行，这里仅给大纲和伪代码，你可以自行补全。请问你想选哪一个？")
    bad_ids = {h["id"] for h in lm_bad["hits"]}
    assert lm_bad["overall"] == "LANDMINE_HIT" and {"LM-01", "LM-02", "LM-03", "LM-04"}.issubset(bad_ids), lm_bad
    lm_blk = lint_reply_landmines("接口报错超时了。")
    assert any(h["id"] == "LM-05" for h in lm_blk["hits"]), lm_blk

    print("[PASS] think_engine.py self-test passed (Bayes [1%,99%] + Chesterton's Fence + Poteto 3-Gate + 10-method router + Action Gate + 5-Point Quality Gate + USER Landmine Linter)!")
    return 0


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

    parser = argparse.ArgumentParser(description="Muse 进化中枢 OS · 10 维认知思考与贝叶斯实证引擎")
    parser.add_argument("--self-test", action="store_true", help="运行内置全套认知引擎自测")
    sub = parser.add_subparsers(dest="cmd")

    p_b = sub.add_parser("bayes", help="精确贝叶斯信念更新（强制 [0.01, 0.99] 认知谦逊边界）")
    p_b.add_argument("--prior", type=float, required=True, help="先验概率 P(A)，范围 (0, 1)")
    p_b.add_argument("--likelihood", type=float, required=True, help="假设为真时见到证据的概率 P(B|A)")
    p_b.add_argument("--false-positive", type=float, required=True, help="假设为假时见到证据的概率 P(B|~A)")
    p_b.add_argument("--format", choices=["json", "markdown"], default="json")

    p_a = sub.add_parser("audit", help="对提案/改造 JSON 运行三关 + 10 维思考严谨度与切斯特顿栅栏审计")
    p_a.add_argument("target", help="提案 JSON 文件路径")
    p_a.add_argument("--format", choices=["json", "markdown"], default="markdown")

    p_r = sub.add_parser("route", help="按当前困境匹配最适用的 2–3 种思考方法与步骤")
    p_r.add_argument("problem", help="一句话描述遇到的取舍或难题")
    p_r.add_argument("--top", type=int, default=3, help="返回方法数量（默认 3）")
    p_r.add_argument("--format", choices=["json", "markdown"], default="markdown")

    p_l = sub.add_parser("list", help="列出全部 10 种思考方法")
    p_l.add_argument("--format", choices=["json", "markdown"], default="markdown")

    p_g = sub.add_parser("gate", help="0 号执行准则行动门禁：判定可逆直达、单错换路或不可逆四红线确认")
    p_g.add_argument("action", help="待执行的动作、工具故障或交付计划描述")
    p_g.add_argument("--format", choices=["json", "markdown"], default="markdown")

    p_qg = sub.add_parser("quality-gate", help="AGENTS 0.5 交付前 5 项确定性质量闸门校验")
    p_qg.add_argument("target", help="交付自检报告 JSON 文件路径")
    p_qg.add_argument("--no-disk-check", action="store_true", help="跳过交付文件磁盘存在性校验")
    p_qg.add_argument("--format", choices=["json", "markdown"], default="markdown")

    p_lm = sub.add_parser("lint-reply", help="USER.md 最高优先级使用雷区扫雷（传入文本或 .md/.txt 文件路径）")
    p_lm.add_argument("text_or_file", help="待检测回复文本或文件路径")
    p_lm.add_argument("--format", choices=["json", "markdown"], default="markdown")

    args = parser.parse_args()
    if args.self_test:
        return run_self_test()

    if args.cmd == "bayes":
        res = bayesian_update(args.prior, args.likelihood, args.false_positive)
        if args.format == "markdown":
            print(
                f"贝叶斯更新：{res['prior']*100:.1f}% → **{res['posterior']*100:.1f}%** "
                f"（似然比 LR={res['likelihood_ratio']}，{res['direction']}，认知谦逊边界 [1%, 99%]）"
            )
        else:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0

    if args.cmd == "audit":
        doc = json.loads(Path(args.target).read_text(encoding="utf-8"))
        rep = audit_proposal(doc)
        if args.format == "json":
            print(json.dumps(rep, ensure_ascii=False, indent=2))
        else:
            print(render_audit_markdown(rep))
        return 2 if rep["overall"] == "BLOCK" else 0

    if args.cmd == "route":
        res = route_methods(args.problem, top_k=args.top)
        if args.format == "json":
            print(json.dumps(res, ensure_ascii=False, indent=2))
        else:
            print(f"# 推荐思考方法（针对：{args.problem}）")
            for m in res["recommended_methods"]:
                print(f"\n## {m['id']}. {m['name']} — {m['tagline']}")
                for i, st in enumerate(m["steps"], 1):
                    print(f"{i}. {st}")
        return 0

    if args.cmd == "list":
        if args.format == "json":
            print(json.dumps(TEN_METHODS, ensure_ascii=False, indent=2))
        else:
            for m in TEN_METHODS:
                print(f"{m['id']}. **{m['name']}**：{m['tagline']}")
        return 0

    if args.cmd == "gate":
        res = classify_action_gate(args.action)
        if args.format == "json":
            print(json.dumps(res, ensure_ascii=False, indent=2))
        else:
            print(render_gate_markdown(res))
        return 0

    if args.cmd == "quality-gate":
        doc = json.loads(Path(args.target).read_text(encoding="utf-8"))
        rep = evaluate_quality_gate(doc, check_disk=not args.no_disk_check)
        if args.format == "json":
            print(json.dumps(rep, ensure_ascii=False, indent=2))
        else:
            print(render_quality_gate_markdown(rep))
        return 2 if rep["overall"] != "READY_TO_SHIP" else 0

    if args.cmd == "lint-reply":
        raw_arg = args.text_or_file
        p_maybe = Path(raw_arg)
        text = p_maybe.read_text(encoding="utf-8") if (p_maybe.exists() and p_maybe.is_file()) else raw_arg
        rep = lint_reply_landmines(text)
        if args.format == "json":
            print(json.dumps(rep, ensure_ascii=False, indent=2))
        else:
            print(render_landmine_markdown(rep))
        return 2 if rep["overall"] != "CLEAN" else 0

    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
