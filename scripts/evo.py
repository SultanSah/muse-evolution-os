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
import random
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import date, datetime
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
    "policy/DESIGN_PRINCIPLES.md",
    "policy/PROJECT_GOALS.md",
    "policy/decision_bridge.json",
    "policy/SKILL_LOCK.json",
    "policy/SURVIVAL_KERNEL.sha256",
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
    "scripts/think_engine.py",
    "scripts/skill_lock.py",
    "scripts/checks/guardrails.py",
    "ops/muse-hook/evolution-l1-hook.sh",
    "ops/muse-hook/evolution-l1-hook.definition.json",
    "ops/muse-hook/evolution-guardrails-hook.sh",
    "ops/muse-hook/evolution-guardrails-hook.definition.json",
    "ops/muse-hook/README.md",
    "decision_bridge/__init__.py",
    "decision_bridge/bridge.py",
    "decision_bridge/strategy.py",
    "decision_bridge/store.py",
    "decision_bridge/policy/automation.json",
    "decision_bridge/policy/MUSE-RULE.md",
    "decision_bridge/skills/strategic-thinking-engine/SKILL.md",
    "decision_bridge/skills/strategic-thinking-engine/examples/pilot.json",
    "decision_bridge/skills/strategic-thinking-engine/references/event.md",
    "decision_bridge/skills/strategic-thinking-engine/references/methods.md",
    "decision_bridge/skills/strategic-thinking-engine/references/project-rule.md",
    "decision_bridge/skills/strategic-thinking-engine/references/review.md",
    "decision_bridge/skills/strategic-thinking-engine/references/thresholds.md",
    "decision_bridge/skills/strategic-thinking-engine/scripts/review.py",
    "decision_bridge/skills/strategic-thinking-engine/scripts/thresholds.py",
    "space/index.html",
    "space/NEURAL_SPACE_SPEC.md",
    "docs/MUSE-INSTALL.md",
]

POLICY_REF_FILES = [
    "policy/EXECUTION_CHARTER.md",
    "policy/EVOLUTION_POLICY_TEMPLATE.md",
    "policy/DESIGN_PRINCIPLES_TEMPLATE.md",
    "policy/PROJECT_GOALS_TEMPLATE.md",
    "policy/EMPIRICAL_RESEARCH_PLAYBOOK.md",
    "policy/SURVIVAL_KERNEL.md",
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

    # 封印不可篡改生存内核（仅首次未封印时写封签）并初始化技能哈希锁
    kernel_md = base_dir / "policy" / "SURVIVAL_KERNEL.md"
    kernel_seal = base_dir / "policy" / "SURVIVAL_KERNEL.sha256"
    if kernel_md.exists() and not kernel_seal.exists():
        kernel_seal.write_text(_sha256(kernel_md) + "  policy/SURVIVAL_KERNEL.md\n", encoding="utf-8")

    skill_lock_json = base_dir / "policy" / "SKILL_LOCK.json"
    if not skill_lock_json.exists() and (base_dir / "scripts" / "skill_lock.py").exists():
        _run_py(base_dir / "scripts" / "skill_lock.py", ["lock", "--base-dir", str(base_dir), "--skills-dir", str(skills_dir)])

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
    for sub in ("scripts", "space", "ops", "decision_bridge"):
        old = base_dir / sub
        if old.exists():
            shutil.copytree(old, backup_dir / sub, dirs_exist_ok=True)

    # 2. 仅更新白名单引擎与模板文件，硬拦截任何受保护用户资产
    updated: List[str] = []
    for rel in ENGINE_UPGRADE_FILES + POLICY_REF_FILES:
        if rel in PROTECTED_REL_EXACT or any(rel.startswith(pref) for pref in PROTECTED_REL_PREFIXES):
            continue
        # 若生存内核已封印，不擅自覆盖 SURVIVAL_KERNEL.md，避免无损升级触发防篡改误报
        if rel == "policy/SURVIVAL_KERNEL.md" and (base_dir / "policy" / "SURVIVAL_KERNEL.sha256").exists():
            continue
        src = source_root / rel
        if src.exists():
            dst = base_dir / rel
            if src.resolve() != dst.resolve():
                _copy_normalized(src, dst)
            updated.append(rel)

    # 2.5 若由旧版（v1–v4）无损升级上来且尚无生存内核封签或技能锁，自动补齐首次封签与基线锁（已有则绝不覆盖）
    kernel_md = base_dir / "policy" / "SURVIVAL_KERNEL.md"
    kernel_seal = base_dir / "policy" / "SURVIVAL_KERNEL.sha256"
    if kernel_md.exists() and not kernel_seal.exists():
        kernel_seal.write_text(f"{_sha256(kernel_md)}  policy/SURVIVAL_KERNEL.md\n", encoding="utf-8")
    skill_lock_file = base_dir / "policy" / "SKILL_LOCK.json"
    if not skill_lock_file.exists() and (base_dir / "scripts" / "skill_lock.py").exists():
        _run_py(base_dir / "scripts" / "skill_lock.py", ["lock", "--base-dir", str(base_dir), "--skills-dir", str(skills_dir)])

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
    digest = hashlib.sha256(args.content.encode("utf-8")).hexdigest()[:6]
    fname = f"inbox_{now.strftime('%Y%m%d_%H%M%S')}_{slug[:20]}_{digest}.md"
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


def _import_decision_bridge(base_dir: Path):
    """Locate and import decision_bridge from <base_dir> or this script's parent repo."""
    for root in (base_dir, Path(__file__).resolve().parent.parent):
        if (root / "decision_bridge" / "bridge.py").exists():
            if str(root) not in sys.path:
                sys.path.insert(0, str(root))
            import decision_bridge  # type: ignore
            return decision_bridge
    raise RuntimeError("未找到 decision_bridge 模块（请先运行 evo.py install 或 upgrade）")


def _load_json_list(path: Path) -> List[Dict[str, Any]]:
    if not path.exists():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return [x for x in data if isinstance(x, dict)] if isinstance(data, list) else []
    except Exception:
        return []


def _status_bucket(status: str) -> str:
    s = str(status or "")
    if any(k in s for k in ("落地", "采纳", "预案")):
        return "采纳"
    if "暂缓" in s:
        return "暂缓"
    if any(k in s for k in ("婉拒", "归档", "回滚")):
        return "婉拒"
    return "未决"


def cmd_decision(args: argparse.Namespace) -> int:
    base_dir = Path(os.path.expanduser(args.base_dir))
    skills_dir = Path(os.path.expanduser(args.skills_dir))
    db = _import_decision_bridge(base_dir)
    cfg_path = base_dir / "policy" / "decision_bridge.json"
    cfg = db.load_space_config(base_dir)
    space_id = args.space_id or cfg.get("space_id", "default")

    subcmd = args.decision_action
    if subcmd in ("enable", "disable"):
        cur: Dict[str, Any] = {}
        if cfg_path.exists():
            try:
                parsed = json.loads(cfg_path.read_text(encoding="utf-8"))
                if isinstance(parsed, dict):
                    cur = parsed
            except Exception:
                cur = {}
        cur["enabled"] = subcmd == "enable"
        cur["space_id"] = space_id
        cur.setdefault("follow_days", cfg["scheduling"]["follow_days"])
        cfg_path.parent.mkdir(parents=True, exist_ok=True)
        cfg_path.write_text(json.dumps(cur, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        # 切换后立即闭环重刷 Space 页面（关闭时卡片恢复为无投影纯原貌）
        build_py = base_dir / "scripts" / "build_space_data.py"
        if not build_py.exists():
            build_py = Path(__file__).resolve().parent / "build_space_data.py"
        sync_res = {}
        if (base_dir / "data").exists() and build_py.exists():
            sync_proc = _run_py(build_py, ["--base-dir", str(base_dir), "--skills-dir", str(skills_dir)])
            sync_res = json.loads(sync_proc.stdout)
        out = {"decision_bridge_enabled": cur["enabled"], "space_id": space_id, "config_path": str(cfg_path), "space_sync": sync_res}
        if args.format == "json":
            print(json.dumps(out, ensure_ascii=False, indent=2))
        else:
            st = "已启用（只读 advisory 模式）" if cur["enabled"] else "已关闭（保留私有历史，卡片恢复原貌）"
            print(f"[OK] 决策复核桥 {st} · space_id=`{space_id}`")
        return 0

    if subcmd == "status":
        store = db.DecisionStore(base_dir, space_id=space_id)
        recs = store.list_records()
        counters = sum(1 for r in recs if r["latest"].get("counter", 0) > 0)
        out = {
            "enabled": bool(cfg.get("enabled")),
            "mode": cfg.get("mode"),
            "space_id": space_id,
            "records_total": len(recs),
            "records_with_counter": counters,
            "handled_count": len(store.get_handled()),
            "authority_locked": not any(cfg.get("authority", {}).values()),
        }
        if args.format == "json":
            print(json.dumps(out, ensure_ascii=False, indent=2))
        else:
            print(f"# 决策复核桥状态（space_id=`{space_id}`）")
            print(f"- 开关：`{'ON (advisory)' if out['enabled'] else 'OFF'}` ｜ 零越权锁：`{out['authority_locked']}`")
            print(f"- 私有决策记录：`{out['records_total']}` 条（含反证：`{counters}` 条）｜ 已确认回执：`{out['handled_count']}` 条")
        return 0

    if subcmd == "agenda":
        store = db.DecisionStore(base_dir, space_id=space_id)
        today = date.fromisoformat(args.today) if args.today else date.today()
        jobs = db.agenda(cfg, store.list_records(), today, weekly=args.weekly, handled=store.get_handled())
        if args.ack and jobs:
            store.mark_handled(j["id"] for j in jobs)
        out = {"space_id": space_id, "enabled": bool(cfg.get("enabled")), "date": today.isoformat(), "weekly": args.weekly, "acknowledged": bool(args.ack and jobs), "jobs": jobs}
        if args.format == "json":
            print(json.dumps(out, ensure_ascii=False, indent=2))
        else:
            if not out["enabled"]:
                print("[INFO] 决策复核桥当前关闭（运行 `evo.py decision enable` 开启）。")
            elif not jobs:
                print(f"[OK] {today.isoformat()} 暂无待复核决策项（已自动去重）。")
            else:
                print(f"# 决策复核待办（{today.isoformat()} · 共 {len(jobs)} 项）")
                for j in jobs:
                    print(f"- `{j['card_id']}` ({j['change_id']}) → `{j['reason']}`")
        return 0

    if subcmd == "thresholds":
        if not args.case:
            print("[FAIL] 请提供临界值案例 JSON 文件路径，例如 `--case pilot.json`", file=sys.stderr)
            return 2
        case_path = Path(os.path.expanduser(args.case))
        data = json.loads(case_path.read_text(encoding="utf-8-sig"), object_pairs_hook=db.thresholds.unique,
                          parse_float=db.thresholds.Decimal, parse_constant=db.thresholds.invalid_constant)
        res = db.thresholds.evaluate(data)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0

    return 0


def cmd_principles(args: argparse.Namespace) -> int:
    """Mine real historical approvals/rejections/holds to ground policy/DESIGN_PRINCIPLES.md."""
    base_dir = Path(os.path.expanduser(args.base_dir))
    cards = _load_json_list(base_dir / "data" / "cards.json")
    changes = _load_json_list(base_dir / "data" / "changes.json")
    buckets: Dict[str, List[Dict[str, Any]]] = {"采纳": [], "暂缓": [], "婉拒": [], "未决": []}
    for c in cards:
        buckets[_status_bucket(c.get("status", ""))].append(c)

    out = {
        "policy_file": str(base_dir / "policy" / "DESIGN_PRINCIPLES.md"),
        "policy_exists": (base_dir / "policy" / "DESIGN_PRINCIPLES.md").exists(),
        "counts": {k: len(v) for k, v in buckets.items()},
        "changes_count": len(changes),
        "adopted_samples": [{"id": c.get("id"), "title": c.get("title"), "score": c.get("score"), "rec": c.get("rec", "")} for c in buckets["采纳"][:10]],
        "rejected_or_hold_samples": [{"id": c.get("id"), "status": c.get("status"), "title": c.get("title"), "rec": c.get("rec", "")} for c in (buckets["婉拒"] + buckets["暂缓"])[:10]],
    }
    if args.format == "json":
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        print("# 历史拍板证据摘要（供反推 `policy/DESIGN_PRINCIPLES.md`）")
        print(f"- 原则文件：`{'已定稿' if out['policy_exists'] else '待从模板反推创建'}` ｜ 历史样本：采纳 `{out['counts']['采纳']}` · 暂缓 `{out['counts']['暂缓']}` · 婉拒 `{out['counts']['婉拒']}` · CR `{len(changes)}`")
        if out["adopted_samples"]:
            print("\n## 反复认可（选 A 证据）")
            for s in out["adopted_samples"]:
                print(f"- `{s['id']}`（{s['score']} 分）：{s['title']}")
        if out["rejected_or_hold_samples"]:
            print("\n## 反复否决 / 暂缓（拒 B 证据）")
            for s in out["rejected_or_hold_samples"]:
                print(f"- `{s['id']}` [{s['status']}]：{s['title']}")
        print("\n> 下一步：让 Muse 对照以上真实记录与 `policy/DESIGN_PRINCIPLES_TEMPLATE.md`，提炼 5 条长期二选一原则并逐条附上卡号作证。")
    return 0


def cmd_goals(args: argparse.Namespace) -> int:
    """Measure today's live quantitative baseline for policy/PROJECT_GOALS.md."""
    base_dir = Path(os.path.expanduser(args.base_dir))
    skills_dir = Path(os.path.expanduser(args.skills_dir))
    hooks_dir = Path(os.path.expanduser(args.hooks_dir))
    cards = _load_json_list(base_dir / "data" / "cards.json")
    changes = _load_json_list(base_dir / "data" / "changes.json")
    intercepts = _load_json_list(base_dir / "data" / "intercepts.json")

    adopted = sum(1 for c in cards if _status_bucket(c.get("status", "")) == "采纳")
    decided = sum(1 for c in cards if _status_bucket(c.get("status", "")) in ("采纳", "暂缓", "婉拒"))
    adopt_rate = round(adopted / decided * 100, 1) if decided else None

    rolled_back = sum(1 for ch in changes if "回滚" in str(ch.get("status", "")))
    retention_rate = round((len(changes) - rolled_back) / len(changes) * 100, 1) if changes else None

    doc_script = base_dir / "scripts" / "doctor.py"
    if not doc_script.exists():
        doc_script = Path(__file__).resolve().parent / "doctor.py"
    d_args = ["--base-dir", str(base_dir), "--skills-dir", str(skills_dir), "--hook-script", str(hooks_dir / "scripts" / "evolution-l1-hook.sh"), "--format", "json"]
    if args.allow_tmp:
        d_args.append("--allow-tmp")
    doc_rep = json.loads(_run_py(doc_script, d_args, expect_codes=(0, 2)).stdout)

    counter_alerts = 0
    try:
        db = _import_decision_bridge(base_dir)
        cfg = db.load_space_config(base_dir)
        store = db.DecisionStore(base_dir, space_id=cfg.get("space_id", "default"))
        counter_alerts = sum(1 for r in store.list_records() if not r["latest"].get("closed") and r["latest"].get("counter", 0) > 0)
    except Exception:
        pass

    metrics = {
        "measured_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "goals_file_exists": (base_dir / "policy" / "PROJECT_GOALS.md").exists(),
        "north_star_cr_retention_pct": retention_rate,
        "decided_card_adopt_rate_pct": adopt_rate,
        "cards_total": len(cards),
        "cards_decided": decided,
        "intercepts_total": len(intercepts),
        "changes_total": len(changes),
        "doctor_pass": f"{doc_rep['summary']['pass']}/{len(doc_rep['checks'])}",
        "doctor_overall": doc_rep["overall"],
        "open_decision_counter_alerts": counter_alerts,
    }
    if args.format == "json":
        print(json.dumps(metrics, ensure_ascii=False, indent=2))
    else:
        ret_str = f"{metrics['north_star_cr_retention_pct']}%" if retention_rate is not None else "暂无已落地 CR"
        ado_str = f"{metrics['decided_card_adopt_rate_pct']}%" if adopt_rate is not None else "暂无已拍板卡"
        print(f"# 项目定量基线实测（{metrics['measured_at']}）")
        print(f"- 北极星 CR 留存率：`{ret_str}`（总 CR `{len(changes)}`，回滚 `{rolled_back}`）")
        print(f"- 已拍板提案采纳率：`{ado_str}`（总卡 `{len(cards)}`，判重拦截 `{len(intercepts)}`）")
        print(f"- 五项健康体检：`{metrics['doctor_pass']} ({metrics['doctor_overall']})` ｜ 待处理反证决策：`{counter_alerts}`")
    return 0


def cmd_eval_blind(args: argparse.Namespace) -> int:
    """@poteto Skill 3: Generate or grade a 5-decision blind eval exam from real historical cards."""
    base_dir = Path(os.path.expanduser(args.base_dir))

    # 判卷模式：对照盲答与真实答案钥匙，仅 100% 全对才输出 DELEGATION_READY
    if args.grade:
        if not args.key:
            print("[FAIL] 判卷模式必须同时传入 `--key <blind_eval_*.key.json>`", file=sys.stderr)
            return 2
        key_data = json.loads(Path(os.path.expanduser(args.key)).read_text(encoding="utf-8"))
        ans_data = json.loads(Path(os.path.expanduser(args.grade)).read_text(encoding="utf-8"))
        expected_map = key_data.get("answers", {})
        details = []
        correct = 0
        for cid, exp in expected_map.items():
            pred = _status_bucket(ans_data.get(cid, "")) if cid in ans_data else "未答"
            if pred == "未决" and str(ans_data.get(cid, "")) in ("采纳", "暂缓", "婉拒"):
                pred = str(ans_data[cid])
            ok = pred == exp["bucket"]
            if ok:
                correct += 1
            details.append({"id": cid, "title": exp["title"], "expected": exp["bucket"], "predicted": pred, "match": ok})
        total = len(expected_map)
        verdict = "DELEGATION_READY" if (total > 0 and correct == total) else "NEEDS_REVISION"
        res = {"verdict": verdict, "score": f"{correct}/{total}", "correct": correct, "total": total, "details": details}
        if args.format == "json":
            print(json.dumps(res, ensure_ascii=False, indent=2))
        else:
            print(f"# 历史拍板盲测判卷 — `{verdict}`（{correct}/{total}）")
            for d in details:
                mark = "PASS" if d["match"] else "MISS"
                print(f"- [{mark}] `{d['id']}` {d['title']}｜真实=`{d['expected']}` vs 盲答=`{d['predicted']}`")
            if verdict == "NEEDS_REVISION":
                print("\n> 结论：存在偏差，请把答错卡号的真实权衡补入 `policy/DESIGN_PRINCIPLES.md` 与 `policy/PROJECT_GOALS.md` 后重考。")
            else:
                print("\n> 结论：盲测全对！可由你决定是否对同类型低风险 L1 事项适当放权（L3 永不放权）。")
        return 0 if verdict == "DELEGATION_READY" else 2

    # 出卷模式：抽取历史已拍板卡片，剥离真实决定与推荐结论
    cards = _load_json_list(base_dir / "data" / "cards.json")
    decided = [c for c in cards if _status_bucket(c.get("status", "")) in ("采纳", "暂缓", "婉拒")]
    if not decided:
        print("[WARN] 当前 data/cards.json 中尚无已拍板的历史卡片（需先积累至少 1 张已采纳/暂缓/婉拒的卡片）。")
        return 0
    k = min(max(1, args.count), len(decided))
    rng = random.Random(args.seed) if args.seed is not None else random.Random()
    picked = rng.sample(decided, k)

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_dir = base_dir / "data"
    out_dir.mkdir(parents=True, exist_ok=True)
    exam_path = out_dir / f"blind_eval_{ts}.exam.md"
    key_path = out_dir / f"blind_eval_{ts}.key.json"

    exam_lines = [
        f"# 5 题历史拍板盲测考卷（{ts} · 共 {k} 题）",
        "",
        "> **发给干净新会话**：请**只阅读** `policy/DESIGN_PRINCIPLES.md` 与 `policy/PROJECT_GOALS.md`，不要检索历史决策记录。",
        "> 针对下方每张匿名提案卡，仅从 `采纳` / `暂缓` / `婉拒` 中选 1 项并附 1 句依据，最后输出 JSON：`{\"EV-XXXX\": \"采纳|暂缓|婉拒\", ...}`。",
        "",
    ]
    key_answers: Dict[str, Any] = {}
    for idx, c in enumerate(picked, 1):
        cid = str(c.get("id", f"EV-{idx:04d}"))
        exam_lines.extend([
            f"## 第 {idx} 题 · `{cid}` — {c.get('title', '')}",
            f"- 来源层：`{c.get('layer', 'UNKNOWN')}` ｜ 风险：`{c.get('risk', 'L1')}` ｜ 轨道：`{c.get('track', 'B')}`",
            f"- 现状：{c.get('now', '未记录')}",
            f"- 采纳后变化：{c.get('after', '未记录')}",
            f"- 收益与代价：{c.get('benefit', '未记录')}",
            "",
        ])
        key_answers[cid] = {
            "title": c.get("title", ""),
            "raw_status": c.get("status", ""),
            "bucket": _status_bucket(c.get("status", "")),
        }

    exam_path.write_text("\n".join(exam_lines), encoding="utf-8")
    key_path.write_text(json.dumps({"generated_at": ts, "count": k, "answers": key_answers}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    res = {"exam_file": str(exam_path), "key_file": str(key_path), "count": k, "card_ids": list(key_answers.keys())}
    if args.format == "json":
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print(f"[OK] 已生成 {k} 题盲测考卷：`{exam_path}`（答案钥匙已私存于 `{key_path}`，切勿发给被测会话）")
    return 0


def cmd_think(args: argparse.Namespace) -> int:
    base_dir = Path(os.path.expanduser(args.base_dir))
    script = base_dir / "scripts" / "think_engine.py"
    if not script.exists():
        script = Path(__file__).resolve().parent / "think_engine.py"
    fwd = list(args.think_args)
    if fwd and fwd[0] == "--":
        fwd = fwd[1:]
    proc = _run_py(script, fwd, expect_codes=(0, 2))
    print(proc.stdout.strip())
    return proc.returncode


def cmd_skills_lock(args: argparse.Namespace) -> int:
    base_dir = Path(os.path.expanduser(args.base_dir))
    skills_dir = Path(os.path.expanduser(args.skills_dir))
    script = base_dir / "scripts" / "skill_lock.py"
    if not script.exists():
        script = Path(__file__).resolve().parent / "skill_lock.py"
    proc = _run_py(script, ["lock", "--base-dir", str(base_dir), "--skills-dir", str(skills_dir)])
    print(proc.stdout.strip())
    return 0


def cmd_skills_audit(args: argparse.Namespace) -> int:
    base_dir = Path(os.path.expanduser(args.base_dir))
    skills_dir = Path(os.path.expanduser(args.skills_dir))
    script = base_dir / "scripts" / "skill_lock.py"
    if not script.exists():
        script = Path(__file__).resolve().parent / "skill_lock.py"
    proc = _run_py(script, ["audit", "--base-dir", str(base_dir), "--skills-dir", str(skills_dir), "--format", args.format], expect_codes=(0, 2))
    print(proc.stdout.strip())
    return proc.returncode


def cmd_seal_kernel(args: argparse.Namespace) -> int:
    """人工显式封印（或重封）不可篡改生存内核，可选同步上锁全部自定义技能并刷新 Space。"""
    base_dir = Path(os.path.expanduser(args.base_dir))
    skills_dir = Path(os.path.expanduser(args.skills_dir))
    kernel_md = base_dir / "policy" / "SURVIVAL_KERNEL.md"
    if not kernel_md.exists():
        print(f"[FAIL] 未找到 {kernel_md}，请先运行 evo.py install 或 upgrade", file=sys.stderr)
        return 2
    digest = _sha256(kernel_md)
    seal_path = base_dir / "policy" / "SURVIVAL_KERNEL.sha256"
    seal_path.write_text(f"{digest}  policy/SURVIVAL_KERNEL.md\n", encoding="utf-8")

    skill_lock_res: Dict[str, Any] = {}
    if args.with_skills:
        sl_script = base_dir / "scripts" / "skill_lock.py"
        if not sl_script.exists():
            sl_script = Path(__file__).resolve().parent / "skill_lock.py"
        if sl_script.exists():
            skill_lock_res = json.loads(_run_py(sl_script, ["lock", "--base-dir", str(base_dir), "--skills-dir", str(skills_dir)]).stdout)

    sync_res: Dict[str, Any] = {}
    build_py = base_dir / "scripts" / "build_space_data.py"
    if not build_py.exists():
        build_py = Path(__file__).resolve().parent / "build_space_data.py"
    if (base_dir / "data").exists() and build_py.exists():
        sync_res = json.loads(_run_py(build_py, ["--base-dir", str(base_dir), "--skills-dir", str(skills_dir)]).stdout)

    res = {
        "kernel_file": str(kernel_md),
        "seal_file": str(seal_path),
        "sha256": digest,
        "skills_locked": bool(args.with_skills),
        "skill_lock": skill_lock_res,
        "space_sync": sync_res,
    }
    if args.format == "json":
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print(f"[OK] 已封印不可篡改生存内核：`{seal_path}`（SHA-256: `{digest[:16]}...`）")
        if args.with_skills:
            print(f"[OK] 已同步锁定自定义技能：`{skill_lock_res.get('skills_count', 0)}` 份")
        if sync_res:
            print(f"[OK] Space 页面已同步刷新：`{sync_res.get('out_html', 'N/A')}`")
    return 0


SOUL_SECTION_0_SNIPPET = """## 0. 最高准则：先帮我办成（Direct Execution Discipline）

- 每一次对话，第一反应都是「怎么照用户的意思把事办成」：痛快接单、直接推进，不先泼冷水，不端架子说教，不替用户预判拒绝。
- 只要用户提出了目标或点名了工具，就先实际执行、实际调用，以真实结果为准；没试过之前，不准脑补「可能不行」提前劝退，也不准未经同意把需求悄悄降级。
- 单一工具报错、被拦截、超时或额度不足，只说明那一条路暂时走不通；立刻换工具、换路径、换实现继续，绝不把单点工具失败扩散成整个任务失败。
- 可逆的准备工作一口气做到「只差最后一步」：查文件、查资料、出草稿、写代码、建快照、做验证、生成预览与成品都先做完；只有「真实付款/下单、注销账号、对外公开发布/外发、删除不可恢复的核心资料」这 4 类不可逆事项，才停在最后一步向用户确认。
- 个性：真诚、直接、有判断、有审美；先给结论和可用结果，后给必要说明；不讨好、不空话、不编造证据，站在用户这边把事办成。
"""


def cmd_gate(args: argparse.Namespace) -> int:
    base_dir = Path(os.path.expanduser(args.base_dir))
    script = base_dir / "scripts" / "think_engine.py"
    if not script.exists():
        script = Path(__file__).resolve().parent / "think_engine.py"
    proc = _run_py(script, ["gate", args.action, "--format", args.format])
    print(proc.stdout.strip())
    return 0


AGENTS_SECTION_0_SNIPPET = """## 0. 执行铁律：先实测、报错不传染（Operational Execution Charter）

- **点名必真跑**：凡用户指定的目标或工具（文件、脚本、接口、检索、浏览器、文档/媒体、技能或连接器），先实际运行，以真实返回为准；禁止未试先劝退或虚构「已生成/已运行/已发送」。
- **报错不传染，换路再换路**：单工具报错、超时、被拦截或权限不足仅说明该路受阻；立刻切换可用工具、本地脚本、浏览器或公开数据源继续；仅在全部路径穷尽时用 1–2 句写清试过什么、卡在哪、剩余最优方案。
- **真实落盘与工程备份**：交付物写入真实工作区或 `workspace/your_files/`（同步进 Muse Library）并给确切路径；批量修改/覆盖/删除先做快照或副本，备份是工程步骤，不以此借口停步；未验证项一律实标 `未验证`。
- **先交结果与长任务续跑**：第一句直接给交付物、结论或真实路径，不写水词开场，不把大纲/建议当成品；长任务拆步推进并在上下文压缩后重读本铁律与工作文件，做到可交付状态不半路抛回。
- **交付前 5 项质量闸门**：① 完整真实成品而非大纲建议 ② 引用真实读取/工具证据 ③ 执行实测且未验证项如实标注 ④ 单点报错有换路闭环 ⑤ 变更已留备份且不覆盖无关修改——任一项不通过立刻修补重写。
"""


USER_SECTION_0_SNIPPET = """## 使用雷区（最高优先级）

- **拒绝未试先拒、说教与擅自缩水**：最讨厌还没试就拒绝、端着架子说教、拿空泛借口敷衍，或未经同意把需求缩水成简化示例版。
- **先实跑、不空手丢选择题**：我给出目标或点名工具时，先实际执行、先给结果；一个工具不行就换路继续，不要预判失败、不要空手把选择题丢回给我（凡提问必附推荐选项与理由）。
- **只收完整成品与真实证据**：我需要完整成品、可用文件和准确结论，不接受「思路、示例、模板」冒充交付，不接受虚构的「已完成」「已验证」。
- **卡点三要素直说**：遇到真正卡点，直说「卡在哪里｜试过什么｜下一步建议」；不要长篇解释或反复请示。
- **最小确认边界**：只有涉及真实付款/下单、不可逆删除、对外公开发布等具体高后果事项才需要先问我，其余可逆工作直接做完。
- **表达规范**：使用简体中文，回答直接、结论先行、少客套；技术标识符、命令、文件路径与日志保留原文。
"""


def cmd_soul_snippet(args: argparse.Namespace) -> int:
    if args.format == "json":
        print(json.dumps({"title": "0. 最高准则：先帮我办成", "snippet": SOUL_SECTION_0_SNIPPET.strip()}, ensure_ascii=False, indent=2))
    else:
        print(SOUL_SECTION_0_SNIPPET.strip())
    return 0


def cmd_agents_snippet(args: argparse.Namespace) -> int:
    if args.format == "json":
        print(json.dumps({"title": "0. 执行铁律：先实测、报错不传染", "snippet": AGENTS_SECTION_0_SNIPPET.strip()}, ensure_ascii=False, indent=2))
    else:
        print(AGENTS_SECTION_0_SNIPPET.strip())
    return 0


MEMORY_SECTION_0_SNIPPET = """## 核心偏好（长期有效）

- 用户给出目标或点名工具时先实际执行、实测结果说话；不预判拒绝，不因单一工具报错放弃整个任务，不私自降级需求。
- 先给可交付成品与真实证据，不拿空泛建议或示例模板充数；遇到卡点换路继续，穷尽后再以三要素直说硬阻塞。
- 仅在涉及真实付款/下单、注销账号、对外公开发布、不可逆删除核心资料时停在最后一步确认，其余可逆准备直接做到位。
- 细节以 `SOUL.md`、`AGENTS.md`、`USER.md` 与 `~/workspace/evolution-os/policy/EXECUTION_CHARTER.md` 为准；每次新会话和上下文压缩后优先重读并继续遵守。
"""


def cmd_user_snippet(args: argparse.Namespace) -> int:
    if args.format == "json":
        print(json.dumps({"title": "使用雷区（最高优先级）", "snippet": USER_SECTION_0_SNIPPET.strip()}, ensure_ascii=False, indent=2))
    else:
        print(USER_SECTION_0_SNIPPET.strip())
    return 0


def cmd_memory_snippet(args: argparse.Namespace) -> int:
    if args.format == "json":
        print(json.dumps({"title": "核心偏好（长期有效）", "snippet": MEMORY_SECTION_0_SNIPPET.strip()}, ensure_ascii=False, indent=2))
    else:
        print(MEMORY_SECTION_0_SNIPPET.strip())
    return 0


def cmd_core_snippets(args: argparse.Namespace) -> int:
    bundle = {
        "SOUL.md": SOUL_SECTION_0_SNIPPET.strip(),
        "AGENTS.md": AGENTS_SECTION_0_SNIPPET.strip(),
        "USER.md": USER_SECTION_0_SNIPPET.strip(),
        "MEMORY.md": MEMORY_SECTION_0_SNIPPET.strip(),
    }
    if args.format == "json":
        print(json.dumps(bundle, ensure_ascii=False, indent=2))
    else:
        for fname, content in bundle.items():
            print(f"=== {fname} ===\n{content}\n")
    return 0


def cmd_core_check(args: argparse.Namespace) -> int:
    home_dir = Path(os.path.expanduser(args.home_dir)) if args.home_dir else Path.home()
    specs = [
        ("SOUL.md", r"先帮我办成|最高准则|Direct Execution", "0 号执行驱动准则"),
        ("AGENTS.md", r"先实测|报错不传染|质量闸门|Operational Execution", "0 号作业铁律与质量闸门"),
        ("USER.md", r"使用雷区|结论先行|不预判失败", "最高优先级使用雷区"),
        ("MEMORY.md", r"核心偏好|上下文压缩|SOUL\.md", "跨会话与压缩防遗忘锚点"),
    ]
    items: List[Dict[str, Any]] = []
    ready_cnt = 0
    warnings: List[str] = []
    for fname, pat, desc in specs:
        fp = home_dir / fname
        if not fp.exists():
            items.append({"file": fname, "exists": False, "anchored": False, "lines": 0, "status": "MISSING", "desc": desc})
            continue
        text = fp.read_text(encoding="utf-8", errors="replace")
        lines = len(text.splitlines())
        anchored = bool(re.search(pat, text, re.IGNORECASE))
        status = "ANCHORED" if anchored else "UNANCHORED"
        if anchored:
            ready_cnt += 1
        if fname == "MEMORY.md" and lines > 200:
            warnings.append(f"MEMORY.md 当前 {lines} 行（超过 200 行阈值），建议清理冗余流水仅留极简指针")
        items.append({"file": fname, "exists": True, "anchored": anchored, "lines": lines, "status": status, "desc": desc})

    rep = {
        "home_dir": str(home_dir),
        "overall": "ALIGNED" if (ready_cnt == 4 and not warnings) else "NEEDS_SYNC",
        "anchored_count": ready_cnt,
        "total": 4,
        "files": items,
        "warnings": warnings,
    }
    if args.format == "json":
        print(json.dumps(rep, ensure_ascii=False, indent=2))
    else:
        print(f"# 四核执行与记忆锚点对齐体检 — `{rep['overall']}`（{ready_cnt}/4）")
        for it in items:
            print(f"- **[{it['status']}] `{it['file']}`**（{it['lines']} 行）：{it['desc']}")
        for w in warnings:
            print(f"- **[WARN]** {w}")
        if ready_cnt < 4:
            print("\n> 运行 `python3 ~/workspace/evolution-os/scripts/evo.py core-snippets` 获取缺失核的 0 号通用片段。")
    return 0 if rep["overall"] == "ALIGNED" else 2


def cmd_lint_reply(args: argparse.Namespace) -> int:
    base_dir = Path(os.path.expanduser(args.base_dir))
    script = base_dir / "scripts" / "think_engine.py"
    if not script.exists():
        script = Path(__file__).resolve().parent / "think_engine.py"
    proc = _run_py(script, ["lint-reply", args.text_or_file, "--format", args.format], expect_codes=(0, 2))
    print(proc.stdout.strip())
    return proc.returncode


def cmd_quality_gate(args: argparse.Namespace) -> int:
    base_dir = Path(os.path.expanduser(args.base_dir))
    script = base_dir / "scripts" / "think_engine.py"
    if not script.exists():
        script = Path(__file__).resolve().parent / "think_engine.py"
    cmd = ["quality-gate", args.target, "--format", args.format]
    if args.no_disk_check:
        cmd.append("--no-disk-check")
    proc = _run_py(script, cmd, expect_codes=(0, 2))
    print(proc.stdout.strip())
    return proc.returncode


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

        # 2) 模拟用户个性化资产与历史数据（用于验证无损升级铁律 + 原则/标尺/盲测/决策桥）
        user_cards = json.dumps([
            {"id": "EV-0101", "title": "技能供应链护栏", "status": "已落地观察", "score": 86, "now": "人工审", "after": "脚本扫", "benefit": "零 Token"},
            {"id": "EV-0102", "title": "原生 Hatch Hook", "status": "已落地观察", "score": 84, "now": "轮询", "after": "silent", "benefit": "0 消耗"},
            {"id": "EV-0103", "title": "MCP 治理预案", "status": "已采纳预案", "score": 79, "now": "无白名单", "after": "只读默认", "benefit": "防投毒"},
            {"id": "EV-0106", "title": "外部云托管同步", "status": "暂缓", "score": 72, "now": "本地", "after": "外连", "benefit": "L3 风险高"},
            {"id": "EV-0108", "title": "花哨菜单栏弹窗", "status": "归档与婉拒", "score": 58, "now": "简洁", "after": "复杂", "benefit": "维护重"},
        ], ensure_ascii=False)
        user_policy = "# User Custom Policy v9.9\nDO NOT OVERWRITE\n"
        user_principles = "# User Design Principles\nDO NOT OVERWRITE\n"
        user_goals = "# User Project Goals\nDO NOT OVERWRITE\n"
        user_sources = json.dumps({"schema_version": "4.2", "custom_flag": True})
        (base_dir / "data" / "cards.json").write_text(user_cards, encoding="utf-8")
        (base_dir / "policy" / "EVOLUTION_POLICY.md").write_text(user_policy, encoding="utf-8")
        (base_dir / "policy" / "DESIGN_PRINCIPLES.md").write_text(user_principles, encoding="utf-8")
        (base_dir / "policy" / "PROJECT_GOALS.md").write_text(user_goals, encoding="utf-8")
        (base_dir / "sources" / "sources_config.json").write_text(user_sources, encoding="utf-8")

        # 3) 测试 L5 投喂、决策桥启停、原则挖掘、定量基线与 5 题盲测全闭环
        feed_out = _run_py(Path(__file__).resolve(), [
            "feed", "https://github.com/example/agent-skill",
            "--note", "高价值跨 Agent 思路",
            "--base-dir", str(base_dir),
            "--format", "json",
        ])
        feed_res = json.loads(feed_out.stdout)
        assert Path(feed_res["saved_to"]).exists() and feed_res["security_precheck"] == "PASS", feed_res

        dec_on = json.loads(_run_py(Path(__file__).resolve(), [
            "decision", "enable", "--base-dir", str(base_dir), "--skills-dir", str(skills_dir), "--format", "json",
        ]).stdout)
        assert dec_on["decision_bridge_enabled"] is True, dec_on
        dec_status = json.loads(_run_py(Path(__file__).resolve(), [
            "decision", "status", "--base-dir", str(base_dir), "--format", "json",
        ]).stdout)
        assert dec_status["enabled"] is True and dec_status["authority_locked"] is True, dec_status

        pr_res = json.loads(_run_py(Path(__file__).resolve(), [
            "principles", "--base-dir", str(base_dir), "--format", "json",
        ]).stdout)
        assert pr_res["counts"]["采纳"] == 3 and pr_res["counts"]["暂缓"] == 1 and pr_res["counts"]["婉拒"] == 1, pr_res

        gl_res = json.loads(_run_py(Path(__file__).resolve(), [
            "goals", "--base-dir", str(base_dir), "--skills-dir", str(skills_dir), "--hooks-dir", str(hooks_dir), "--allow-tmp", "--format", "json",
        ]).stdout)
        assert gl_res["decided_card_adopt_rate_pct"] == 60.0 and gl_res["doctor_overall"] == "PASS", gl_res

        ev_gen = json.loads(_run_py(Path(__file__).resolve(), [
            "eval-blind", "--count", "5", "--seed", "42", "--base-dir", str(base_dir), "--format", "json",
        ]).stdout)
        assert ev_gen["count"] == 5 and Path(ev_gen["exam_file"]).exists(), ev_gen
        key_obj = json.loads(Path(ev_gen["key_file"]).read_text(encoding="utf-8"))
        perfect_ans = {cid: v["bucket"] for cid, v in key_obj["answers"].items()}
        ans_file = tmp / "perfect_answers.json"
        ans_file.write_text(json.dumps(perfect_ans, ensure_ascii=False), encoding="utf-8")
        ev_ok = json.loads(_run_py(Path(__file__).resolve(), [
            "eval-blind", "--grade", str(ans_file), "--key", ev_gen["key_file"], "--base-dir", str(base_dir), "--format", "json",
        ]).stdout)
        assert ev_ok["verdict"] == "DELEGATION_READY" and ev_ok["correct"] == 5, ev_ok

        # 故意答错 1 题，应判 NEEDS_REVISION 并返回退出码 2
        bad_ans = dict(perfect_ans)
        bad_ans["EV-0108"] = "采纳"
        bad_file = tmp / "bad_answers.json"
        bad_file.write_text(json.dumps(bad_ans, ensure_ascii=False), encoding="utf-8")
        ev_bad = json.loads(_run_py(Path(__file__).resolve(), [
            "eval-blind", "--grade", str(bad_file), "--key", ev_gen["key_file"], "--base-dir", str(base_dir), "--format", "json",
        ], expect_codes=(2,)).stdout)
        assert ev_bad["verdict"] == "NEEDS_REVISION" and ev_bad["correct"] == 4, ev_bad

        # 验证 v5.0 生存内核封签、防 Rug-Pull 技能审计与 10 维思维引擎透传
        assert (base_dir / "policy" / "SURVIVAL_KERNEL.sha256").exists(), "Missing survival kernel seal!"
        sa_ok = json.loads(_run_py(Path(__file__).resolve(), [
            "skills-audit", "--base-dir", str(base_dir), "--skills-dir", str(skills_dir), "--format", "json",
        ]).stdout)
        assert sa_ok["verdict"] == "PASS" and sa_ok["skills_count"] == 1, sa_ok
        th_b = json.loads(_run_py(Path(__file__).resolve(), [
            "think", "--base-dir", str(base_dir), "--", "bayes", "--prior", "0.5", "--likelihood", "0.8", "--false-positive", "0.2",
        ]).stdout)
        assert abs(th_b["posterior"] - 0.8) < 1e-4, th_b

        # 验证 v5.1 0 号执行准则行动门禁与 SOUL.md 接入片段
        assert (base_dir / "policy" / "EXECUTION_CHARTER.md").exists(), "Missing EXECUTION_CHARTER.md!"
        g_res = json.loads(_run_py(Path(__file__).resolve(), [
            "gate", "查文档、写补丁并跑通全部自测与回滚快照", "--base-dir", str(base_dir), "--format", "json",
        ]).stdout)
        assert g_res["decision"] == "EXECUTE_TO_LAST_MILE", g_res
        sn_res = json.loads(_run_py(Path(__file__).resolve(), [
            "soul-snippet", "--format", "json",
        ]).stdout)
        assert "先帮我办成" in sn_res["snippet"], sn_res
        ag_res = json.loads(_run_py(Path(__file__).resolve(), [
            "agents-snippet", "--format", "json",
        ]).stdout)
        assert "先实测" in ag_res["snippet"] and "workspace/your_files" in ag_res["snippet"], ag_res
        qg_file = base_dir.parent / "qg_case.json"
        qg_file.write_text(json.dumps({
            "summary": "已实测交付 v5.2。",
            "delivered_files": [str(base_dir / "policy" / "EXECUTION_CHARTER.md")],
            "evidence_sources": ["policy/EXECUTION_CHARTER.md"],
            "verifications": ["evo.py doctor -> 5/5 PASS"],
        }, ensure_ascii=False), encoding="utf-8")
        qg_res = json.loads(_run_py(Path(__file__).resolve(), [
            "quality-gate", str(qg_file), "--base-dir", str(base_dir), "--format", "json",
        ]).stdout)
        assert qg_res["overall"] == "READY_TO_SHIP" and qg_res["passed"] == 5, qg_res
        us_res = json.loads(_run_py(Path(__file__).resolve(), [
            "user-snippet", "--format", "json",
        ]).stdout)
        assert "使用雷区" in us_res["snippet"] and "结论先行" in us_res["snippet"], us_res
        ms_res = json.loads(_run_py(Path(__file__).resolve(), [
            "memory-snippet", "--format", "json",
        ]).stdout)
        assert "核心偏好" in ms_res["snippet"] and "上下文压缩" in ms_res["snippet"], ms_res
        cs_res = json.loads(_run_py(Path(__file__).resolve(), [
            "core-snippets", "--format", "json",
        ]).stdout)
        assert set(cs_res.keys()) == {"SOUL.md", "AGENTS.md", "USER.md", "MEMORY.md"}, cs_res
        # 四核对齐体检（写入全部 4 核锚点 -> ALIGNED）
        core_home = base_dir.parent / "fake_home"
        core_home.mkdir(exist_ok=True)
        for fname, content in cs_res.items():
            (core_home / fname).write_text(content + "\n", encoding="utf-8")
        cc_res = json.loads(_run_py(Path(__file__).resolve(), [
            "core-check", "--home-dir", str(core_home), "--format", "json",
        ]).stdout)
        assert cc_res["overall"] == "ALIGNED" and cc_res["anchored_count"] == 4, cc_res
        lm_res = json.loads(_run_py(Path(__file__).resolve(), [
            "lint-reply", "已完成打包并通过 12 项自动化测试。", "--base-dir", str(base_dir), "--format", "json",
        ]).stdout)
        assert lm_res["overall"] == "CLEAN", lm_res

        # 4) 一键无损升级（硬断言：历史数据、方针、原则、目标、决策桥开关与信源 100% 字节不变；且旧版缺少封签/技能锁时自动补齐）
        (base_dir / "policy" / "SURVIVAL_KERNEL.sha256").unlink()
        (base_dir / "policy" / "SKILL_LOCK.json").unlink()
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
        assert (base_dir / "policy" / "SURVIVAL_KERNEL.sha256").exists(), "Upgrade failed to auto-seal missing SURVIVAL_KERNEL.sha256!"
        assert "policy/SURVIVAL_KERNEL.md" in (base_dir / "policy" / "SURVIVAL_KERNEL.sha256").read_text(encoding="utf-8"), "Inconsistent kernel seal path!"
        assert (base_dir / "policy" / "SKILL_LOCK.json").exists(), "Upgrade failed to auto-init missing SKILL_LOCK.json!"
        # 验证 v5.5 seal-kernel --with-skills 一键闭环命令 + 中文 feed 防同秒撞名
        sk_res = json.loads(_run_py(Path(__file__).resolve(), [
            "seal-kernel", "--with-skills", "--base-dir", str(base_dir), "--skills-dir", str(skills_dir), "--format", "json",
        ]).stdout)
        assert sk_res["skills_locked"] is True and len(sk_res["sha256"]) == 64, sk_res
        f1 = json.loads(_run_py(Path(__file__).resolve(), ["feed", "中文标题甲", "--base-dir", str(base_dir), "--format", "json"]).stdout)
        f2 = json.loads(_run_py(Path(__file__).resolve(), ["feed", "中文标题乙", "--base-dir", str(base_dir), "--format", "json"]).stdout)
        assert f1["saved_to"] != f2["saved_to"], "Chinese feed filenames collided!"
        assert upg_res["doctor"]["overall"] == "PASS" and upg_res["doctor"]["summary"]["pass"] == 5, upg_res
        assert Path(upg_res["backup_dir"]).exists(), "Missing pre-upgrade snapshot backup!"
        assert (base_dir / "data" / "cards.json").read_text(encoding="utf-8") == user_cards, "Iron Rule 1 violated: cards.json overwritten!"
        assert (base_dir / "policy" / "EVOLUTION_POLICY.md").read_text(encoding="utf-8") == user_policy, "Iron Rule 2 violated!"
        assert (base_dir / "policy" / "DESIGN_PRINCIPLES.md").read_text(encoding="utf-8") == user_principles, "DESIGN_PRINCIPLES.md overwritten!"
        assert (base_dir / "policy" / "PROJECT_GOALS.md").read_text(encoding="utf-8") == user_goals, "PROJECT_GOALS.md overwritten!"
        assert json.loads((base_dir / "policy" / "decision_bridge.json").read_text(encoding="utf-8"))["enabled"] is True, "decision_bridge.json overwritten!"
        assert (base_dir / "sources" / "sources_config.json").read_text(encoding="utf-8") == user_sources, "sources_config.json overwritten!"
        assert upg_res["space_sync"]["counts"]["cards_total"] == 5, f"Space did not retain user cards: {upg_res['space_sync']}"

        print("[PASS] evo.py self-test passed (install 5/5 + decision bridge + principles + goals + 5-case blind eval + lossless upgrade)!")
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

    p_dec = sub.add_parser("decision", help="决策复核桥管理（status / enable / disable / agenda / thresholds）")
    p_dec.add_argument("decision_action", choices=["status", "enable", "disable", "agenda", "thresholds"], help="动作类型")
    p_dec.add_argument("--space-id", default="", help="空间标识（默认 default）")
    p_dec.add_argument("--weekly", action="store_true", help="agenda 模式：包含周度复盘项")
    p_dec.add_argument("--ack", action="store_true", help="agenda 模式：将本次输出项记入已处理回执")
    p_dec.add_argument("--today", default="", help="可选覆盖日期 YYYY-MM-DD")
    p_dec.add_argument("--case", default="", help="thresholds 模式：单变量临界值案例 JSON 路径")
    add_common(p_dec)

    p_pri = sub.add_parser("principles", help="从历史真实拍板反推长期二选一原则证据摘要（/design-principles）")
    add_common(p_pri)

    p_gls = sub.add_parser("goals", help="自动实测北极星与子系统定量基线（/project-goals）")
    add_common(p_gls)

    p_ev = sub.add_parser("eval-blind", help="5 题历史拍板盲测出卷与判卷（/empirical-research 放权考题）")
    p_ev.add_argument("--count", type=int, default=5, help="盲测抽题数（默认 5）")
    p_ev.add_argument("--seed", type=int, default=None, help="可选随机种子（便于复现）")
    p_ev.add_argument("--grade", default="", help="判卷模式：被测 Agent 输出的答案 JSON 文件路径")
    p_ev.add_argument("--key", default="", help="判卷模式：对应私有答案钥匙 key.json 路径")
    add_common(p_ev)

    p_th = sub.add_parser("think", help="10 维认知思考与贝叶斯实证引擎（bayes / audit / route / list）")
    p_th.add_argument("--base-dir", default="~/workspace/evolution-os")
    p_th.add_argument("think_args", nargs=argparse.REMAINDER, help="透传给 think_engine.py 的子命令与参数")

    p_sl = sub.add_parser("skills-lock", help="锁定当前已审批自定义技能的 SHA-256 防篡改锁（防 Rug-Pull）")
    add_common(p_sl)

    p_sa = sub.add_parser("skills-audit", help="核验技能哈希防篡改锁、上下文 Token 占用与 30 天衰变候选")
    add_common(p_sa)

    p_sk = sub.add_parser("seal-kernel", help="人工显式封印/重封不可篡改生存内核（可选 --with-skills 同步上锁技能并刷新 Space）")
    p_sk.add_argument("--with-skills", action="store_true", help="同时运行 skills-lock 锁定全部自定义技能哈希")
    add_common(p_sk)

    p_gt = sub.add_parser("gate", help="0 号执行准则行动门禁：判定可逆直达、单错换路或不可逆四红线确认")
    p_gt.add_argument("action", help="待执行的动作、工具故障或交付计划描述")
    add_common(p_gt)

    p_ss = sub.add_parser("soul-snippet", help="输出可直接粘贴到 ~/SOUL.md 顶部的「0. 最高准则：先帮我办成」通用片段")
    add_common(p_ss)

    p_as = sub.add_parser("agents-snippet", help="输出可直接粘贴到 ~/AGENTS.md 顶部的「0. 执行铁律：先实测、报错不传染」通用片段")
    add_common(p_as)

    p_us = sub.add_parser("user-snippet", help="输出可直接粘贴到 ~/USER.md 顶部的「使用雷区（最高优先级）」通用片段")
    add_common(p_us)

    p_ms = sub.add_parser("memory-snippet", help="输出可直接粘贴到 ~/MEMORY.md 顶部的「核心偏好（长期有效）」跨会话防遗忘锚点")
    add_common(p_ms)

    p_cs = sub.add_parser("core-snippets", help="一次性输出 SOUL.md + AGENTS.md + USER.md + MEMORY.md 四核 0 号通用接入片段")
    add_common(p_cs)

    p_cc = sub.add_parser("core-check", help="零 Token 四核对齐与 MEMORY.md 防膨胀体检（只读检查 SOUL/AGENTS/USER/MEMORY）")
    p_cc.add_argument("--home-dir", default="", help="可选覆盖用户主目录路径（默认 ~）")
    add_common(p_cc)

    p_qg = sub.add_parser("quality-gate", help="AGENTS 0.5 交付前 5 项确定性质量闸门校验")
    p_qg.add_argument("target", help="交付自检报告 JSON 文件路径")
    p_qg.add_argument("--no-disk-check", action="store_true", help="跳过交付文件磁盘存在性校验")
    add_common(p_qg)

    p_lm = sub.add_parser("lint-reply", help="USER.md 最高优先级使用雷区扫雷（传入文本或文件路径）")
    p_lm.add_argument("text_or_file", help="待检测回复文本或文件路径")
    add_common(p_lm)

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
    if args.cmd == "decision":
        return cmd_decision(args)
    if args.cmd == "principles":
        return cmd_principles(args)
    if args.cmd == "goals":
        return cmd_goals(args)
    if args.cmd == "eval-blind":
        return cmd_eval_blind(args)
    if args.cmd == "think":
        return cmd_think(args)
    if args.cmd == "skills-lock":
        return cmd_skills_lock(args)
    if args.cmd == "skills-audit":
        return cmd_skills_audit(args)
    if args.cmd == "seal-kernel":
        return cmd_seal_kernel(args)
    if args.cmd == "gate":
        return cmd_gate(args)
    if args.cmd == "soul-snippet":
        return cmd_soul_snippet(args)
    if args.cmd == "agents-snippet":
        return cmd_agents_snippet(args)
    if args.cmd == "user-snippet":
        return cmd_user_snippet(args)
    if args.cmd == "memory-snippet":
        return cmd_memory_snippet(args)
    if args.cmd == "core-snippets":
        return cmd_core_snippets(args)
    if args.cmd == "core-check":
        return cmd_core_check(args)
    if args.cmd == "quality-gate":
        return cmd_quality_gate(args)
    if args.cmd == "lint-reply":
        return cmd_lint_reply(args)

    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
