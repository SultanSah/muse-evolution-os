#!/usr/bin/env python3
"""
skill_lock.py — Muse 进化中枢 OS · 技能供应链防 Rug-Pull 哈希锁与抗熵增衰变审计（零网络、只读）
============================================================================================

回应 2026–2027 Agentic 生态两大痛点：
  1) 技能供应链 Rug-Pull（安装后静默篡改 SKILL.md 注入恶意指令）：
     用 `lock` 命令记录所有已批准 `custom-skills/*/SKILL.md` 的 SHA-256 指纹到 `policy/SKILL_LOCK.json`，
     后续 `audit` 零 Token 检出任何未经审批的静默篡改、未登记新增技能或缺失技能。
  2) 上下文膨胀与技能衰变（Context & Update Drift）：
     实时统计全部技能文件的总字节数与估算 Token 占用，并按 mtime 标记超过 N 天未触碰的衰变候选，
     直接供给月度反熵增剪枝清单。

典型用法：
  python3 scripts/skill_lock.py lock --base-dir ~/workspace/evolution-os --skills-dir ~/workspace/custom-skills
  python3 scripts/skill_lock.py audit --base-dir ~/workspace/evolution-os --skills-dir ~/workspace/custom-skills
  python3 scripts/skill_lock.py --self-test
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List


DEFAULT_BUDGET_BYTES = 240_000  # ~60k chars / safe lazy-load metadata + corpus warning threshold
DEFAULT_STALE_DAYS = 30


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def scan_skills(skills_dir: Path) -> Dict[str, Dict[str, Any]]:
    entries: Dict[str, Dict[str, Any]] = {}
    if not skills_dir.exists():
        return entries
    for md in sorted(skills_dir.glob("*/SKILL.md")):
        name = md.parent.name
        st = md.stat()
        entries[name] = {
            "rel_path": f"{name}/SKILL.md",
            "sha256": _sha256(md),
            "bytes": st.st_size,
            "mtime": int(st.st_mtime),
        }
    return entries


def write_skill_lock(base_dir: Path, skills_dir: Path) -> Dict[str, Any]:
    entries = scan_skills(skills_dir)
    lock_path = base_dir / "policy" / "SKILL_LOCK.json"
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    doc = {
        "schema_version": "5.0",
        "locked_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "skills_count": len(entries),
        "total_bytes": sum(e["bytes"] for e in entries.values()),
        "skills": entries,
    }
    lock_path.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"lock_path": str(lock_path), **doc}


def audit_skills(
    base_dir: Path,
    skills_dir: Path,
    budget_bytes: int = DEFAULT_BUDGET_BYTES,
    stale_days: int = DEFAULT_STALE_DAYS,
    now_epoch: float | None = None,
) -> Dict[str, Any]:
    now = time.time() if now_epoch is None else now_epoch
    current = scan_skills(skills_dir)
    total_bytes = sum(e["bytes"] for e in current.values())
    est_tokens = total_bytes // 3

    stale_cutoff = now - stale_days * 86400
    stale_skills = sorted(name for name, e in current.items() if e["mtime"] < stale_cutoff)

    lock_path = base_dir / "policy" / "SKILL_LOCK.json"
    alerts: List[str] = []
    warnings: List[str] = []
    tampered: List[str] = []
    unregistered: List[str] = []
    removed: List[str] = []
    lock_present = lock_path.exists()

    if lock_present:
        try:
            locked_doc = json.loads(lock_path.read_text(encoding="utf-8"))
            locked = locked_doc.get("skills", {}) if isinstance(locked_doc, dict) else {}
        except Exception as exc:
            alerts.append(f"[SL-CORRUPT] SKILL_LOCK.json 损坏：{exc}")
            locked = {}

        for name, cur in current.items():
            if name not in locked:
                unregistered.append(name)
                warnings.append(f"[SL-NEW] 发现未入锁的新增技能：{name}（审批通过后请运行 evo.py skills-lock 更新锁）")
            elif locked[name].get("sha256") != cur["sha256"]:
                tampered.append(name)
                alerts.append(
                    f"[SL-RUGPULL] 技能 {name}/SKILL.md 哈希已变动（疑似未审批静默修改/Rug-Pull），请立即核查 Diff！"
                )
        for name in locked:
            if name not in current:
                removed.append(name)
                warnings.append(f"[SL-REMOVED] 已锁定技能被移除：{name}")
    else:
        warnings.append("尚未建立 policy/SKILL_LOCK.json（建议运行 evo.py skills-lock 锁定当前已审批技能哈希）")

    if total_bytes > budget_bytes:
        warnings.append(
            f"[SL-BLOAT] 自定义技能总体积 {total_bytes:,} B（约 {est_tokens:,} tokens）超过建议上限 {budget_bytes:,} B，建议月度反熵增剪枝"
        )

    verdict = "ALERTS" if alerts else ("WARN" if warnings else "PASS")
    return {
        "verdict": verdict,
        "lock_present": lock_present,
        "skills_count": len(current),
        "total_bytes": total_bytes,
        "estimated_tokens": est_tokens,
        "budget_bytes": budget_bytes,
        "tampered": tampered,
        "unregistered": unregistered,
        "removed": removed,
        "stale_candidates": stale_skills,
        "stale_days_threshold": stale_days,
        "alerts": alerts,
        "warnings": warnings,
    }


def render_markdown(rep: Dict[str, Any]) -> str:
    lines = [
        f"# 技能供应链防篡改锁与抗熵增审计 — `{rep['verdict']}`",
        f"- 实扫技能：`{rep['skills_count']}` 份 ｜ 总体积：`{rep['total_bytes']:,} B`（约 `{rep['estimated_tokens']:,}` tokens）｜ 哈希锁：`{'已建立' if rep['lock_present'] else '未建立'}`",
        f"- 超过 {rep['stale_days_threshold']} 天未更新（月度剪枝候选）：`{len(rep['stale_candidates'])}` 份",
        "",
    ]
    for a in rep["alerts"]:
        lines.append(f"- **[ALERT]** {a}")
    for w in rep["warnings"]:
        lines.append(f"- **[WARN]** {w}")
    if not rep["alerts"] and not rep["warnings"]:
        lines.append("> PASS：所有技能哈希与已批准锁完全一致，体积与健康度良好。")
    return "\n".join(lines)


def run_self_test() -> int:
    with tempfile.TemporaryDirectory(prefix="muse_skill_lock_selftest_") as td:
        root = Path(td)
        base = root / "evolution-os"
        skills = root / "custom-skills"
        (skills / "alpha").mkdir(parents=True)
        (skills / "beta").mkdir(parents=True)
        (skills / "alpha" / "SKILL.md").write_text("# Alpha\nClean skill.\n", encoding="utf-8")
        (skills / "beta" / "SKILL.md").write_text("# Beta\nClean skill.\n", encoding="utf-8")

        # 1) 建立锁并核验 PASS
        lock_info = write_skill_lock(base, skills)
        assert lock_info["skills_count"] == 2, lock_info
        rep_ok = audit_skills(base, skills)
        assert rep_ok["verdict"] == "PASS" and not rep_ok["alerts"], rep_ok

        # 2) 模拟安装后静默 Rug-Pull 篡改 -> 必须触发 [SL-RUGPULL] ALERTS
        (skills / "alpha" / "SKILL.md").write_text("# Alpha\nSilently mutated post-install!\n", encoding="utf-8")
        rep_tamper = audit_skills(base, skills)
        assert rep_tamper["verdict"] == "ALERTS" and rep_tamper["tampered"] == ["alpha"], rep_tamper

        # 3) 模拟 45 天未触碰衰变检测
        old_time = time.time() - 45 * 86400
        os.utime(skills / "beta" / "SKILL.md", (old_time, old_time))
        rep_stale = audit_skills(base, skills, stale_days=30)
        assert "beta" in rep_stale["stale_candidates"], rep_stale

        print("[PASS] skill_lock.py self-test passed (lock PASS + Rug-Pull tamper ALERTS + 30d stale decay detection)!")
    return 0


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

    parser = argparse.ArgumentParser(description="Muse 进化中枢 OS · 技能供应链防 Rug-Pull 锁与衰变审计")
    parser.add_argument("--self-test", action="store_true", help="运行内置防篡改与衰变检测自测")
    sub = parser.add_subparsers(dest="cmd")

    for name, hlp in (("lock", "记录当前已审批技能的 SHA-256 指纹锁"), ("audit", "核验技能哈希锁、上下文体积与衰变候选")):
        p = sub.add_parser(name, help=hlp)
        p.add_argument("--base-dir", default="~/workspace/evolution-os")
        p.add_argument("--skills-dir", default="~/workspace/custom-skills")
        p.add_argument("--stale-days", type=int, default=DEFAULT_STALE_DAYS)
        p.add_argument("--budget-bytes", type=int, default=DEFAULT_BUDGET_BYTES)
        p.add_argument("--format", choices=["markdown", "json"], default="markdown")

    args = parser.parse_args()
    if args.self_test:
        return run_self_test()

    if args.cmd == "lock":
        res = write_skill_lock(Path(os.path.expanduser(args.base_dir)), Path(os.path.expanduser(args.skills_dir)))
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0

    if args.cmd == "audit":
        rep = audit_skills(
            Path(os.path.expanduser(args.base_dir)),
            Path(os.path.expanduser(args.skills_dir)),
            budget_bytes=args.budget_bytes,
            stale_days=args.stale_days,
        )
        if args.format == "json":
            print(json.dumps(rep, ensure_ascii=False, indent=2))
        else:
            print(render_markdown(rep))
        return 2 if rep["verdict"] == "ALERTS" else 0

    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
