#!/usr/bin/env python3
"""Comprehensive offline tests for decision_bridge (advisory contract, isolation, concurrency, agenda & projection)."""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from datetime import date
import json
from pathlib import Path
import sys
import tempfile
import unittest

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from decision_bridge import (  # noqa: E402
    DecisionStore,
    agenda,
    decision_key,
    load_space_config,
    policy,
    project,
    reminders,
    replay,
    revision,
    route,
    summary,
    thresholds,
)


def make_plan_event(card_id: str = "EV-0101") -> dict:
    return {
        "key": decision_key(card_id),
        "rev": 0,
        "plan": {
            "question": "是否将试点流程扩围到全部日常任务？",
            "choice": "先小范围试点再评估扩围",
            "alternative": "维持旧流程不变",
            "assumption": "新流程可净省时且不增加返工",
            "measure": "整单总工时（人分钟）与一次验收率",
            "stop": "若复核返工超过 15 人分钟或验收率下滑即暂停扩围",
            "skill": "strategic-thinking-engine",
        },
        "action": "观察",
        "reason": "单次试跑制作耗时从 40 分钟降至 25 分钟，但仍缺独立真样本。",
        "next": "下周用同质量独立样本复核整单耗时与返工。",
        "check_on": "2026-12-15",
        "evidence": [
            {
                "origin": "pilot-batch-a",
                "kind": "trial",
                "effect": "support",
                "observation": "演练阶段制作耗时减少 15 人分钟。",
            }
        ],
    }


def make_counter_event(card_id: str = "EV-0101") -> dict:
    return {
        "key": decision_key(card_id),
        "rev": 1,
        "action": "暂停",
        "reason": "真实复核新增 20 人分钟返工，整单反而多花 5 人分钟，跨过 15 分钟临界值。",
        "next": "保留当前试点并排查返工成因，返工降到 15 人分钟以下再重评。",
        "check_on": "2026-12-15",
        "evidence": [
            {
                "origin": "real-batch-b",
                "kind": "field",
                "effect": "counter",
                "observation": "真实交付复核返工 20 人分钟，总工时 45 > 40。",
            }
        ],
    }


class DecisionBridgeTests(unittest.TestCase):
    def test_advisory_policy_defaults_off_and_zero_authority(self):
        cfg = policy()
        self.assertFalse(cfg["enabled"])
        self.assertEqual(cfg["mode"], "advisory")
        self.assertFalse(any(cfg["authority"].values()))
        self.assertEqual(route(cfg, "decision", ("explicit_decision",), "L3"), "off")

    def test_route_triggers_and_bypass(self):
        cfg = {**policy(), "enabled": True}
        self.assertEqual(route(cfg, "translation", (), "L1"), "skip")
        self.assertEqual(route(cfg, "routine_execution", (), "L2"), "skip")
        self.assertEqual(route(cfg, "proposal", (), "L2"), "review")
        self.assertEqual(route(cfg, "proposal", ("material_tradeoff",), "L1"), "review")
        self.assertEqual(route(cfg, "translation", ("contradictory_evidence",), "L1"), "review")

    def test_counter_evidence_blocks_maintain_and_signals_counter(self):
        ev0 = make_plan_event("EV-0101")
        r1 = revision("EV-0101", ev0, None, date(2026, 12, 1))
        self.assertEqual(r1["rev"], 1)
        self.assertEqual(r1["signal"], "待补实效")

        bad_maintain = {**make_counter_event("EV-0101"), "action": "维持"}
        with self.assertRaises(ValueError):
            revision("EV-0101", bad_maintain, r1, date(2026, 12, 8))

        r2 = revision("EV-0101", make_counter_event("EV-0101"), r1, date(2026, 12, 8))
        self.assertEqual(r2["rev"], 2)
        self.assertEqual(r2["action"], "暂停")
        self.assertEqual(r2["signal"], "先查反证")
        self.assertEqual(r2["counter"], 1)

    def test_two_distinct_field_sources_promote_to_verifiable(self):
        r1 = revision("EV-0105", make_plan_event("EV-0105"), None, date(2026, 12, 1))
        ev_fields = {
            "key": "ev-0105",
            "rev": 1,
            "action": "维持",
            "reason": "两组独立真实任务均显著降返工且零反证。",
            "next": "D+30 复核长期稳定性。",
            "check_on": "2026-12-31",
            "evidence": [
                {"origin": "field-a", "kind": "field", "effect": "support", "observation": "独立样本 A 通过。"},
                {"origin": "field-b", "kind": "field", "effect": "support", "observation": "独立样本 B 通过。"},
            ],
        }
        r2 = revision("EV-0105", ev_fields, r1, date(2026, 12, 10))
        self.assertEqual(r2["signal"], "可复验经验")
        self.assertEqual(r2["field_support"], 2)

    def test_projection_strips_private_fields_and_restores_cleanly_when_off(self):
        r1 = revision("EV-0101", make_plan_event("EV-0101"), None, date(2026, 12, 1))
        r2 = revision("EV-0101", make_counter_event("EV-0101"), r1, date(2026, 12, 8))
        cards = [
            {"id": "EV-0101", "score": 86, "status": "已落地观察", "title": "试点卡"},
            {"id": "EV-0102", "score": 62, "status": "待审阅", "title": "轻改卡"},
        ]
        proj_on = project(cards, {"EV-0101": r2}, enabled=True)
        self.assertEqual(set(proj_on[0]["decision"].keys()), {"rev", "action", "signal", "field_support", "counter", "check_on"})
        self.assertNotIn("plan", proj_on[0]["decision"])
        self.assertNotIn("evidence", proj_on[0]["decision"])
        self.assertEqual(proj_on[0]["score"], 86)
        self.assertNotIn("decision", proj_on[1])

        proj_off = project(proj_on, {"EV-0101": r2}, enabled=False)
        self.assertEqual(proj_off, cards)

    def test_thresholds_exact_break_even(self):
        case = {
            "variable": "复核返工工时",
            "unit": "人分钟",
            "direction": "min",
            "domain": [0, 30],
            "probes": [10, 15, 20],
            "options": [
                {"name": "旧流程", "eligible": True, "fixed": 40, "rate": 0},
                {"name": "新流程", "eligible": True, "fixed": 25, "rate": 1},
            ],
        }
        res = thresholds.evaluate(case)
        self.assertEqual(res["switches"], ["15"])

    def test_cross_space_isolation_and_concurrent_writers_and_agenda_dedup(self):
        with tempfile.TemporaryDirectory(prefix="muse_decision_store_") as td:
            base = Path(td)
            store_a = DecisionStore(base, space_id="space-alpha")
            store_b = DecisionStore(base, space_id="space-beta")

            # Identical card EV-0101 in two spaces must NEVER bleed across spaces
            rec_a1 = store_a.append_revision("EV-0101", "cr-0001", make_plan_event("EV-0101"), date(2026, 12, 1), landed_on="2026-12-01")
            rec_a2 = store_a.append_revision("EV-0101", "cr-0001", make_counter_event("EV-0101"), date(2026, 12, 8))
            rec_b1 = store_b.append_revision("EV-0101", "cr-0001", make_plan_event("EV-0101"), date(2026, 12, 2))

            self.assertEqual(rec_a2["latest"]["signal"], "先查反证")
            self.assertEqual(rec_b1["latest"]["signal"], "待补实效")
            self.assertEqual(store_a.latest_by_card(["EV-0101"])["EV-0101"]["rev"], 2)
            self.assertEqual(store_b.latest_by_card(["EV-0101"])["EV-0101"]["rev"], 1)

            # Two concurrent writers racing on rev=1 in space-beta: exactly 1 succeeds, 1 raises ValueError!
            def try_write(tag_name: str):
                ev = make_counter_event("EV-0101")
                ev["evidence"][0]["origin"] = f"origin-{tag_name}"
                return store_b.append_revision("EV-0101", "cr-0001", ev, date(2026, 12, 9))

            with ThreadPoolExecutor(max_workers=2) as pool:
                futs = [pool.submit(try_write, "w1"), pool.submit(try_write, "w2")]
                outcomes = []
                for f in futs:
                    try:
                        outcomes.append(("ok", f.result()["latest"]["rev"]))
                    except ValueError as exc:
                        outcomes.append(("err", str(exc)))
            ok_cnt = sum(1 for k, _ in outcomes if k == "ok")
            err_cnt = sum(1 for k, _ in outcomes if k == "err")
            self.assertEqual((ok_cnt, err_cnt), (1, 1), f"Concurrent race failed: {outcomes}")

            # Daily + weekly agenda deduplication via private handled store
            cfg = {**policy(), "enabled": True}
            day = date(2026, 12, 15)
            rows_a = store_a.list_records()
            daily = agenda(cfg, rows_a, day, weekly=False, handled=store_a.get_handled())
            self.assertEqual([j["reason"] for j in daily], ["counter", "due", "D+7", "D+14"])

            store_a.mark_handled(j["id"] for j in daily)
            self.assertEqual(agenda(cfg, rows_a, day, weekly=False, handled=store_a.get_handled()), [])
            weekly_only = agenda(cfg, rows_a, day, weekly=True, handled=store_a.get_handled())
            self.assertEqual([j["reason"] for j in weekly_only], ["week:2026-12-14"])

            # Local policy override toggle (only enabled + follow_days allowed)
            (base / "policy").mkdir(parents=True, exist_ok=True)
            (base / "policy" / "decision_bridge.json").write_text(
                json.dumps({"enabled": True, "space_id": "space-alpha", "follow_days": [7, 14, 30]}),
                encoding="utf-8",
            )
            merged = load_space_config(base)
            self.assertTrue(merged["enabled"])
            self.assertEqual(merged["space_id"], "space-alpha")


if __name__ == "__main__":
    unittest.main()
