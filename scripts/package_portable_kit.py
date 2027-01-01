#!/usr/bin/env python3
"""
package_portable_kit.py — Muse 进化中枢 OS · 零隐私可移植安装包构建与 SHA-256 校验脚本
====================================================================================

功能概述：
  从仓库源码自动打包面向任意 Meta Muse 实例的可移植安装包（.zip）：
    1) 自动汇集 INSTALL_PROMPT.md、方针模板、安全护栏、L1/护栏/构建脚本、信源模板、
       全动态神经指挥图 Space（space/index.html + NEURAL_SPACE_SPEC.md）以及空 data/*.json 模板。
    2) 打包前内置隐私防泄漏门禁：拒绝打包任何包含个人邮箱、硬编码令牌或本机绝对路径的文件。
    3) 自动生成标准 SHA256SUMS.txt 校验清单并写入包根目录，供接收方 Muse Step 0 验包。

典型用法：
  python3 scripts/package_portable_kit.py --version 3.0.0 --out dist/muse-evolution-os-portable-kit-v3.0.0.zip
  python3 scripts/package_portable_kit.py --self-test
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import tempfile
import zipfile
from pathlib import Path
from typing import Dict, List, Tuple


KIT_TEXT_EXTS = {".md", ".py", ".json", ".html", ".txt", ".yml", ".yaml", ".sh"}

PRIVACY_BANNED_PATTERNS: List[Tuple[str, str]] = [
    ("EMAIL", r"[A-Za-z0-9._%+-]+@(gmail|qq|163|outlook|hotmail)\.com\b"),
    ("TOKEN", r"\b(sk-(?!test|dummy|example)[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16})\b"),
    ("WIN_USER_PATH", r"C:\\Users\\[A-Za-z0-9._-]+\\"),
]

EMPTY_DATA_TEMPLATES: Dict[str, str] = {
    "data/cards.json": "[]",
    "data/archive_pool.json": "[]",
    "data/changes.json": "[]",
    "data/intercepts.json": "[]",
    "data/watermark.json": "{}",
    "sources/inbox/.gitkeep": "",
}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def check_privacy_clean(rel_path: str, data: bytes) -> List[str]:
    if Path(rel_path).suffix.lower() not in KIT_TEXT_EXTS:
        return []
    text = data.decode("utf-8", errors="ignore")
    hits: List[str] = []
    for label, pat in PRIVACY_BANNED_PATTERNS:
        if re.search(pat, text):
            hits.append(f"{rel_path}: 命中隐私防泄漏规则 [{label}]")
    return hits


def collect_kit_entries(repo_root: Path, version: str) -> Dict[str, bytes]:
    """收集可移植安装包内的所有逻辑文件（不含任何运行态私人数据）。"""
    mapping: List[Tuple[str, str]] = [
        ("prompts/install-prompt.md", "INSTALL_PROMPT.md"),
        ("docs/MUSE-INSTALL.md", "docs/MUSE-INSTALL.md"),
        ("policy/EXECUTION_CHARTER.md", "policy/EXECUTION_CHARTER.md"),
        ("policy/EVOLUTION_POLICY_TEMPLATE.md", "policy/EVOLUTION_POLICY_TEMPLATE.md"),
        ("policy/DESIGN_PRINCIPLES_TEMPLATE.md", "policy/DESIGN_PRINCIPLES_TEMPLATE.md"),
        ("policy/PROJECT_GOALS_TEMPLATE.md", "policy/PROJECT_GOALS_TEMPLATE.md"),
        ("policy/EMPIRICAL_RESEARCH_PLAYBOOK.md", "policy/EMPIRICAL_RESEARCH_PLAYBOOK.md"),
        ("policy/SURVIVAL_KERNEL.md", "policy/SURVIVAL_KERNEL.md"),
        ("policy/FREE_MODEL_PRIVACY_GUARDRAIL.md", "policy/FREE_MODEL_PRIVACY_GUARDRAIL.md"),
        ("policy/MCP_SKILLS_GA_PLAN.md", "policy/MCP_SKILLS_GA_PLAN.md"),
        ("docs/deployment-guide.md", "policy/deployment-guide.md"),
        ("prompts/master-prompt.md", "policy/master-prompt.md"),
        ("docs/architecture.md", "policy/architecture.md"),
        ("scripts/evo.py", "scripts/evo.py"),
        ("scripts/think_engine.py", "scripts/think_engine.py"),
        ("scripts/skill_lock.py", "scripts/skill_lock.py"),
        ("scripts/watch_runtime_diff.py", "scripts/watch_runtime_diff.py"),
        ("scripts/static_security_scan.py", "scripts/static_security_scan.py"),
        ("scripts/build_space_data.py", "scripts/build_space_data.py"),
        ("scripts/doctor.py", "scripts/doctor.py"),
        ("scripts/checks/guardrails.py", "scripts/checks/guardrails.py"),
        ("ops/muse-hook/evolution-l1-hook.sh", "ops/muse-hook/evolution-l1-hook.sh"),
        ("ops/muse-hook/evolution-l1-hook.definition.json", "ops/muse-hook/evolution-l1-hook.definition.json"),
        ("ops/muse-hook/evolution-guardrails-hook.sh", "ops/muse-hook/evolution-guardrails-hook.sh"),
        ("ops/muse-hook/evolution-guardrails-hook.definition.json", "ops/muse-hook/evolution-guardrails-hook.definition.json"),
        ("ops/muse-hook/README.md", "ops/muse-hook/README.md"),
        ("decision_bridge/__init__.py", "decision_bridge/__init__.py"),
        ("decision_bridge/bridge.py", "decision_bridge/bridge.py"),
        ("decision_bridge/strategy.py", "decision_bridge/strategy.py"),
        ("decision_bridge/store.py", "decision_bridge/store.py"),
        ("decision_bridge/policy/automation.json", "decision_bridge/policy/automation.json"),
        ("decision_bridge/policy/MUSE-RULE.md", "decision_bridge/policy/MUSE-RULE.md"),
        ("decision_bridge/skills/strategic-thinking-engine/SKILL.md", "decision_bridge/skills/strategic-thinking-engine/SKILL.md"),
        ("decision_bridge/skills/strategic-thinking-engine/examples/pilot.json", "decision_bridge/skills/strategic-thinking-engine/examples/pilot.json"),
        ("decision_bridge/skills/strategic-thinking-engine/references/event.md", "decision_bridge/skills/strategic-thinking-engine/references/event.md"),
        ("decision_bridge/skills/strategic-thinking-engine/references/methods.md", "decision_bridge/skills/strategic-thinking-engine/references/methods.md"),
        ("decision_bridge/skills/strategic-thinking-engine/references/project-rule.md", "decision_bridge/skills/strategic-thinking-engine/references/project-rule.md"),
        ("decision_bridge/skills/strategic-thinking-engine/references/review.md", "decision_bridge/skills/strategic-thinking-engine/references/review.md"),
        ("decision_bridge/skills/strategic-thinking-engine/references/thresholds.md", "decision_bridge/skills/strategic-thinking-engine/references/thresholds.md"),
        ("decision_bridge/skills/strategic-thinking-engine/scripts/review.py", "decision_bridge/skills/strategic-thinking-engine/scripts/review.py"),
        ("decision_bridge/skills/strategic-thinking-engine/scripts/thresholds.py", "decision_bridge/skills/strategic-thinking-engine/scripts/thresholds.py"),
        ("sources/sources_config.json", "sources/sources_config.json"),
        ("space/NEURAL_SPACE_SPEC.md", "space/NEURAL_SPACE_SPEC.md"),
        ("space/index.html", "space/index.html"),
    ]

    entries: Dict[str, bytes] = {}

    kit_readme = f"""# Muse 进化中枢 OS · 可移植安装包 v{version}

给任何一台 Meta Muse 的「自我进化操作系统」：持续从公开信源与自身运行时变化中发现可吸收的新能力，评分建卡、人工拍板、落地留痕、观测回滚，并附带全动态神经指挥图 Space 界面与确定性护栏检查套件。

## 快速安装 / 无损升级（1 条命令搞定）
1. **给 Meta Muse 自动装**：把本 ZIP 发给你的 Muse，让它按 `INSTALL_PROMPT.md`（或 `docs/MUSE-INSTALL.md`）运行：
   - 全新安装：`python3 scripts/evo.py install`
   - 老版无损升级：`python3 ~/workspace/evolution-os/scripts/evo.py upgrade --from <本解压目录>`（代码级硬保护 `data/`、方针与快照零改动）
   - 日常体检 / 刷新 / 投喂：`evo.py doctor` / `evo.py sync` / `evo.py feed "<URL>"`

## 包内清单
- `INSTALL_PROMPT.md` — 精简 6 步实操安装与验收 Prompt（Step 0 验包 → Step 5 验收）。
- `scripts/evo.py` — ★ 统一极简总控 CLI（`install` / `upgrade` / `sync` / `doctor` / `feed` / `close-l1`）。
- `docs/MUSE-INSTALL.md` — 对话式部署、老版本无损升级与云电脑重启恢复完整指南。
- `SHA256SUMS.txt` — 包内全部文件 SHA-256 校验清单（Unix LF 格式，可直接 `sha256sum -c SHA256SUMS.txt`）。
- `ops/muse-hook/` — 原生适配 Meta Muse `$HATCH_HOOK_RUNTIME` 的零额度 L1 自省与护栏 Hatch Hook 套件。
- `scripts/think_engine.py` — ★ 10 维认知思考与精确贝叶斯更新引擎（含切斯特顿栅栏阻断、三大底层指令门禁与方法路由器）。
- `scripts/skill_lock.py` — ★ 技能供应链防 Rug-Pull 哈希锁、上下文体积与 30 天衰变审计。
- `policy/SURVIVAL_KERNEL.md` — ★ 不可篡改 7 条生存内核（自动 SHA-256 封印，防进化循环自改底线）。
- `decision_bridge/` — ★ 只读建议型决策复核桥（`strategic-thinking-engine` + 反证熔断 + 临界值计算 + 原子隔离私有存储，默认关闭，`evo.py decision enable` 一键启停）。
- `policy/` — 进化方针模板、长期原则模板（`/design-principles`）、定量验收尺（`/project-goals`）、实证三关与 5 题盲测（`/empirical-research`）、隐私护栏与治理预案。
- `scripts/watch_runtime_diff.py` — L1 运行时自省零 Token Diff 探测脚本（含 `self_improvement` 防误报与 `--close-pending` 队列关闭）。
- `scripts/checks/guardrails.py` — 确定性运行时护栏巡检（技能危险模式 + 提示词注入 + MCP 只读 waiver + `RUNTIME_MANIFEST` + JSON 完整性）。
- `scripts/static_security_scan.py` — 外部候选仓库/技能采纳前 10 规则静态安全防火墙。
- `scripts/build_space_data.py` — 聚合 `data/*.json` 与实时技能扫描，闭环同步注入 `space/index.html`。
- `scripts/doctor.py` — 一键五项全景健康体检与云电脑重启自检 CLI。
- `sources/sources_config.json` — L1–L6 通用信源与评分阈值模板（部署时按需定制 L4 垂类）。
- `space/index.html` & `space/NEURAL_SPACE_SPEC.md` — 双主题全动态神经指挥图 Space（曜石暗黑 × 翡翠浅色 + `Ctrl+K` 全局指令面板 + 零 404 + 实机空态水合）。
- `data/*.json` — 100% 空数据模板，零私人数据残留。
"""
    entries["README.md"] = kit_readme.replace("\r\n", "\n").encode("utf-8")

    for src_rel, dst_rel in mapping:
        src_path = repo_root / src_rel
        if not src_path.exists():
            raise FileNotFoundError(f"Missing required kit source file: {src_rel}")
        raw = src_path.read_bytes()
        # 统一规范为 Unix LF 行尾，避免 Windows 打包导致 Linux Muse VM 出现 ^M shebang 或校验差异
        if Path(dst_rel).suffix.lower() in KIT_TEXT_EXTS:
            raw = raw.replace(b"\r\n", b"\n")
        entries[dst_rel] = raw

    for rel, content in EMPTY_DATA_TEMPLATES.items():
        entries[rel] = content.encode("utf-8")

    return entries


def build_portable_zip(repo_root: Path, out_zip: Path, version: str) -> Dict[str, object]:
    entries = collect_kit_entries(repo_root, version)

    # 隐私门禁扫描
    leaks: List[str] = []
    for rel, raw in sorted(entries.items()):
        leaks.extend(check_privacy_clean(rel, raw))
    if leaks:
        raise RuntimeError("Privacy leak gate blocked packaging:\n" + "\n".join(leaks))

    # 生成 SHA256SUMS.txt
    sha_lines = [f"{sha256_bytes(entries[k])}  {k}" for k in sorted(entries.keys())]
    entries["SHA256SUMS.txt"] = ("\n".join(sha_lines) + "\n").encode("utf-8")

    prefix = f"muse-evolution-os-kit-v{version}"
    out_zip.parent.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for rel in sorted(entries.keys()):
            zi = zipfile.ZipInfo(f"{prefix}/{rel}")
            zi.date_time = (2026, 12, 30, 0, 0, 0)
            zi.compress_type = zipfile.ZIP_DEFLATED
            # 预置 POSIX 权限位：.sh 脚本自带 0755 可执行位，其余文件 0644
            perm = 0o100755 if rel.endswith(".sh") else 0o100644
            zi.external_attr = perm << 16
            zf.writestr(zi, entries[rel])

    return {
        "zip_path": str(out_zip),
        "version": version,
        "file_count": len(entries),
        "zip_bytes": out_zip.stat().st_size,
        "zip_sha256": sha256_bytes(out_zip.read_bytes()),
    }


def verify_portable_zip(zip_path: Path) -> int:
    """校验 ZIP 内 SHA256SUMS.txt 与实际字节 100% 一致，且 data/*.json 为空模板。"""
    with zipfile.ZipFile(zip_path, "r") as zf:
        names = zf.namelist()
        sum_candidates = [n for n in names if n.endswith("/SHA256SUMS.txt")]
        assert len(sum_candidates) == 1, f"Expected 1 SHA256SUMS.txt, got: {sum_candidates}"
        sum_entry = sum_candidates[0]
        prefix = sum_entry.rsplit("/SHA256SUMS.txt", 1)[0]

        sum_text = zf.read(sum_entry).decode("utf-8")
        verified = 0
        for line in sum_text.splitlines():
            if not line.strip():
                continue
            expected_hex, rel = line.split("  ", 1)
            raw = zf.read(f"{prefix}/{rel}")
            actual_hex = sha256_bytes(raw)
            assert actual_hex == expected_hex, f"SHA-256 mismatch for {rel}: {actual_hex} != {expected_hex}"
            verified += 1

        # 确认 data/*.json 均为干净空模板且脚本文本无 CRLF
        for rel, expected in EMPTY_DATA_TEMPLATES.items():
            raw = zf.read(f"{prefix}/{rel}").decode("utf-8")
            assert raw == expected, f"Non-empty template detected in {rel}: {raw}"
        for name in names:
            if Path(name).suffix.lower() in KIT_TEXT_EXTS:
                assert b"\r\n" not in zf.read(name), f"CRLF detected inside portable zip entry: {name}"

    return verified


def run_self_test(repo_root: Path) -> int:
    with tempfile.TemporaryDirectory(prefix="muse_kit_selftest_") as td:
        out_zip = Path(td) / "test-kit.zip"
        info = build_portable_zip(repo_root, out_zip, version="3.0.0-test")
        verified = verify_portable_zip(out_zip)
        assert verified == info["file_count"] - 1, f"Verified count mismatch: {verified} vs {info['file_count']}"
        print(
            f"[PASS] package_portable_kit.py self-test passed "
            f"({info['file_count']} files, {verified} SHA-256 verified, {info['zip_bytes']:,} bytes)!"
        )
    return 0


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

    repo_root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description="Muse 进化中枢 OS · 可移植安装包构建脚本")
    parser.add_argument("--version", default="5.3.0", help="安装包版本号（默认 5.3.0）")
    parser.add_argument("--out", default="", help="输出 ZIP 路径")
    parser.add_argument("--self-test", action="store_true", help="运行打包与 SHA-256 完整性端到端自测")
    args = parser.parse_args()

    if args.self_test:
        return run_self_test(repo_root)

    out_zip = Path(args.out) if args.out else (repo_root / "dist" / f"muse-evolution-os-portable-kit-v{args.version}.zip")
    info = build_portable_zip(repo_root, out_zip, version=args.version)
    verified = verify_portable_zip(out_zip)
    info["sha256_verified_files"] = verified
    print(json.dumps(info, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
