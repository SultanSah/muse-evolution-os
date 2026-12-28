#!/usr/bin/env python3
"""
doctor.py — Muse 进化中枢 OS · 五项全景健康体检与重启自检 CLI（纯标准库、零网络）
================================================================================

借鉴多 Agent 生产运维的 `doctor` 体检范式，1 秒输出 5 项核心健康状态，
既可用于首次部署 Step 5 验收，也可用于 Meta Muse 云电脑重启/重建后的恢复核验：
  1) workspace_tree : 持久目录结构完整性（非 /tmp）
  2) l1_baseline    : RUNTIME_MANIFEST.json 真实 entries 计数 + 待研判队列 open 数量
  3) guardrails     : 调用 scripts/checks/guardrails.py 扫描自定义技能、MCP waiver 与 data/*.json
  4) space_sync     : 核验 space/space_data.json 与 space/index.html（或 space/dist/index.html）同步状态
  5) hatch_hook     : 核验 L1 Hatch Hook 脚本是否存在、无 CRLF、具备可执行位（POSIX）

典型用法：
  python3 scripts/doctor.py --base-dir ~/workspace/evolution-os --skills-dir ~/workspace/custom-skills
  python3 scripts/doctor.py --format json
  python3 scripts/doctor.py --self-test

退出码约定：
  0 — ALL PASS（或仅含非阻塞 WARN，如可选 Hook 尚未安装）
  2 — FAIL（存在阻塞级错误，如基线缺失、JSON 损坏或护栏告警）
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List


def check_workspace_tree(base_dir: Path, allow_tmp: bool = False) -> Dict[str, Any]:
    resolved = base_dir.resolve()
    raw_posix = resolved.as_posix()
    in_tmp = (not allow_tmp) and (raw_posix.startswith(("/tmp/", "/var/tmp/")) or base_dir.as_posix().startswith(("/tmp/", "/var/tmp/")))
    required_dirs = ["policy", "sources", "data", "scripts", "space"]
    missing = [d for d in required_dirs if not (base_dir / d).exists()]
    if in_tmp:
        return {"name": "workspace_tree", "status": "FAIL", "detail": f"持久根目录禁止放在 /tmp 下：{resolved}"}
    if missing:
        return {"name": "workspace_tree", "status": "FAIL", "detail": f"缺少核心子目录：{', '.join(missing)}"}
    return {"name": "workspace_tree", "status": "PASS", "detail": f"持久目录完好：{base_dir}"}


def check_l1_baseline(base_dir: Path) -> Dict[str, Any]:
    manifest = base_dir / "policy" / "RUNTIME_MANIFEST.json"
    if not manifest.exists():
        return {"name": "l1_baseline", "status": "WARN", "detail": "尚未初始化 RUNTIME_MANIFEST.json（请运行 watch_runtime_diff.py --init）"}
    try:
        data = json.loads(manifest.read_text(encoding="utf-8"))
    except Exception as exc:
        return {"name": "l1_baseline", "status": "FAIL", "detail": f"RUNTIME_MANIFEST.json JSON 损坏：{exc}"}

    entries = data.get("entries") if isinstance(data.get("entries"), dict) else data.get("files", {})
    count = len(entries) if isinstance(entries, dict) else 0

    open_pending = 0
    qpath = base_dir / "data" / "pending_l1_queue.jsonl"
    if qpath.exists():
        for ln in qpath.read_text(encoding="utf-8", errors="replace").splitlines():
            ln = ln.strip()
            if not ln:
                continue
            try:
                obj = json.loads(ln)
                if obj.get("status") != "closed" and not obj.get("decision"):
                    open_pending += 1
            except Exception:
                continue

    status = "WARN" if open_pending > 0 else "PASS"
    return {
        "name": "l1_baseline",
        "status": status,
        "detail": f"已追踪 {count} 份基线文件 · 待研判队列 open={open_pending} · 更新时间 {data.get('updated_at', 'UNKNOWN')}",
        "entries": count,
        "open_pending": open_pending,
    }


def check_guardrails(base_dir: Path, skills_dir: Path) -> Dict[str, Any]:
    guard_script = base_dir / "scripts" / "checks" / "guardrails.py"
    if not guard_script.exists():
        guard_script = Path(__file__).resolve().parent / "checks" / "guardrails.py"
    if not guard_script.exists():
        return {"name": "guardrails", "status": "FAIL", "detail": "未找到 scripts/checks/guardrails.py"}

    proc = subprocess.run(
        [sys.executable, str(guard_script), "--base-dir", str(base_dir), "--skills-dir", str(skills_dir), "--format", "json"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    try:
        rep = json.loads(proc.stdout)
    except Exception:
        return {"name": "guardrails", "status": "FAIL", "detail": f"guardrails.py 输出解析失败 (rc={proc.returncode})"}

    if proc.returncode == 0 and rep.get("verdict") == "PASS":
        return {
            "name": "guardrails",
            "status": "PASS",
            "detail": f"PASS · 实扫 {rep.get('skills_scanned', 0)} 份技能 · MCP {rep.get('mcp_servers_checked', 0)} · JSON 全部合法",
        }
    return {
        "name": "guardrails",
        "status": "FAIL",
        "detail": f"发现 {rep.get('alert_count', '?')} 条护栏告警：{'; '.join(rep.get('alerts', [])[:3])}",
        "alerts": rep.get("alerts", []),
    }


def check_space_sync(base_dir: Path) -> Dict[str, Any]:
    space_data = base_dir / "space" / "space_data.json"
    dist_html = base_dir / "space" / "dist" / "index.html"
    tpl_html = base_dir / "space" / "index.html"

    if not tpl_html.exists():
        return {"name": "space_sync", "status": "FAIL", "detail": "缺少 space/index.html 模板"}
    if not space_data.exists():
        return {"name": "space_sync", "status": "WARN", "detail": "尚未生成 space/space_data.json（请运行 build_space_data.py）"}
    try:
        sd = json.loads(space_data.read_text(encoding="utf-8"))
    except Exception as exc:
        return {"name": "space_sync", "status": "FAIL", "detail": f"space/space_data.json 损坏：{exc}"}

    if dist_html.exists():
        html_txt = dist_html.read_text(encoding="utf-8", errors="replace")
        if "window.__EVOLUTION_STATE__ = " not in html_txt:
            return {"name": "space_sync", "status": "WARN", "detail": "space/dist/index.html 尚未注入实时状态"}
        return {
            "name": "space_sync",
            "status": "PASS",
            "detail": f"已闭环同步 · cards={sd.get('counts', {}).get('cards_total', 0)} · skills={sd.get('counts', {}).get('skills', 0)} · generated_at={sd.get('generated_at', 'UNKNOWN')}",
        }
    return {
        "name": "space_sync",
        "status": "WARN",
        "detail": "已生成 space_data.json，但未生成注入版 space/dist/index.html（建议运行 build_space_data.py --template ... --out-html ...）",
    }


def check_hatch_hook(base_dir: Path, hook_script: Path) -> Dict[str, Any]:
    if not hook_script.exists():
        bundled = base_dir / "ops" / "muse-hook" / "evolution-l1-hook.sh"
        hint = f"可从 {bundled} 复制到 {hook_script}" if bundled.exists() else "详见 ops/muse-hook/README.md"
        return {"name": "hatch_hook", "status": "WARN", "detail": f"未检测到已安装的 L1 Hatch Hook（{hint}）"}
    raw = hook_script.read_bytes()
    if b"\r\n" in raw:
        return {"name": "hatch_hook", "status": "FAIL", "detail": f"{hook_script} 含 Windows CRLF 换行符，Linux Hatch 运行时会报错"}
    if os.name != "nt" and not os.access(hook_script, os.X_OK):
        return {"name": "hatch_hook", "status": "WARN", "detail": f"{hook_script} 缺少可执行权限（请执行 chmod 700）"}
    return {"name": "hatch_hook", "status": "PASS", "detail": f"L1 Hatch Hook 就绪（纯 LF）：{hook_script}"}


def run_doctor(base_dir: Path, skills_dir: Path, hook_script: Path, allow_tmp: bool = False) -> Dict[str, Any]:
    checks: List[Dict[str, Any]] = [
        check_workspace_tree(base_dir, allow_tmp=allow_tmp),
        check_l1_baseline(base_dir),
        check_guardrails(base_dir, skills_dir),
        check_space_sync(base_dir),
        check_hatch_hook(base_dir, hook_script),
    ]
    fail_cnt = sum(1 for c in checks if c["status"] == "FAIL")
    warn_cnt = sum(1 for c in checks if c["status"] == "WARN")
    overall = "FAIL" if fail_cnt else ("WARN" if warn_cnt else "PASS")
    return {
        "overall": overall,
        "summary": {"pass": len(checks) - fail_cnt - warn_cnt, "warn": warn_cnt, "fail": fail_cnt},
        "checks": checks,
    }


def render_markdown(rep: Dict[str, Any]) -> str:
    icon = {"PASS": "[PASS]", "WARN": "[WARN]", "FAIL": "[FAIL]"}
    s = rep["summary"]
    lines = [
        f"# Muse 进化中枢 OS · 五项健康体检报告 — `{rep['overall']}`",
        f"- 统计：PASS `{s['pass']}` ｜ WARN `{s['warn']}` ｜ FAIL `{s['fail']}`",
        "",
    ]
    for c in rep["checks"]:
        lines.append(f"- **{icon[c['status']]} `{c['name']}`**：{c['detail']}")
    return "\n".join(lines)


def run_self_test() -> int:
    with tempfile.TemporaryDirectory(prefix="muse_doctor_selftest_") as td:
        root = Path(td)
        base = root / "evolution-os"
        skills = root / "custom-skills"
        hook = root / "hooks" / "scripts" / "evolution-l1-hook.sh"
        for sub in ("policy", "sources", "data", "scripts", "space/dist"):
            (base / sub).mkdir(parents=True)
        (skills / "ok-skill").mkdir(parents=True)
        hook.parent.mkdir(parents=True)

        (skills / "ok-skill" / "SKILL.md").write_text("# Ok Skill\nSafe.\n", encoding="utf-8")
        (base / "policy" / "RUNTIME_MANIFEST.json").write_text(
            json.dumps({"updated_at": "2026-12-29T00:00:00+08:00", "entries": {"docs:a.md": {"category": "docs"}}}),
            encoding="utf-8",
        )
        (base / "data" / "cards.json").write_text("[]", encoding="utf-8")
        (base / "data" / "intercepts.json").write_text("[]", encoding="utf-8")
        (base / "space" / "index.html").write_text("<html></html>", encoding="utf-8")
        (base / "space" / "space_data.json").write_text(
            json.dumps({"generated_at": "2026-12-29T00:00:00+08:00", "counts": {"cards_total": 0, "skills": 1}}),
            encoding="utf-8",
        )
        (base / "space" / "dist" / "index.html").write_text(
            "<script>window.__EVOLUTION_STATE__ = {};</script>", encoding="utf-8"
        )
        hook.write_bytes(b"#!/usr/bin/env bash\necho ok\n")
        try:
            hook.chmod(0o700)
        except OSError:
            pass

        rep = run_doctor(base, skills, hook, allow_tmp=True)
        assert rep["overall"] == "PASS" and rep["summary"]["pass"] == 5, f"Expected 5/5 PASS: {rep}"

        # 验证 /tmp 持久化守卫生效
        tmp_guard = check_workspace_tree(Path("/tmp/muse-ephemeral-test"), allow_tmp=False)
        assert tmp_guard["status"] == "FAIL", f"Expected /tmp guard FAIL: {tmp_guard}"

        # 注入 CRLF 到 Hook 脚本，应立即判 FAIL
        hook.write_bytes(b"#!/usr/bin/env bash\r\necho crlf\r\n")
        rep_crlf = run_doctor(base, skills, hook, allow_tmp=True)
        assert rep_crlf["overall"] == "FAIL", f"Expected FAIL on CRLF hook: {rep_crlf}"

        print("[PASS] doctor.py self-test passed (5/5 PASS + /tmp guard + CRLF FAIL detection)!")
    return 0


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

    parser = argparse.ArgumentParser(description="Muse 进化中枢 OS · 五项健康体检与重启恢复自检")
    parser.add_argument("--base-dir", default="~/workspace/evolution-os", help="evolution-os 持久化根目录")
    parser.add_argument("--skills-dir", default="~/workspace/custom-skills", help="自定义技能目录")
    parser.add_argument("--hook-script", default="~/hooks/scripts/evolution-l1-hook.sh", help="L1 Hatch Hook 脚本路径")
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown", help="输出格式（默认 markdown）")
    parser.add_argument("--allow-tmp", action="store_true", help="允许在 /tmp 临时目录中运行体检（仅限自动化测试）")
    parser.add_argument("--self-test", action="store_true", help="运行内置自测")
    args = parser.parse_args()

    if args.self_test:
        return run_self_test()

    rep = run_doctor(
        base_dir=Path(os.path.expanduser(args.base_dir)),
        skills_dir=Path(os.path.expanduser(args.skills_dir)),
        hook_script=Path(os.path.expanduser(args.hook_script)),
        allow_tmp=args.allow_tmp,
    )
    if args.format == "json":
        print(json.dumps(rep, ensure_ascii=False, indent=2))
    else:
        print(render_markdown(rep))
    return 2 if rep["overall"] == "FAIL" else 0


if __name__ == "__main__":
    sys.exit(main())
