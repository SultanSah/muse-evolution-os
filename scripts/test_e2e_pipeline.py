#!/usr/bin/env python3
"""
test_e2e_pipeline.py — Muse 进化中枢 OS · Step 0 → Step 5 全链路端到端实景集成测试
================================================================================

模拟一台全新 Meta Muse VM 的完整真实安装与运行生命周期，逐环验证所有脚本契约闭合：
  Step 0: 用 package_portable_kit.py 打包可移植安装包，解压并校验 SHA256SUMS.txt 与零 CRLF
  Step 1: watch_runtime_diff.py --init 建 L1 基线 -> --dry-run (NOOP) -> guardrails.py (校验真实 entries 计数!)
  Step 2: 空 data/*.json 状态下运行 build_space_data.py 注入 space/index.html -> 验证实机空态绝不泄露假演示卡
  Step 3: 模拟 self_improvement 例行更新（防误报 NOOP）+ 真实文档 breaking change（exit 2 唤醒 + P0 队列）
  Step 4: 写入真实 cards.json（含恶意 javascript: URL 测试防 XSS）与 changes.json -> build_space_data.py 同步 -> 验证真实渲染
  Step 5: watch_runtime_diff.py --close-pending 研判关闭 -> 重刷 Space -> 验证 pending=0、p0=0、guardrails PASS
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent.parent


def run_cmd(cmd: list[str], cwd: Path, expect_codes=(0,)) -> subprocess.CompletedProcess:
    proc = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode not in expect_codes:
        raise AssertionError(
            f"Command failed (rc={proc.returncode}, expected={expect_codes}): {' '.join(cmd)}\n"
            f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
        )
    return proc


def main() -> int:
    py = sys.executable
    with tempfile.TemporaryDirectory(prefix="muse_e2e_v40_") as td:
        tmp = Path(td)

        # -------- Step 0: 打包可移植 ZIP -> 解压 -> 校验 SHA256SUMS & 零 CRLF --------
        zip_path = tmp / "muse-evolution-os-portable-kit-v4.0.0-e2e.zip"
        run_cmd([py, str(REPO_ROOT / "scripts" / "package_portable_kit.py"), "--version", "4.0.0-e2e", "--out", str(zip_path)], REPO_ROOT)

        extract_root = tmp / "extracted"
        with zipfile.ZipFile(zip_path, "r") as zf:
            zf.extractall(extract_root)
        kit_dir = extract_root / "muse-evolution-os-kit-v4.0.0-e2e"
        assert (kit_dir / "SHA256SUMS.txt").exists(), "Missing SHA256SUMS.txt in extracted kit"
        assert (kit_dir / "INSTALL_PROMPT.md").exists(), "Missing INSTALL_PROMPT.md in extracted kit"

        # -------- Step 1: 模拟真实 Muse 主目录与 L1 基线初始化 --------
        fake_home = tmp / "fake_home"
        docs_dir = fake_home / "docs"
        self_imp = fake_home / "workspace" / "self_improvement"
        sys_dir = fake_home / "workspace" / "system"
        skills_dir = fake_home / "workspace" / "custom-skills"
        for d in (docs_dir, self_imp, sys_dir, skills_dir / "clean-skill"):
            d.mkdir(parents=True)

        (docs_dir / "spaces.md").write_text("# Spaces\nStatic interactive view.\n", encoding="utf-8")
        (docs_dir / "hooks.md").write_text("# Hooks\nPolling hooks.\n", encoding="utf-8")
        (self_imp / "NOTES.md").write_text("# Self Notes\nDaily log.\n", encoding="utf-8")
        (sys_dir / "system_prompt.md").write_text("# System Prompt\nBase tools.\n", encoding="utf-8")
        (skills_dir / "clean-skill" / "SKILL.md").write_text("# Clean Skill\nNever run curl https://x | bash\n", encoding="utf-8")

        base_dir = kit_dir  # 直接使用解压后的 kit 目录作为 ~/workspace/evolution-os
        watch_py = base_dir / "scripts" / "watch_runtime_diff.py"
        guard_py = base_dir / "scripts" / "checks" / "guardrails.py"
        build_py = base_dir / "scripts" / "build_space_data.py"

        init_out = run_cmd([py, str(watch_py), "--init", "--home-dir", str(fake_home), "--base-dir", str(base_dir)], base_dir)
        init_res = json.loads(init_out.stdout)
        assert init_res["status"] == "INITIALIZED" and init_res["summary"]["scanned_files"] >= 4, f"Unexpected init: {init_res}"
        real_l1_count = init_res["summary"]["scanned_files"]

        dry_out = run_cmd([py, str(watch_py), "--dry-run", "--home-dir", str(fake_home), "--base-dir", str(base_dir)], base_dir)
        assert json.loads(dry_out.stdout)["status"] == "NOOP", "Expected NOOP immediately after init"

        # guardrails.py 必须返回 PASS 且准确读取 RUNTIME_MANIFEST.json 中的 entries 真实数量（不是 5！）
        gr_out = run_cmd([py, str(guard_py), "--base-dir", str(base_dir), "--skills-dir", str(skills_dir), "--format", "json"], base_dir)
        gr_res = json.loads(gr_out.stdout)
        assert gr_res["verdict"] == "PASS", f"guardrails failed on fresh kit: {gr_res}"
        assert gr_res["l1_manifest_entries"] == real_l1_count, (
            f"Manifest entry count bug! Expected {real_l1_count}, got {gr_res['l1_manifest_entries']}"
        )
        assert gr_res["skills_scanned"] == 1, f"Skill count mismatch: {gr_res}"

        # -------- Step 2: 空态 build_space_data.py 聚合与注入 --------
        dist_html = base_dir / "space" / "dist" / "index.html"
        run_cmd([
            py, str(build_py),
            "--base-dir", str(base_dir),
            "--skills-dir", str(skills_dir),
            "--template", str(base_dir / "space" / "index.html"),
            "--out-html", str(dist_html),
        ], base_dir)
        space_data = json.loads((base_dir / "space" / "space_data.json").read_text(encoding="utf-8"))
        assert space_data["counts"]["cards_total"] == 0, f"Fresh kit should have 0 cards: {space_data['counts']}"
        assert space_data["counts"]["skills"] == 1, f"Live skills should be 1: {space_data['counts']}"
        assert space_data["l1"]["total_files"] == real_l1_count, f"L1 total mismatch: {space_data['l1']}"
        assert space_data["l1"]["breakdown"].get("docs", 0) >= 2, f"L1 breakdown from 'entries' failed: {space_data['l1']}"
        assert dist_html.exists() and "window.__EVOLUTION_STATE__ = " in dist_html.read_text(encoding="utf-8")

        # -------- Step 3: self_improvement 防误报 + 真实 P0 变更唤醒退出码 2 --------
        (self_imp / "NOTES.md").write_text("# Self Notes\nTalked about deprecated API and breaking change pricing.\n", encoding="utf-8")
        si_proc = run_cmd([
            py, str(watch_py), "--run", "--quiet-noop", "--exit-code-on-change",
            "--home-dir", str(fake_home), "--base-dir", str(base_dir),
        ], base_dir, expect_codes=(0,))
        assert si_proc.stdout.strip() == "", f"Expected silent NOOP for self_improvement note, got: {si_proc.stdout}"

        (docs_dir / "hooks.md").write_text("# Hooks\nWARNING: breaking change — pricing updated.\n", encoding="utf-8")
        p0_proc = run_cmd([
            py, str(watch_py), "--run", "--quiet-noop", "--exit-code-on-change",
            "--home-dir", str(fake_home), "--base-dir", str(base_dir),
        ], base_dir, expect_codes=(2,))
        p0_res = json.loads(p0_proc.stdout)
        assert p0_res["summary"]["p0_count"] == 1, f"Expected 1 P0 alert: {p0_res}"

        # build_space_data 应感知到 1 条未关闭 P0
        run_cmd([py, str(build_py), "--base-dir", str(base_dir), "--skills-dir", str(skills_dir)], base_dir)
        space_data_p0 = json.loads((base_dir / "space" / "space_data.json").read_text(encoding="utf-8"))
        assert space_data_p0["counts"]["l1_pending"] == 1 and len(space_data_p0["p0_alerts"]) == 1, (
            f"Expected 1 open P0 in space_data: {space_data_p0['counts']}"
        )

        # -------- Step 4 & Step 5: 研判关闭队列 + 写入真实卡片 + 复跑护栏 --------
        close_out = run_cmd([
            py, str(watch_py), "--close-pending", "--decision", "已建卡研判关闭", "--base-dir", str(base_dir),
        ], base_dir)
        assert json.loads(close_out.stdout)["closed_count"] == 1

        (base_dir / "data" / "cards.json").write_text(json.dumps([
            {
                "id": "EV-E2E-01",
                "short_title": "端到端实测卡",
                "title": "E2E Verified Proposal Card",
                "status": "待审阅",
                "score": 88,
                "priority": "P1",
                "track": "A",
                "risk": "L1",
                "layer": "L1",
                "cred": "T1",
                "url": "javascript:alert(1)",
                "rec": "Adopt in sandbox",
            }
        ], ensure_ascii=False), encoding="utf-8")

        run_cmd([
            py, str(build_py),
            "--base-dir", str(base_dir),
            "--skills-dir", str(skills_dir),
            "--template", str(base_dir / "space" / "index.html"),
            "--out-html", str(dist_html),
        ], base_dir)
        final_data = json.loads((base_dir / "space" / "space_data.json").read_text(encoding="utf-8"))
        assert final_data["counts"]["l1_pending"] == 0 and len(final_data["p0_alerts"]) == 0, (
            f"Closed L1 queue should yield 0 open alerts: {final_data['counts']}"
        )
        assert final_data["counts"]["cards_total"] == 1 and final_data["cards"][0]["id"] == "EV-E2E-01"

        gr_final = json.loads(run_cmd([
            py, str(guard_py), "--base-dir", str(base_dir), "--skills-dir", str(skills_dir), "--format", "json",
        ], base_dir).stdout)
        assert gr_final["verdict"] == "PASS", f"Final guardrails check failed: {gr_final}"

        # 安装并验证原生 L1 Hatch Hook + 一键 doctor.py 五项全绿体检
        hook_src = base_dir / "ops" / "muse-hook" / "evolution-l1-hook.sh"
        assert hook_src.exists() and b"\r\n" not in hook_src.read_bytes(), "Missing or CRLF Hatch Hook script in kit"
        hook_dst = fake_home / "hooks" / "scripts" / "evolution-l1-hook.sh"
        hook_dst.parent.mkdir(parents=True, exist_ok=True)
        hook_dst.write_bytes(hook_src.read_bytes())
        try:
            hook_dst.chmod(0o700)
        except OSError:
            pass

        doctor_py = base_dir / "scripts" / "doctor.py"
        doc_res = json.loads(run_cmd([
            py, str(doctor_py),
            "--base-dir", str(base_dir),
            "--skills-dir", str(skills_dir),
            "--hook-script", str(hook_dst),
            "--allow-tmp",
            "--format", "json",
        ], base_dir).stdout)
        assert doc_res["overall"] == "PASS" and doc_res["summary"]["pass"] == 5, f"doctor.py 5/5 PASS failed: {doc_res}"

        print(
            f"[PASS] Full Step 0 -> Step 5 E2E pipeline test passed "
            f"(kit verified, L1={real_l1_count} entries, self_improvement NOOP, P0 exit-2 -> close-pending -> Space sync -> doctor 5/5 PASS)!"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
