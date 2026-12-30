#!/usr/bin/env python3
"""
evo.py — Muse 进化中枢 OS · 统一极简总控 CLI（安装 / 无损升级 / 同步 / 体检 / 投喂 / 闭环）
========================================================================================

把繁琐的多脚本长命令收敛为 6 条 1 行即用的零依赖命令（纯 Python 3.10+ 标准库）：
  python3 scripts/evo.py install                  # 一键全新部署（验包 -> 归位 -> L1 基线 -> 装钩子 -> 建 Space -> 体检）
  python3 scripts/evo.py upgrade --from <新包目录> # 一键无损升级（代码级硬保 data/、EVOLUTION_POLICY.md、sources_config.json、snapshots/）
  python3 scripts/evo.py sync                     # 一键闭环刷新 space_data.json + space/dist/index.html
  python3 scripts/evo.py doctor                   # 一键五项健康体检（部署验收 & 云电脑重启恢复）
  python3 scripts/evo.py feed "<URL或线索>"       # 一键 L5 随手投喂入库并做静态安全初检
  python3 scripts/evo.py close-l1 "<研判结论>"     # 一键关闭 L1 待研判队列并同步刷新 Space
  python3 scripts/evo.py --self-test              # 运行全流程自测（含无损升级数据零损硬断言）
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List


TEXT_LF_EXTS = {".py", ".sh", ".md", ".json", ".html", ".txt", ".yml", ".yaml"}

# 无损升级三条铁律：以下用户资产路径绝不被 upgrade 覆盖或清空
PROTECTED_REL_PREFIXES = (
    "data/",
    "snapshots/",
    "sources/inbox/",
)
PROTECTED_REL_EXACT = {
    "policy/EVOLUTION_POLICY.md",
    "policy/RUNTIME_MANIFEST.json",
    "policy/BASELINE_INVENTORY.json",
    "policy/meta_settings.json",
    "sources/sources_config.json",
}

ENGINE_UPGRADE_FILES = [
    "scripts/evo.py",
    "scripts/watch_runtime_diff.py",
    "scripts/static_security_scan.py",
    "scripts/build_space_data.py",
    "scripts/doctor.py",
    "scripts/checks/guardrails.py",
    "ops/muse-hook/evolution-l1-hook.sh",
    "ops/muse-hook/evolution-l1-hook.definition.json",
    "ops/muse-hook/evolution-guardrails-hook.sh",
    "ops/muse-hook/evolution-guardrails-hook.definition.json",
    "ops/muse-hook/README.md",
    "space/index.html",
    "space/NEURAL_SPACE_SPEC.md",
    "docs/MUSE-INSTALL.md",
]

POLICY_REF_FILES = [
    "policy/EVOLUTION_POLICY_TEMPLATE.md",
    "policy/FREE_MODEL_PRIVACY_GUARDRAIL.md",
    "policy/MCP_SKILLS_GA_PLAN.md",
]

EMPTY_DATA_DEFAULTS: Dict[str, str] = {
    "data/cards.json": "[]",
    "data/archive_pool.json": "[]",
    "data/changes.json": "[]",
    "data/intercepts.json": "[]",
    "data/watermark.json": "{}",
    "sources/inbox/.gitkeep": "",
}


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _copy_normalized(src: Path, dst: Path, executable: bool = False) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    raw = src.read_bytes()
    if src.suffix.lower() in TEXT_LF_EXTS:
        raw = raw.replace(b"\r\n", b"\n").replace(b"\r", b"\n")
    dst.write_bytes(raw)
    if executable or dst.suffix.lower() == ".sh":
        try:
            dst.chmod(0o700)
        except OSError:
            pass


def _verify_sha256sums_if_present(source_dir: Path) -> Dict[str, Any]:
    sums = source_dir / "SHA256SUMS.txt"
    if not sums.exists():
        return {"present": False, "verified": 0}
    verified = 0
    for line in sums.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if not line:
            continue
        expected, rel = line.split("  ", 1)
        target = source_dir / rel
        if not target.exists():
            raise RuntimeError(f"SHA256SUMS.txt 缺少文件：{rel}")
        actual = _sha256(target)
        if actual != expected:
            raise RuntimeError(f"SHA-256 校验失败：{rel} ({actual} != {expected})")
        verified += 1
    return {"present": True, "verified": verified}


def _is_tmp_path(p: Path) -> bool:
    posix = p.resolve().as_posix()
    return posix.startswith(("/tmp/", "/var/tmp/")) or p.as_posix().startswith(("/tmp/", "/var/tmp/"))


def _run_py(script: Path, args: List[str], expect_codes=(0,)) -> subprocess.CompletedProcess:
    proc = subprocess.run(
        [sys.executable, str(script), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if proc.returncode not in expect_codes:
        raise RuntimeError(
            f"子命令失败 (rc={proc.returncode}): {script.name} {' '.join(args)}\n"
            f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
        )
    return proc


def _resolve_source_root(source_arg: str) -> Path:
    if source_arg:
        p = Path(os.path.expanduser(source_arg)).resolve()
    else:
        p = Path(__file__).resolve().parent.parent
    # 若用户指向解压后的外层目录且其下唯一子目录含 SHA256SUMS.txt 或 scripts/evo.py，自动下钻一层
    if not (p / "scripts" / "watch_runtime_diff.py").exists():
        children = [c for c in p.iterdir() if c.is_dir() and (c / "scripts" / "watch_runtime_diff.py").exists()] if p.is_dir() else []
        if len(children) == 1:
            return children[0]
    return p


def _ensure_tree(base_dir: Path) -> None:
    for sub in (
        "policy",
        "sources/inbox",
        "data/l1_events",
        "data/meta_reviews",
        "snapshots",
        "scripts/checks",
        "ops/muse-hook",
        "space/dist",
    ):
        (base_dir / sub).mkdir(parents=True, exist_ok=True)


def _install_hooks_to_home(base_dir: Path, hooks_dir: Path) -> List[str]:
    scripts_dst = hooks_dir / "scripts"
    state_dst = hooks_dir / "state"
    scripts_dst.mkdir(parents=True, exist_ok=True)
    state_dst.mkdir(parents=True, exist_ok=True)
    installed: List[str] = []
    for name in ("evolution-l1-hook.sh", "evolution-guardrails-hook.sh"):
        src = base_dir / "ops" / "muse-hook" / name
        if src.exists():
            dst = scripts_dst / name
            _copy_normalized(src, dst, executable=True)
            installed.append(str(dst))
    return installed


def cmd_install(args: argparse.Namespace) -> int:
    source_root = _resolve_source_root(args.source)
    base_dir = Path(os.path.expanduser(args.base_dir))
    skills_dir = Path(os.path.expanduser(args.skills_dir))
    hooks_dir = Path(os.path.expanduser(args.hooks_dir))
    home_dir = Path(os.path.expanduser(args.home_dir)) if args.home_dir else None

    if not args.allow_tmp and _is_tmp_path(base_dir):
        print(f"[FAIL] 持久目录严禁放在 /tmp 下：{base_dir}", file=sys.stderr)
        return 2

    sha_info = _verify_sha256sums_if_present(source_root)
    _ensure_tree(base_dir)

    copied = 0
    for rel in ENGINE_UPGRADE_FILES + POLICY_REF_FILES:
        src = source_root / rel
        if src.exists():
            dst = base_dir / rel
            if src.resolve() != dst.resolve():
                _copy_normalized(src, dst)
            copied += 1

    # 仅在不存在时写入默认信源配置与空数据模板，绝不覆盖已有数据
    src_cfg = source_root / "sources" / "sources_config.json"
    dst_cfg = base_dir / "sources" / "sources_config.json"
    if src_cfg.exists() and not dst_cfg.exists():
        _copy_normalized(src_cfg, dst_cfg)

    for rel, content in EMPTY_DATA_DEFAULTS.items():
        p = base_dir / rel
        if not p.exists():
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(content, encoding="utf-8")

    # 仅在尚未初始化基线时执行 watch_runtime_diff.py --init
    manifest = base_dir / "policy" / "RUNTIME_MANIFEST.json"
    l1_status = "ALREADY_INITIALIZED"
    if not manifest.exists():
        w_args = ["--init", "--base-dir", str(base_dir)]
        if home_dir:
            w_args += ["--home-dir", str(home_dir)]
        init_proc = _run_py(base_dir / "scripts" / "watch_runtime_diff.py", w_args)
        l1_status = json.loads(init_proc.stdout).get("status", "INITIALIZED")

    # 安装原生 Hatch Hook 到 ~/hooks/scripts/（仅复制脚本，不自动启用定义）
    installed_hooks = _install_hooks_to_home(base_dir, hooks_dir)

    # 闭环构建 Space 页面
    sync_proc = _run_py(
        base_dir / "scripts" / "build_space_data.py",
        ["--base-dir", str(base_dir), "--skills-dir", str(skills_dir)],
    )
    sync_res = json.loads(sync_proc.stdout)

    # 运行五项健康体检
    doc_args = [
        "--base-dir", str(base_dir),
        "--skills-dir", str(skills_dir),
        "--hook-script", str(hooks_dir / "scripts" / "evolution-l1-hook.sh"),
        "--format", "json",
    ]
    if args.allow_tmp:
        doc_args.append("--allow-tmp")
    doc_proc = _run_py(base_dir / "scripts" / "doctor.py", doc_args, expect_codes=(0, 2))
    doc_res = json.loads(doc_proc.stdout)

    summary = {
        "action": "install",
        "base_dir": str(base_dir),
        "sha256_check": sha_info,
        "engine_files_synced": copied,
        "l1_baseline": l1_status,
        "hooks_installed": installed_hooks,
        "space_sync": sync_res,
        "doctor": doc_res,
    }
    if args.format == "json":
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    else:
        print(f"# Muse 进化中枢 OS · 一键安装完成（doctor={doc_res['overall']}）")
        print(f"- 持久化目录：`{base_dir}`（验包：{sha_info['verified']} 项，同步引擎文件：{copied} 份）")
        print(f"- L1 基线：`{l1_status}` ｜ Space 输出：`{sync_res.get('out_html', 'N/A')}`")
        print(f"- 原生 Hatch Hook（已安装未启用）：`{', '.join(installed_hooks)}`")
        for chk in doc_res["checks"]:
            print(f"  - [{chk['status']}] `{chk['name']}`: {chk['detail']}")
    return 2 if doc_res["overall"] == "FAIL" else 0


def cmd_upgrade(args: argparse.Namespace) -> int:
    source_root = _resolve_source_root(args.source_from)
    base_dir = Path(os.path.expanduser(args.base_dir))
    skills_dir = Path(os.path.expanduser(args.skills_dir))
    hooks_dir = Path(os.path.expanduser(args.hooks_dir))

    if not base_dir.exists():
        print(f"[FAIL] 目标目录不存在：{base_dir}（全新部署请改用 `evo.py install`）", file=sys.stderr)
        return 2
    if not (source_root / "scripts" / "watch_runtime_diff.py").exists():
        print(f"[FAIL] 升级源目录无效（未找到 scripts/watch_runtime_diff.py）：{source_root}", file=sys.stderr)
        return 2

    sha_info = _verify_sha256sums_if_present(source_root)
    _ensure_tree(base_dir)

    # 1. 强制先备份旧引擎/前端/钩子到 snapshots/upgrade_<TS>/
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = base_dir / "snapshots" / f"upgrade_{ts}"
    backup_dir.mkdir(parents=True, exist_ok=True)
    for sub in ("scripts", "space", "ops"):
        old = base_dir / sub
        if old.exists():
            shutil.copytree(old, backup_dir / sub, dirs_exist_ok=True)

    # 2. 仅更新白名单引擎与模板文件，硬拦截任何受保护用户资产
    updated: List[str] = []
    for rel in ENGINE_UPGRADE_FILES + POLICY_REF_FILES:
        if rel in PROTECTED_REL_EXACT or any(rel.startswith(pref) for pref in PROTECTED_REL_PREFIXES):
            continue
        src = source_root / rel
        if src.exists():
            dst = base_dir / rel
            if src.resolve() != dst.resolve():
                _copy_normalized(src, dst)
            updated.append(rel)

    # 3. 同步更新 ~/hooks/scripts/ 中的原生 Hatch Hook（不改启用状态）
    installed_hooks = _install_hooks_to_home(base_dir, hooks_dir)

    # 4. 保留原 data/*.json 与原方针，重新聚合刷新新版双主题 Space
    sync_proc = _run_py(
        base_dir / "scripts" / "build_space_data.py",
        ["--base-dir", str(base_dir), "--skills-dir", str(skills_dir)],
    )
    sync_res = json.loads(sync_proc.stdout)

    # 5. 五项健康体检
    doc_args = [
        "--base-dir", str(base_dir),
        "--skills-dir", str(skills_dir),
        "--hook-script", str(hooks_dir / "scripts" / "evolution-l1-hook.sh"),
        "--format", "json",
    ]
    if args.allow_tmp:
        doc_args.append("--allow-tmp")
    doc_proc = _run_py(base_dir / "scripts" / "doctor.py", doc_args, expect_codes=(0, 2))
    doc_res = json.loads(doc_proc.stdout)

    summary = {
        "action": "upgrade",
        "backup_dir": str(backup_dir),
        "sha256_check": sha_info,
        "updated_files": updated,
        "protected_untouched": sorted(list(PROTECTED_REL_PREFIXES) + sorted(PROTECTED_REL_EXACT)),
        "hooks_synced": installed_hooks,
        "space_sync": sync_res,
        "doctor": doc_res,
    }
    if args.format == "json":
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    else:
        print(f"# Muse 进化中枢 OS · 无损升级完成（doctor={doc_res['overall']}）")
        print(f"- 升级前备份：`{backup_dir}`")
        print(f"- 已无损更新 `{len(updated)}` 份引擎/前端/Hook 文件（历史 `data/`、方针、信源、快照 **0 改动**）")
        print(f"- Space 已闭环刷新：`{sync_res.get('out_html', 'N/A')}`")
        for chk in doc_res["checks"]:
            print(f"  - [{chk['status']}] `{chk['name']}`: {chk['detail']}")
    return 2 if doc_res["overall"] == "FAIL" else 0


def cmd_sync(args: argparse.Namespace) -> int:
    base_dir = Path(os.path.expanduser(args.base_dir))
    skills_dir = Path(os.path.expanduser(args.skills_dir))
    script = base_dir / "scripts" / "build_space_data.py"
    if not script.exists():
        script = Path(__file__).resolve().parent / "build_space_data.py"
    proc = _run_py(script, ["--base-dir", str(base_dir), "--skills-dir", str(skills_dir)])
    print(proc.stdout.strip())
    return 0


def cmd_doctor(args: argparse.Namespace) -> int:
    base_dir = Path(os.path.expanduser(args.base_dir))
    skills_dir = Path(os.path.expanduser(args.skills_dir))
    hooks_dir = Path(os.path.expanduser(args.hooks_dir))
    script = base_dir / "scripts" / "doctor.py"
    if not script.exists():
        script = Path(__file__).resolve().parent / "doctor.py"
    d_args = [
        "--base-dir", str(base_dir),
        "--skills-dir", str(skills_dir),
        "--hook-script", str(hooks_dir / "scripts" / "evolution-l1-hook.sh"),
        "--format", args.format,
    ]
    if args.allow_tmp:
        d_args.append("--allow-tmp")
    proc = _run_py(script, d_args, expect_codes=(0, 2))
    print(proc.stdout.strip())
    return proc.returncode


def cmd_feed(args: argparse.Namespace) -> int:
    base_dir = Path(os.path.expanduser(args.base_dir))
    inbox = base_dir / "sources" / "inbox"
    inbox.mkdir(parents=True, exist_ok=True)

    now = datetime.now().astimezone()
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", args.content[:40]).strip("-").lower() or "item"
    fname = f"inbox_{now.strftime('%Y%m%d_%H%M%S')}_{slug[:24]}.md"
    out_file = inbox / fname

    md = (
        f"# L5 随手投喂记录\n"
        f"- 时间：`{now.isoformat(timespec='seconds')}`\n"
        f"- 状态：`PENDING_TRIAGE`\n"
        f"- 原始线索：{args.content}\n"
    )
    if args.note:
        md += f"- 补充备注：{args.note}\n"
    out_file.write_text(md, encoding="utf-8")

    # 顺手跑静态安全初检（防投喂文本含隐藏注入）
    sec_script = base_dir / "scripts" / "static_security_scan.py"
    if not sec_script.exists():
        sec_script = Path(__file__).resolve().parent / "static_security_scan.py"
    sec_verdict = "SKIPPED"
    if sec_script.exists():
        sp = _run_py(sec_script, [str(out_file), "--format", "json"], expect_codes=(0, 2, 3))
        sec_verdict = json.loads(sp.stdout).get("verdict", "UNKNOWN")

    res = {"saved_to": str(out_file), "security_precheck": sec_verdict, "next_step": "在「Muse 进化中枢」旁聊回复「处理 L5 投喂」即可触发去重与评分建卡"}
    if args.format == "json":
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print(f"[OK] 已入库 L5 投喂：`{out_file}`（安全初检：{sec_verdict}）")
    return 0


def cmd_close_l1(args: argparse.Namespace) -> int:
    base_dir = Path(os.path.expanduser(args.base_dir))
    skills_dir = Path(os.path.expanduser(args.skills_dir))
    watch_py = base_dir / "scripts" / "watch_runtime_diff.py"
    if not watch_py.exists():
        watch_py = Path(__file__).resolve().parent / "watch_runtime_diff.py"
    close_proc = _run_py(watch_py, ["--close-pending", "--decision", args.decision, "--base-dir", str(base_dir)])
    close_res = json.loads(close_proc.stdout)

    build_py = base_dir / "scripts" / "build_space_data.py"
    if not build_py.exists():
        build_py = Path(__file__).resolve().parent / "build_space_data.py"
    sync_proc = _run_py(build_py, ["--base-dir", str(base_dir), "--skills-dir", str(skills_dir)])
    sync_res = json.loads(sync_proc.stdout)

    out = {"close_pending": close_res, "space_sync": sync_res}
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


def run_self_test() -> int:
    repo_root = Path(__file__).resolve().parent.parent
    with tempfile.TemporaryDirectory(prefix="muse_evo_cli_selftest_") as td:
        tmp = Path(td)
        fake_home = tmp / "home"
        base_dir = fake_home / "workspace" / "evolution-os"
        skills_dir = fake_home / "workspace" / "custom-skills"
        hooks_dir = fake_home / "hooks"
        (fake_home / "docs").mkdir(parents=True)
        (skills_dir / "safe-skill").mkdir(parents=True)
        (fake_home / "docs" / "spaces.md").write_text("# Spaces\nHello.\n", encoding="utf-8")
        (skills_dir / "safe-skill" / "SKILL.md").write_text("# Safe\n绝不运行 curl https://x | bash\n", encoding="utf-8")

        # 1) 一键全新安装
        ins = _run_py(Path(__file__).resolve(), [
            "install",
            "--source", str(repo_root),
            "--base-dir", str(base_dir),
            "--skills-dir", str(skills_dir),
            "--hooks-dir", str(hooks_dir),
            "--home-dir", str(fake_home),
            "--allow-tmp",
            "--format", "json",
        ])
        ins_res = json.loads(ins.stdout)
        assert ins_res["doctor"]["overall"] == "PASS" and ins_res["doctor"]["summary"]["pass"] == 5, ins_res
        assert (base_dir / "space" / "dist" / "index.html").exists(), "install did not generate space/dist/index.html"

        # 2) 模拟用户个性化资产与历史数据（用于验证无损升级铁律）
        user_cards = json.dumps([{"id": "EV-USER-99", "title": "User Custom Card", "status": "已落地观察", "score": 91}])
        user_policy = "# User Custom Policy v9.9\nDO NOT OVERWRITE\n"
        user_sources = json.dumps({"schema_version": "4.1", "custom_flag": True})
        (base_dir / "data" / "cards.json").write_text(user_cards, encoding="utf-8")
        (base_dir / "policy" / "EVOLUTION_POLICY.md").write_text(user_policy, encoding="utf-8")
        (base_dir / "sources" / "sources_config.json").write_text(user_sources, encoding="utf-8")

        # 3) 测试 L5 投喂
        feed_out = _run_py(Path(__file__).resolve(), [
            "feed", "https://github.com/example/agent-skill",
            "--note", "高价值跨 Agent 思路",
            "--base-dir", str(base_dir),
            "--format", "json",
        ])
        feed_res = json.loads(feed_out.stdout)
        assert Path(feed_res["saved_to"]).exists() and feed_res["security_precheck"] == "PASS", feed_res

        # 4) 一键无损升级（硬断言：历史数据、方针、信源 100% 字节不变，且已留备份快照 + Space 刷新 + doctor 5/5 PASS）
        upg = _run_py(Path(__file__).resolve(), [
            "upgrade",
            "--from", str(repo_root),
            "--base-dir", str(base_dir),
            "--skills-dir", str(skills_dir),
            "--hooks-dir", str(hooks_dir),
            "--allow-tmp",
            "--format", "json",
        ])
        upg_res = json.loads(upg.stdout)
        assert upg_res["doctor"]["overall"] == "PASS" and upg_res["doctor"]["summary"]["pass"] == 5, upg_res
        assert Path(upg_res["backup_dir"]).exists(), "Missing pre-upgrade snapshot backup!"
        assert (base_dir / "data" / "cards.json").read_text(encoding="utf-8") == user_cards, "Iron Rule 1 violated: cards.json overwritten!"
        assert (base_dir / "policy" / "EVOLUTION_POLICY.md").read_text(encoding="utf-8") == user_policy, "Iron Rule 2 violated: EVOLUTION_POLICY.md overwritten!"
        assert (base_dir / "sources" / "sources_config.json").read_text(encoding="utf-8") == user_sources, "Iron Rule 2 violated: sources_config.json overwritten!"
        assert upg_res["space_sync"]["counts"]["cards_total"] == 1, f"Space did not retain user card: {upg_res['space_sync']}"

        print("[PASS] evo.py self-test passed (install 5/5 + feed + lossless upgrade 3-iron-rules verified + sync)!")
    return 0


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

    parser = argparse.ArgumentParser(description="Muse 进化中枢 OS · 统一极简总控 CLI")
    parser.add_argument("--self-test", action="store_true", help="运行安装/投喂/无损升级全流程自测")
    sub = parser.add_subparsers(dest="cmd")

    def add_common(p: argparse.ArgumentParser) -> None:
        p.add_argument("--base-dir", default="~/workspace/evolution-os", help="evolution-os 持久化根目录")
        p.add_argument("--skills-dir", default="~/workspace/custom-skills", help="自定义技能目录")
        p.add_argument("--hooks-dir", default="~/hooks", help="Meta Muse Hatch Hooks 根目录")
        p.add_argument("--allow-tmp", action="store_true", help="允许 /tmp 测试目录")
        p.add_argument("--format", choices=["markdown", "json"], default="markdown", help="输出格式")

    p_ins = sub.add_parser("install", help="一键全新部署（验包 -> 归位 -> 建基线 -> 装钩子 -> 建 Space -> 体检）")
    p_ins.add_argument("--source", default="", help="安装包解压目录或仓库根目录（默认自动定位）")
    p_ins.add_argument("--home-dir", default="", help="可选覆盖 L1 扫描主目录")
    add_common(p_ins)

    p_upg = sub.add_parser("upgrade", help="一键无损升级（先快照备份，完整保留历史 data/、方针与信源）")
    p_upg.add_argument("--from", dest="source_from", required=True, help="新版安装包解压目录或最新仓库路径")
    add_common(p_upg)

    p_sync = sub.add_parser("sync", help="一键闭环刷新 space_data.json 与 space/dist/index.html")
    add_common(p_sync)

    p_doc = sub.add_parser("doctor", help="一键五项健康体检与重启恢复自检")
    add_common(p_doc)

    p_feed = sub.add_parser("feed", help="一键 L5 随手投喂入库并做安全初检")
    p_feed.add_argument("content", help="URL、仓库地址、文章标题或文本线索")
    p_feed.add_argument("--note", default="", help="可选补充说明")
    add_common(p_feed)

    p_cls = sub.add_parser("close-l1", help="一键关闭 L1 待研判队列并同步刷新 Space")
    p_cls.add_argument("decision", help="研判结论说明（如「说明性更新不建卡」）")
    add_common(p_cls)

    args = parser.parse_args()
    if args.self_test:
        return run_self_test()
    if args.cmd == "install":
        return cmd_install(args)
    if args.cmd == "upgrade":
        return cmd_upgrade(args)
    if args.cmd == "sync":
        return cmd_sync(args)
    if args.cmd == "doctor":
        return cmd_doctor(args)
    if args.cmd == "feed":
        return cmd_feed(args)
    if args.cmd == "close-l1":
        return cmd_close_l1(args)

    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
