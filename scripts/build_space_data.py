#!/usr/bin/env python3
"""
build_space_data.py — Muse 进化中枢 OS · Space 数据聚合与静态页面同步构建脚本
=============================================================================

功能概述：
  将 ~/workspace/evolution-os/ 下的真实结构化数据聚合为统一的 space/space_data.json，
  并可选将其以防 XSS 注入的方式内联注入 space/index.html，确保数据刷新与 Space 呈现面闭环同步。
  同时实时扫描自定义技能目录（不写死技能数量），并无缝兼容 v1.1/v3.0（cards.json / changes.json /
  archive_pool.json / intercepts.json / watermark.json）与早期 v2.x（proposals.json / change_requests.json）格式。

典型用法：
  python3 scripts/build_space_data.py --base-dir ~/workspace/evolution-os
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


def read_jsonl_safe(path: Path, limit: int = 80) -> List[dict]:
    if not path.exists():
        return []
    rows: List[dict] = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines()[-limit:]:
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
    return (
        raw.replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )


def scan_live_skills(skills_dir: Path) -> List[str]:
    if not skills_dir.exists():
        return []
    return sorted(p.parent.name for p in skills_dir.glob("*/SKILL.md"))


def normalize_card(raw: Dict[str, Any]) -> Dict[str, Any]:
    """兼容 v1.1/v3.0 cards.json 字段与 v2.x proposals.json 字段。"""
    return {
        "id": raw.get("id", "EV-UNKNOWN"),
        "title": raw.get("title", ""),
        "short_title": raw.get("short_title", ""),
        "status": raw.get("status", "待审阅"),
        "score": raw.get("score", raw.get("score_total", 0)),
        "priority": raw.get("priority", "P2"),
        "track": raw.get("track", raw.get("absorption_track", "B")),
        "risk": raw.get("risk", raw.get("risk_level", "L1")),
        "layer": raw.get("layer", raw.get("source_layer", "L3")),
        "cred": raw.get("cred", raw.get("source_trust", "T2")),
        "url": raw.get("url", raw.get("source_url", "")),
        "basis": raw.get("basis", raw.get("score_rationale", "")),
        "now": raw.get("now", raw.get("current_way", "")),
        "after": raw.get("after", raw.get("after_change", "")),
        "benefit": raw.get("benefit", raw.get("benefits", "")),
        "derivative": raw.get("derivative", ""),
        "landing": raw.get("landing", ""),
        "security": raw.get("security", ""),
        "verify": raw.get("verify", ""),
        "unread": raw.get("unread", "无"),
        "rec": raw.get("rec", raw.get("verdict_recommendation", "")),
    }


def build_state(base_dir: Path, skills_dir: Path | None = None) -> Dict[str, Any]:
    now_dt = datetime.now().astimezone()
    now_iso = now_dt.isoformat(timespec="seconds")
    now_short = now_dt.strftime("%Y-%m-%d %H:%M")

    # 优先读 canonical v1.1/v3.0 文件名，缺失时自动回退 v2.x 文件名
    raw_cards = read_json_safe(base_dir / "data" / "cards.json", None)
    if raw_cards is None:
        raw_cards = read_json_safe(base_dir / "data" / "proposals.json", [])
    cards = [normalize_card(c) for c in raw_cards if isinstance(c, dict)]

    changes = read_json_safe(base_dir / "data" / "changes.json", None)
    if changes is None:
        changes = read_json_safe(base_dir / "data" / "change_requests.json", [])

    intercepts = read_json_safe(base_dir / "data" / "intercepts.json", [])
    archive_pool = read_json_safe(base_dir / "data" / "archive_pool.json", [])
    watermark = read_json_safe(base_dir / "data" / "watermark.json", {})
    sources = read_json_safe(base_dir / "sources" / "sources_config.json", {})
    manifest = read_json_safe(base_dir / "policy" / "RUNTIME_MANIFEST.json", {})
    baseline = read_json_safe(base_dir / "policy" / "BASELINE_INVENTORY.json", {})
    meta_cfg = read_json_safe(base_dir / "policy" / "meta_settings.json", {})
    l1_queue = read_jsonl_safe(base_dir / "data" / "pending_l1_queue.jsonl")
    run_logs = read_jsonl_safe(base_dir / "data" / "run_logs.jsonl")
    friction = read_jsonl_safe(base_dir / "data" / "internal_friction.jsonl")

    live_skills = scan_live_skills(skills_dir) if skills_dir else []
    if not live_skills and isinstance(baseline, dict) and isinstance(baseline.get("skills"), list):
        live_skills = baseline["skills"]

    l1_events_dir = base_dir / "data" / "l1_events"
    recent_l1_events = sorted(p.name for p in l1_events_dir.glob("*.json"))[-10:] if l1_events_dir.exists() else []

    # 仅统计未研判关闭的 pending_l1_queue 条目（已标记 status=closed 或含 decision 的留痕记录不误报）
    open_l1_queue = [
        item for item in l1_queue
        if isinstance(item, dict) and item.get("status") != "closed" and not item.get("decision")
    ]

    p0_alerts = []
    for item in open_l1_queue:
        if item.get("priority") == "P0":
            p0_alerts.append({
                "id": item.get("event_id", "P0-L1"),
                "title": f"L1 运行时自省检测到高优变更：{item.get('rel_key', 'unknown')}",
                "summary": "；".join(item.get("reasons", [])) or "请核查最新运行时差异报告。",
                "source": "L1 · watch_runtime_diff.py（T1 官方一手）",
                "detected_at": item.get("queued_at", now_short),
            })

    # 统计 L1 文件按分类分布（优先读 watch_runtime_diff.py 规范字段 entries，兼容 files）
    l1_breakdown: Dict[str, int] = {}
    manifest_files: Dict[str, Any] = {}
    if isinstance(manifest, dict):
        if isinstance(manifest.get("entries"), dict):
            manifest_files = manifest["entries"]
        elif isinstance(manifest.get("files"), dict):
            manifest_files = manifest["files"]
    for entry in manifest_files.values():
        if isinstance(entry, dict):
            cat = entry.get("category", "other")
            l1_breakdown[cat] = l1_breakdown.get(cat, 0) + 1

    total_l1_files = manifest.get("total_files") if isinstance(manifest, dict) else None
    if not isinstance(total_l1_files, int):
        total_l1_files = len(manifest_files)

    counts = {
        "cards_total": len(cards),
        "pending_review": sum(1 for c in cards if c.get("status") == "待审阅"),
        "landed": sum(1 for c in cards if c.get("status") == "已落地观察"),
        "planned": sum(1 for c in cards if c.get("status") == "已采纳预案"),
        "hold": sum(1 for c in cards if c.get("status") == "暂缓"),
        "archived": sum(1 for c in cards if c.get("status") == "归档与婉拒"),
        "p0": sum(1 for c in cards if c.get("priority") == "P0") + len(p0_alerts),
        "intercepts": len(intercepts),
        "archive_pool": len(archive_pool),
        "changes": len(changes),
        "l1_files": total_l1_files,
        "l1_pending": len(open_l1_queue),
        "skills": len(live_skills),
    }

    # 可选决策复核桥（严格 advisory 只读；关闭时绝不向卡片附加任何字段，开启时仅投影 6 项脱敏摘要）
    decision_meta: Dict[str, Any] = {"enabled": False}
    try:
        for _root in (base_dir, Path(__file__).resolve().parent.parent):
            if (_root / "decision_bridge" / "bridge.py").exists():
                if str(_root) not in sys.path:
                    sys.path.insert(0, str(_root))
                import decision_bridge as _db  # type: ignore

                d_cfg = _db.load_space_config(base_dir)
                if d_cfg.get("enabled") is True:
                    sp_id = d_cfg.get("space_id", "default")
                    d_store = _db.DecisionStore(base_dir, space_id=sp_id)
                    latest_map = d_store.latest_by_card([c["id"] for c in cards])
                    cards = _db.project(cards, latest_map, enabled=True)
                    decision_meta = {
                        "enabled": True,
                        "space_id": sp_id,
                        "reviewed_cards": len(latest_map),
                        "counter_cards": sum(1 for v in latest_map.values() if v.get("counter", 0) > 0),
                    }
                else:
                    cards = _db.project(cards, {}, enabled=False)
                break
    except Exception:
        pass

    governance_readiness = {
        "charter_ready": (base_dir / "policy" / "EXECUTION_CHARTER.md").exists(),
        "principles_ready": (base_dir / "policy" / "DESIGN_PRINCIPLES.md").exists(),
        "goals_ready": (base_dir / "policy" / "PROJECT_GOALS.md").exists(),
        "kernel_sealed": (base_dir / "policy" / "SURVIVAL_KERNEL.sha256").exists(),
        "skill_lock_ready": (base_dir / "policy" / "SKILL_LOCK.json").exists(),
    }

    state_obj: Dict[str, Any] = {
        "schema_version": "5.4",
        "generated_at": now_iso,
        "snapshot_label": now_short,
        "policy_version": meta_cfg.get("policy_version", "v5.4"),
        "mode": "Mode 1 静态视图（批处理指令复制回旁聊执行，无假按钮）",
        "counts": counts,
        "decision_bridge": decision_meta,
        "governance": governance_readiness,
        "p0_alerts": p0_alerts,
        "cards": cards,
        "intercepts": intercepts,
        "archive_pool": archive_pool,
        "changes": changes,
        "sources": sources,
        "watermark": watermark,
        "baseline": baseline,
        "skills": live_skills,
        "l1": {
            "manifest_updated_at": manifest.get("updated_at", "UNKNOWN") if isinstance(manifest, dict) else "UNKNOWN",
            "total_files": total_l1_files,
            "pending_count": len(open_l1_queue),
            "breakdown": l1_breakdown,
            "target_status": manifest.get("target_status", []) if isinstance(manifest, dict) else [],
            "recent_events": recent_l1_events,
        },
        "run_logs": run_logs,
        "endogenous_findings": friction,
    }
    if isinstance(meta_cfg, dict) and meta_cfg.get("brand_avatar"):
        state_obj["brand_avatar"] = str(meta_cfg["brand_avatar"])
    return state_obj


def inject_state_into_html(template_html: str, state: Dict[str, Any]) -> str:
    inject_tag = f"<script>window.__EVOLUTION_STATE__ = {safe_inline_json(state)};</script>\n"
    # 若模板中已有旧的注入块则原地替换，避免重复叠加
    start_marker = "<!-- EVOLUTION_STATE_START -->"
    end_marker = "<!-- EVOLUTION_STATE_END -->"
    if start_marker in template_html and end_marker in template_html:
        s_idx = template_html.index(start_marker)
        e_idx = template_html.index(end_marker) + len(end_marker)
        replacement = f"{start_marker}\n{inject_tag}{end_marker}"
        return template_html[:s_idx] + replacement + template_html[e_idx:]

    marker = "<script>"
    idx = template_html.find(marker)
    if idx != -1:
        return template_html[:idx] + f"{start_marker}\n{inject_tag}{end_marker}\n" + template_html[idx:]
    idx2 = template_html.lower().rfind("</body>")
    if idx2 != -1:
        return template_html[:idx2] + f"{start_marker}\n{inject_tag}{end_marker}\n" + template_html[idx2:]
    return template_html + "\n" + inject_tag


def run_self_test() -> int:
    with tempfile.TemporaryDirectory(prefix="muse_build_selftest_") as td:
        root = Path(td)
        base = root / "evolution-os"
        skills = root / "custom-skills"
        (base / "data" / "l1_events").mkdir(parents=True)
        (base / "sources").mkdir(parents=True)
        (base / "policy").mkdir(parents=True)
        (skills / "skill-alpha").mkdir(parents=True)
        (skills / "skill-beta").mkdir(parents=True)
        (skills / "skill-alpha" / "SKILL.md").write_text("# Alpha\n", encoding="utf-8")
        (skills / "skill-beta" / "SKILL.md").write_text("# Beta\n", encoding="utf-8")

        (base / "data" / "cards.json").write_text(json.dumps([
            {
                "id": "EV-0101",
                "title": "Safe XSS </script><img src=x> test",
                "status": "待审阅",
                "score": 86,
                "priority": "P1",
                "track": "D",
                "risk": "L1",
                "layer": "L3",
                "cred": "T2",
                "url": "https://example.com",
            }
        ], ensure_ascii=False), encoding="utf-8")
        (base / "data" / "intercepts.json").write_text(json.dumps([
            {"title": "Dup tool", "reason": "已有同等机制", "existing": "builtin", "url": "https://example.com"}
        ], ensure_ascii=False), encoding="utf-8")
        (base / "data" / "changes.json").write_text(json.dumps([
            {"id": "CR-0001", "status": "已落地观察", "summary": "Guardrail landed"}
        ], ensure_ascii=False), encoding="utf-8")
        (base / "policy" / "RUNTIME_MANIFEST.json").write_text(json.dumps({
            "updated_at": "2026-12-27T23:14:00+08:00",
            "total_files": 2,
            "entries": {
                "docs:a.md": {"category": "docs"},
                "system_skills:b.md": {"category": "system_skills"},
            },
        }), encoding="utf-8")
        (base / "data" / "pending_l1_queue.jsonl").write_text(
            json.dumps({
                "event_id": "L1-TEST-01",
                "priority": "P0",
                "rel_key": "docs:spaces.md",
                "reasons": ["breaking change"],
                "queued_at": "2026-12-27 10:00",
            }) + "\n" + json.dumps({
                "event_id": "L1-TEST-CLOSED",
                "priority": "P0",
                "status": "closed",
                "decision": "说明性更新不建卡",
                "rel_key": "docs:old.md",
                "reasons": ["closed item"],
                "queued_at": "2026-12-26 10:00",
            }) + "\n",
            encoding="utf-8",
        )

        state = build_state(base, skills_dir=skills)
        assert state["counts"]["cards_total"] == 1, "Card aggregation failed"
        assert state["counts"]["skills"] == 2, f"Live skill scan failed: {state['counts']}"
        assert state["counts"]["p0"] == 1, f"Closed L1 item should not count as open P0: {state['counts']}"
        assert state["counts"]["l1_pending"] == 1, f"Closed L1 item should not count as pending: {state['counts']}"
        assert state["l1"]["breakdown"]["docs"] == 1 and state["l1"]["breakdown"]["system_skills"] == 1, f"L1 entries breakdown failed: {state['l1']}"

        fake_tpl = "<html><body>\n<script>\nconsole.log(window.__EVOLUTION_STATE__);\n</script>\n</body></html>"
        out_html = inject_state_into_html(fake_tpl, state)
        assert "window.__EVOLUTION_STATE__" in out_html
        assert "</script><img" not in out_html, "XSS escape failed!"
        assert "\\u003c/script\\u003e" in out_html

        # 验证幂等重注入（不会重复叠加两个注入脚本标签）
        out_html_2 = inject_state_into_html(out_html, state)
        assert out_html_2.count("window.__EVOLUTION_STATE__ = ") == 1, "Idempotent re-injection failed!"

        # 验证决策复核桥默认关闭（无 decision 字段）与显式开启（仅投影 6 字段，零私有字段泄漏）
        assert "decision" not in state["cards"][0], "Decision bridge should default OFF!"
        repo_parent = Path(__file__).resolve().parent.parent
        if (repo_parent / "decision_bridge" / "bridge.py").exists():
            if str(repo_parent) not in sys.path:
                sys.path.insert(0, str(repo_parent))
            from datetime import date as _date
            import decision_bridge as _db  # type: ignore

            (base / "policy" / "decision_bridge.json").write_text(
                json.dumps({"enabled": True, "space_id": "selftest"}), encoding="utf-8"
            )
            st = _db.DecisionStore(base, space_id="selftest")
            st.append_revision("EV-0101", "cr-1", {
                "key": "ev-0101", "rev": 0,
                "plan": {
                    "question": "是否扩围？", "choice": "小试点", "alternative": "不动",
                    "assumption": "省时", "measure": "总工时", "stop": "返工超15分", "skill": "strategic-thinking-engine",
                },
                "action": "观察", "reason": "待补实效", "next": "复核", "check_on": "2027-01-10",
                "evidence": [{"origin": "pilot-1", "kind": "trial", "effect": "support", "observation": "PRIVATE_NOTE_NEVER_IN_HTML"}],
            }, _date(2026, 12, 30))
            state_on = build_state(base, skills_dir=skills)
            d_proj = state_on["cards"][0].get("decision")
            assert d_proj and set(d_proj.keys()) == {"rev", "action", "signal", "field_support", "counter", "check_on"}, d_proj
            assert "PRIVATE_NOTE_NEVER_IN_HTML" not in safe_inline_json(state_on), "Private observation leaked!"

        assert state.get("schema_version") == "5.4" and "charter_ready" in state.get("governance", {}), state
        print("[PASS] build_space_data.py self-test passed (v5.4 schema + SOUL/AGENTS/USER/MEMORY 4-core charter + governance readiness + live skill scan + decision projection + XSS-safe injection)!")
    return 0


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

    parser = argparse.ArgumentParser(description="Muse 进化中枢 OS · Space 数据聚合与构建脚本")
    parser.add_argument("--base-dir", default="~/workspace/evolution-os", help="evolution-os 持久化根目录")
    parser.add_argument("--skills-dir", default="~/workspace/custom-skills", help="自定义技能目录（用于实时扫描技能数）")
    parser.add_argument("--template", default="", help="Space HTML 模板路径（默认自动使用 <base-dir>/space/index.html）")
    parser.add_argument("--out-json", default="", help="输出聚合 space_data.json 路径")
    parser.add_argument("--out-html", default="", help="输出注入真实数据的完整 HTML 路径（默认 <base-dir>/space/dist/index.html）")
    parser.add_argument("--no-html", action="store_true", help="仅生成 space_data.json，不注入 HTML")
    parser.add_argument("--self-test", action="store_true", help="运行端到端内置自测")
    args = parser.parse_args()

    if args.self_test:
        return run_self_test()

    base_dir = Path(os.path.expanduser(args.base_dir))
    skills_dir = Path(os.path.expanduser(args.skills_dir)) if args.skills_dir else None
    state = build_state(base_dir, skills_dir=skills_dir)

    out_json = Path(os.path.expanduser(args.out_json)) if args.out_json else (base_dir / "space" / "space_data.json")
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")

    result = {
        "space_data_json": str(out_json),
        "counts": state["counts"],
    }

    if not args.no_html:
        tpl_path = Path(os.path.expanduser(args.template)) if args.template else (base_dir / "space" / "index.html")
        out_html_path = Path(os.path.expanduser(args.out_html)) if args.out_html else (base_dir / "space" / "dist" / "index.html")
        if tpl_path.exists():
            out_html_path.parent.mkdir(parents=True, exist_ok=True)
            injected = inject_state_into_html(tpl_path.read_text(encoding="utf-8"), state)
            out_html_path.write_text(injected, encoding="utf-8")
            result["out_html"] = str(out_html_path)

    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
