#!/usr/bin/env python3
"""
build_space_data.py — Muse 进化中枢 OS · Space 数据聚合与静态页面注入构建脚本
============================================================================

功能概述：
  将 ~/workspace/evolution-os/ 下的结构化数据（proposals.json、sources_config.json、
  change_requests.json、pending_l1_queue.jsonl、internal_friction.jsonl 等）安全聚合为
  统一的 state.json，并将其以防 XSS 注入的方式内联到 space/template.html 中，生成可直接
  由 Meta Muse Space 渲染或离线打开的完整单文件 HTML。

典型用法：
  python3 scripts/build_space_data.py --base-dir ~/workspace/evolution-os --template space/index.html --out-html space/dist/index.html
  python3 scripts/build_space_data.py --self-test
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List


def read_json_safe(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def read_jsonl_safe(path: Path) -> List[dict]:
    if not path.exists():
        return []
    rows: List[dict] = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            rows.append(json.loads(line))
        except Exception:
            continue
    return rows


def safe_inline_json(obj: Any) -> str:
    """防止在 <script> 标签内出现 </script> 或 HTML 注释逃逸。"""
    raw = json.dumps(obj, ensure_ascii=False, indent=2)
    return raw.replace("<", "\\u003c").replace(">", "\\u003e").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")


def build_state(base_dir: Path) -> Dict[str, Any]:
    now_str = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M")

    proposals = read_json_safe(base_dir / "data" / "proposals.json", [])
    sources = read_json_safe(base_dir / "sources" / "sources_config.json", [])
    change_requests = read_json_safe(base_dir / "data" / "change_requests.json", [])
    intercepts = read_json_safe(base_dir / "data" / "intercepts.json", [])
    baseline = read_json_safe(base_dir / "policy" / "BASELINE_INVENTORY.json", {})
    meta_cfg = read_json_safe(base_dir / "policy" / "meta_settings.json", {})
    l1_queue = read_jsonl_safe(base_dir / "data" / "pending_l1_queue.jsonl")
    friction = read_jsonl_safe(base_dir / "data" / "internal_friction.jsonl")

    p0_alerts = []
    for item in l1_queue:
        if item.get("priority") == "P0":
            p0_alerts.append({
                "id": item.get("event_id", "P0-L1"),
                "title": f"L1 运行时自省检测到高优变更：{item.get('rel_key', 'unknown')}",
                "summary": "；".join(item.get("reasons", [])) or "请核查最新运行时差异报告。",
                "source": "L1 · watch_runtime_diff.py（T1 官方一手）",
                "detected_at": item.get("queued_at", now_str),
            })

    # 统计婉拒归因分布
    reason_counts: Dict[str, int] = {}
    for p in proposals:
        code = p.get("pass_reason_code")
        if code:
            bucket = str(code).split("（")[0].split("：")[0].strip()
            reason_counts[bucket] = reason_counts.get(bucket, 0) + 1
    pass_reasons = [{"label": k, "count": v} for k, v in sorted(reason_counts.items(), key=lambda kv: -kv[1])]

    state: Dict[str, Any] = {
        "meta": {
            "policy_version": meta_cfg.get("policy_version", "v2.0"),
            "last_scan_at": meta_cfg.get("last_scan_at", now_str),
            "daily_time": meta_cfg.get("daily_time", "08:30"),
            "daily_cap": meta_cfg.get("daily_cap", 5),
            "priority_threshold": meta_cfg.get("priority_threshold", 85),
            "scanned_last_run": meta_cfg.get("scanned_last_run", len(proposals)),
        },
        "p0_alerts": p0_alerts,
        "proposals": proposals,
        "change_requests": change_requests,
        "intercepts": intercepts,
    }
    if sources:
        state["sources"] = sources
    if baseline:
        state["policy"] = baseline
    if friction:
        state["endogenous_findings"] = friction
    if pass_reasons:
        state["meta_stats"] = {"pass_reasons": pass_reasons, "pruning_candidates": []}
    return state


def inject_state_into_html(template_html: str, state: Dict[str, Any]) -> str:
    inject_tag = f"<script>window.__EVOLUTION_STATE__ = {safe_inline_json(state)};</script>\n"
    marker = "  <script>"
    idx = template_html.find(marker)
    if idx != -1:
        return template_html[:idx] + "  " + inject_tag + template_html[idx:]
    idx2 = template_html.lower().rfind("</body>")
    if idx2 != -1:
        return template_html[:idx2] + inject_tag + template_html[idx2:]
    return template_html + "\n" + inject_tag


def run_self_test() -> int:
    with tempfile.TemporaryDirectory(prefix="muse_build_selftest_") as td:
        root = Path(td)
        base = root / "evolution-os"
        (base / "data").mkdir(parents=True)
        (base / "sources").mkdir(parents=True)
        (base / "policy").mkdir(parents=True)

        # 包含故意构造的 </script> 字符串，验证防 XSS 注入转义
        (base / "data" / "proposals.json").write_text(json.dumps([
            {
                "id": "EV-0101",
                "title": "Test </script><img src=x> safe escaping",
                "status": "待审阅",
                "report_date": "2026-12-27",
                "source_layer": "L3",
                "source_trust": "T2",
                "absorption_track": "B",
                "risk_level": "L1",
                "score_total": 86,
                "score_rationale": "Self-test card",
                "verdict_recommendation": "Test adopt",
                "current_way": "Manual",
                "after_change": "Automated",
                "benefits": "Faster",
                "downsides": "None",
                "pass_reason_code": "已有同类（旧模块）",
            }
        ], ensure_ascii=False), encoding="utf-8")

        (base / "data" / "pending_l1_queue.jsonl").write_text(json.dumps({
            "event_id": "L1-TEST-01",
            "priority": "P0",
            "rel_key": "docs:spaces.md",
            "reasons": ["breaking change"],
            "queued_at": "2026-12-27 10:00",
        }) + "\n", encoding="utf-8")

        state = build_state(base)
        assert len(state["proposals"]) == 1, "Proposal aggregation failed"
        assert len(state["p0_alerts"]) == 1, "P0 alert aggregation failed"
        assert state["meta_stats"]["pass_reasons"][0]["label"] == "已有同类", "Pass reason bucket failed"

        fake_tpl = "<html><body>\n  <script>\nconsole.log(window.__EVOLUTION_STATE__);\n  </script>\n</body></html>"
        out_html = inject_state_into_html(fake_tpl, state)
        assert "window.__EVOLUTION_STATE__" in out_html, "State injection missing"
        assert "</script><img" not in out_html, "XSS escape failed!"
        assert "\\u003c/script\\u003e" in out_html, "Expected escaped script tag"

        print("[PASS] build_space_data.py self-test passed (aggregation + P0 + XSS-safe injection)!")
    return 0


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

    parser = argparse.ArgumentParser(description="Muse 进化中枢 OS · Space 数据聚合与构建脚本")
    parser.add_argument("--base-dir", default="~/workspace/evolution-os", help="evolution-os 持久化根目录")
    parser.add_argument("--template", default="", help="Space HTML 模板路径（可选）")
    parser.add_argument("--out-json", default="", help="输出聚合 state.json 路径")
    parser.add_argument("--out-html", default="", help="输出注入真实数据的完整 HTML 路径")
    parser.add_argument("--self-test", action="store_true", help="运行端到端内置自测")
    args = parser.parse_args()

    if args.self_test:
        return run_self_test()

    base_dir = Path(os.path.expanduser(args.base_dir))
    state = build_state(base_dir)

    out_json = Path(os.path.expanduser(args.out_json)) if args.out_json else (base_dir / "space" / "state.json")
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")

    result = {"state_json": str(out_json), "proposals": len(state["proposals"]), "p0_alerts": len(state["p0_alerts"])}

    if args.template and args.out_html:
        tpl_path = Path(os.path.expanduser(args.template))
        out_html_path = Path(os.path.expanduser(args.out_html))
        out_html_path.parent.mkdir(parents=True, exist_ok=True)
        injected = inject_state_into_html(tpl_path.read_text(encoding="utf-8"), state)
        out_html_path.write_text(injected, encoding="utf-8")
        result["out_html"] = str(out_html_path)

    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
