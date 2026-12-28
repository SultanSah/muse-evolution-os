#!/usr/bin/env python3
"""
watch_runtime_diff.py — Muse 进化中枢 OS · L1 运行时自省 Diff 探测脚本（零 Token Hook）
====================================================================================

功能概述：
  通过本地 SHA-256 哈希比对与结构化 Unified Diff，零大模型 Token 消耗地监测 Meta Muse
  运行时内置文档、系统技能、系统连接器与启动系统提示词副本的变化，在官方更新落地后
  第一时间识别新能力（L1_CAPABILITY_UPDATE）与破坏性/安全/计费变更（P0_ALERT）。

默认监测目标（对应 Meta Muse Linux VM 运行时路径，均支持通过 CLI 参数覆盖）：
  1. ~/docs/                                      内置官方产品与能力文档
  2. /opt/muse/skills/                            随部署更新的系统内置技能
  3. /opt/hatch/connectors/                       随部署更新的系统连接器文档
  4. ~/workspace/system/system_prompt.md          运行时导出的主聊系统提示词只读副本
  5. ~/workspace/self_improvement/                后台自我进化任务 NOTES.md（可选）
  6. ~/dreams/alignment/derived/ALIGNMENT_SYNTHESIS.md（可选）

持久化落盘目录（遵循 Muse 持久化边界，绝不依赖 /tmp）：
  ~/workspace/evolution-os/
    ├── policy/RUNTIME_MANIFEST.json              上次基线哈希清单
    ├── snapshots/runtime_baseline/               用于计算精确文本 Diff 的基线副本
    └── data/
        ├── l1_events/L1-YYYYMMDD-HHMMSS.json     每次发现变更的完整审计事件
        ├── pending_l1_queue.jsonl                供主 Muse 消费的 L1/P0 待建卡队列
        └── run_logs.jsonl                        零干扰巡检审计流水

典型用法（在 Muse VM 内）：
  1. 首次建立基线（不产生误报）：
       python3 ~/workspace/evolution-os/scripts/watch_runtime_diff.py --init
  2. Hook 预演试跑（只读不改基线，配合 hooks.dry_run 验收）：
       python3 ~/workspace/evolution-os/scripts/watch_runtime_diff.py --dry-run --format markdown
  3. 正式运行（无变化时静默返回 NOOP 且退出码 0，不唤醒大模型）：
       python3 ~/workspace/evolution-os/scripts/watch_runtime_diff.py --run --quiet-noop
  4. 本地无依赖自测（任意 Linux/macOS/Windows 环境均可跑通验证）：
       python3 watch_runtime_diff.py --self-test

退出码约定（便于 Hook / systemd / Cron 脚本判断）：
  0 — 正常完成（无变化，或正常产出报告且未启用 --exit-code-on-change）
  2 — 检测到变更（仅当显式传入 --exit-code-on-change 时返回，便于触发 Hook 唤醒）
  1 — 参数或运行时异常
"""

from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Tuple


SCHEMA_VERSION = "2.0"

# 允许纳入文本 Diff 计算的扩展名（二进制大文件仅记录哈希与大小，不塞进 Diff）
TEXT_EXTENSIONS = {
    ".md", ".txt", ".yaml", ".yml", ".json", ".toml", ".ini", ".cfg",
    ".py", ".sh", ".js", ".ts", ".html", ".css", ".xml", ".csv",
}
MAX_TEXT_SNAPSHOT_BYTES = 512 * 1024  # 512 KB 单文件文本快照上限
MAX_DIFF_LINES_PER_FILE = 80          # 单文件摘要最多保留的 Diff 行数

# 触发 P0 紧急告警的关键词特征（大小写不敏感，仅匹配实际新增/删除的 Diff 行）
P0_PATTERNS = [
    (r"\b(deprecat\w*|removed|sunset\w*|discontinu\w*|no longer supported|breaking change)\b", "功能废弃或破坏性变更"),
    (r"\b(pricing|billing|credit limit|rate limit|quota|subscription|fee|cost increase)\b", "计费/额度/限流策略变化"),
    (r"\b(security|vulnerability|exploit|breach|revoke|credential|oauth|permission|safeguard)\b", "安全/权限/认证口径变更"),
    (r"(废弃|下线|移除|停止支持|计费变更|涨价|限流|安全漏洞|权限变更|不再支持)", "中文官方风险/策略变更"),
]

# 触发 L1 能力升级（新工具/新技能/新特性）的关键词特征
L1_CAPABILITY_PATTERNS = [
    (r"\b(new tool|new skill|new connector|added support|now supports|namespace|hook|cron|space|artifact|subagent|widget)\b", "新工具/能力/接口扩展"),
    (r"^#{1,3}\s+", "新增文档章节或结构项"),
]

# 出站与落盘脱敏规则（防止意外把密钥/Token 写入事件或唤醒摘要）
SECRET_REDACT_PATTERNS = [
    re.compile(r"(?i)(api[_-]?key|secret|token|password|passwd|authorization)\s*[:=]\s*['\"]?([A-Za-z0-9_\-\.]{12,})['\"]?"),
    re.compile(r"\b(sk-[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{20,}|xox[baprs]-[A-Za-z0-9\-]{12,}|AIza[0-9A-Za-z\-_]{20,})\b"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z ]*PRIVATE KEY-----"),
]


@dataclass
class WatchTarget:
    key: str
    path: str
    category: str          # docs | system_skills | system_connectors | system_prompt | self_improvement
    optional: bool = False
    include_globs: List[str] = field(default_factory=lambda: ["**/*"])


@dataclass
class FileEntry:
    rel_key: str           # 形如 "docs:spaces.md" 或 "system_prompt:system_prompt.md"
    target_key: str
    category: str
    abs_path: str
    sha256: str
    size: int
    mtime_iso: str
    is_text: bool
    line_count: Optional[int] = None


@dataclass
class FileChange:
    rel_key: str
    target_key: str
    category: str
    change_type: str       # added | modified | deleted
    severity: str          # P0_ALERT | L1_CAPABILITY_UPDATE | L1_MINOR_DOC_EDIT
    reasons: List[str]
    old_sha256: Optional[str] = None
    new_sha256: Optional[str] = None
    old_size: Optional[int] = None
    new_size: Optional[int] = None
    added_lines: int = 0
    removed_lines: int = 0
    diff_excerpt: str = ""


def get_local_tz():
    return datetime.now().astimezone().tzinfo or timezone.utc


def now_local_iso() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def default_watch_targets(home_dir: Path) -> List[WatchTarget]:
    return [
        WatchTarget("docs", str(home_dir / "docs"), "docs", optional=False, include_globs=["**/*.md", "**/*.txt"]),
        WatchTarget("system_skills", "/opt/muse/skills", "system_skills", optional=True, include_globs=["**/*"]),
        WatchTarget("system_connectors", "/opt/hatch/connectors", "system_connectors", optional=True, include_globs=["**/*"]),
        WatchTarget("system_prompt", str(home_dir / "workspace" / "system" / "system_prompt.md"), "system_prompt", optional=True),
        WatchTarget("self_improvement", str(home_dir / "workspace" / "self_improvement"), "self_improvement", optional=True, include_globs=["**/NOTES.md"]),
        WatchTarget("alignment_synthesis", str(home_dir / "dreams" / "alignment" / "derived" / "ALIGNMENT_SYNTHESIS.md"), "self_improvement", optional=True),
    ]


def redact_secrets(text: str) -> str:
    redacted = text
    redacted = SECRET_REDACT_PATTERNS[2].sub("[REDACTED_PRIVATE_KEY]", redacted)
    redacted = SECRET_REDACT_PATTERNS[1].sub("[REDACTED_TOKEN]", redacted)
    redacted = SECRET_REDACT_PATTERNS[0].sub(lambda m: f"{m.group(1)}=[REDACTED]", redacted)
    return redacted


def is_text_file(path: Path, size: int) -> bool:
    if size > MAX_TEXT_SNAPSHOT_BYTES:
        return False
    if path.suffix.lower() in TEXT_EXTENSIONS:
        return True
    try:
        with path.open("rb") as f:
            sample = f.read(2048)
        if b"\x00" in sample:
            return False
        sample.decode("utf-8")
        return True
    except Exception:
        return False


def compute_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def safe_read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return ""


def snapshot_relpath(rel_key: str) -> Path:
    # 将 "docs:chat/scheduling.md" 映射为安全相对路径，避免 Windows/POSIX 非法字符
    safe = rel_key.replace(":", "__").replace("..", "_").replace("\\", "/")
    parts = [re.sub(r"[^A-Za-z0-9._\-\u4e00-\u9fff]", "_", p) for p in safe.split("/") if p]
    return Path(*parts)


def scan_targets(targets: List[WatchTarget]) -> Tuple[Dict[str, FileEntry], List[Dict[str, str]]]:
    entries: Dict[str, FileEntry] = {}
    target_status: List[Dict[str, str]] = []

    for t in targets:
        p = Path(os.path.expanduser(t.path))
        if not p.exists():
            target_status.append({
                "key": t.key,
                "path": str(p),
                "status": "missing_optional" if t.optional else "missing_required",
            })
            continue

        matched_files: List[Path] = []
        if p.is_file():
            matched_files = [p]
        elif p.is_dir():
            seen = set()
            for pattern in t.include_globs:
                for fp in p.glob(pattern):
                    if fp.is_file() and fp not in seen:
                        # 忽略隐藏缓存与编译产物
                        if any(part.startswith(".") or part == "__pycache__" for part in fp.relative_to(p).parts):
                            continue
                        seen.add(fp)
                        matched_files.append(fp)

        matched_files.sort()
        for fp in matched_files:
            try:
                st = fp.stat()
                rel_sub = fp.name if p.is_file() else fp.relative_to(p).as_posix()
                rel_key = f"{t.key}:{rel_sub}"
                text_flag = is_text_file(fp, st.st_size)
                line_cnt = None
                if text_flag:
                    line_cnt = len(safe_read_text(fp).splitlines())
                entries[rel_key] = FileEntry(
                    rel_key=rel_key,
                    target_key=t.key,
                    category=t.category,
                    abs_path=str(fp),
                    sha256=compute_sha256(fp),
                    size=st.st_size,
                    mtime_iso=datetime.fromtimestamp(st.st_mtime, get_local_tz()).isoformat(timespec="seconds"),
                    is_text=text_flag,
                    line_count=line_cnt,
                )
            except OSError:
                continue

        target_status.append({
            "key": t.key,
            "path": str(p),
            "status": "ok",
            "file_count": str(len(matched_files)),
        })

    return entries, target_status


def classify_change(
    entry_category: str,
    change_type: str,
    rel_key: str,
    changed_lines: List[str],
) -> Tuple[str, List[str]]:
    reasons: List[str] = []
    severity = "L1_MINOR_DOC_EDIT"

    # 0. self_improvement 后台笔记是例行流水，关键词命中不构成 P0/L1（实测防误报修复）
    if entry_category == "self_improvement":
        return "L1_MINOR_DOC_EDIT", [f"后台自我进化笔记例行更新（{change_type}）：{rel_key}"]

    # 1. 删除系统技能 / 连接器 / 官方文档默认构成 P0 风险（可能影响既有工作流）
    if change_type == "deleted" and entry_category in {"system_skills", "system_connectors", "docs"}:
        severity = "P0_ALERT"
        reasons.append(f"内置 {entry_category} 文件被移除：{rel_key}")

    # 2. 新增系统技能 / 系统连接器 / 官方文档直接判定为能力升级
    if change_type == "added" and entry_category in {"system_skills", "system_connectors", "docs"}:
        severity = "L1_CAPABILITY_UPDATE"
        reasons.append(f"新增内置 {entry_category}：{rel_key}")

    # 3. 逐行扫描 Diff 增删内容匹配 P0 与 L1 模式
    p0_hits: List[str] = []
    l1_hits: List[str] = []
    for line in changed_lines:
        clean = line[1:] if line.startswith(("+", "-")) else line
        for pat, label in P0_PATTERNS:
            if re.search(pat, clean, flags=re.IGNORECASE):
                if label not in p0_hits:
                    p0_hits.append(label)
        for pat, label in L1_CAPABILITY_PATTERNS:
            if re.search(pat, clean, flags=re.IGNORECASE):
                if label not in l1_hits:
                    l1_hits.append(label)

    if p0_hits:
        severity = "P0_ALERT"
        reasons.extend([f"命中高优变更信号：{h}" for h in p0_hits])
    elif l1_hits and severity != "P0_ALERT":
        severity = "L1_CAPABILITY_UPDATE"
        reasons.extend([f"命中能力/结构升级信号：{h}" for h in l1_hits])

    if entry_category == "system_prompt" and change_type == "modified" and severity == "L1_MINOR_DOC_EDIT":
        severity = "L1_CAPABILITY_UPDATE"
        reasons.append("运行时 system_prompt.md 发生内容变更")

    if not reasons:
        reasons.append(f"常规文档/内容变更（{change_type}）")

    return severity, reasons


def compute_diff_for_file(
    rel_key: str,
    old_entry: Optional[FileEntry],
    new_entry: Optional[FileEntry],
    baseline_dir: Path,
) -> FileChange:
    snap_path = baseline_dir / snapshot_relpath(rel_key)
    old_text = safe_read_text(snap_path) if (old_entry and old_entry.is_text and snap_path.exists()) else ""
    new_text = safe_read_text(Path(new_entry.abs_path)) if (new_entry and new_entry.is_text and Path(new_entry.abs_path).exists()) else ""

    if old_entry is None and new_entry is not None:
        change_type = "added"
        category = new_entry.category
        target_key = new_entry.target_key
        new_lines = new_text.splitlines() if new_entry.is_text else []
        all_added = [f"+{ln}" for ln in new_lines]
        excerpt = redact_secrets("\n".join(all_added[:MAX_DIFF_LINES_PER_FILE]))
        if len(new_lines) > MAX_DIFF_LINES_PER_FILE:
            excerpt += f"\n... (已截断，共新增 {len(new_lines)} 行)"
        severity, reasons = classify_change(category, change_type, rel_key, all_added)
        return FileChange(
            rel_key=rel_key,
            target_key=target_key,
            category=category,
            change_type=change_type,
            severity=severity,
            reasons=reasons,
            new_sha256=new_entry.sha256,
            new_size=new_entry.size,
            added_lines=len(new_lines),
            removed_lines=0,
            diff_excerpt=excerpt,
        )

    if old_entry is not None and new_entry is None:
        change_type = "deleted"
        category = old_entry.category
        target_key = old_entry.target_key
        old_lines = old_text.splitlines() if old_entry.is_text else []
        changed_lines = [f"-{ln}" for ln in old_lines[:20]]
        excerpt = redact_secrets("\n".join(changed_lines))
        severity, reasons = classify_change(category, change_type, rel_key, changed_lines)
        return FileChange(
            rel_key=rel_key,
            target_key=target_key,
            category=category,
            change_type=change_type,
            severity=severity,
            reasons=reasons,
            old_sha256=old_entry.sha256,
            old_size=old_entry.size,
            added_lines=0,
            removed_lines=len(old_lines),
            diff_excerpt=excerpt,
        )

    assert old_entry is not None and new_entry is not None
    change_type = "modified"
    category = new_entry.category
    target_key = new_entry.target_key
    diff_lines = list(difflib.unified_diff(
        old_text.splitlines(),
        new_text.splitlines(),
        fromfile=f"before/{rel_key}",
        tofile=f"after/{rel_key}",
        n=2,
        lineterm="",
    ))
    added_cnt = sum(1 for ln in diff_lines if ln.startswith("+") and not ln.startswith("+++"))
    removed_cnt = sum(1 for ln in diff_lines if ln.startswith("-") and not ln.startswith("---"))
    delta_lines = [ln for ln in diff_lines if (ln.startswith("+") and not ln.startswith("+++")) or (ln.startswith("-") and not ln.startswith("---"))]
    excerpt_lines = diff_lines[:MAX_DIFF_LINES_PER_FILE]
    excerpt = redact_secrets("\n".join(excerpt_lines))
    if len(diff_lines) > MAX_DIFF_LINES_PER_FILE:
        excerpt += f"\n... (Diff 已截断，共 +{added_cnt}/-{removed_cnt} 行)"

    severity, reasons = classify_change(category, change_type, rel_key, delta_lines)
    return FileChange(
        rel_key=rel_key,
        target_key=target_key,
        category=category,
        change_type=change_type,
        severity=severity,
        reasons=reasons,
        old_sha256=old_entry.sha256,
        new_sha256=new_entry.sha256,
        old_size=old_entry.size,
        new_size=new_entry.size,
        added_lines=added_cnt,
        removed_lines=removed_cnt,
        diff_excerpt=excerpt,
    )


def save_baseline(entries: Dict[str, FileEntry], manifest_path: Path, baseline_dir: Path, target_status: List[Dict[str, str]]) -> None:
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    baseline_dir.mkdir(parents=True, exist_ok=True)

    # 重建干净基线快照目录（避免已删除旧文件残留）
    tmp_dir = baseline_dir.parent / f".tmp_baseline_{os.getpid()}"
    if tmp_dir.exists():
        shutil.rmtree(tmp_dir)
    tmp_dir.mkdir(parents=True, exist_ok=True)

    for rel_key, entry in entries.items():
        if entry.is_text:
            dst = tmp_dir / snapshot_relpath(rel_key)
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_text(redact_secrets(safe_read_text(Path(entry.abs_path))), encoding="utf-8")

    if baseline_dir.exists():
        shutil.rmtree(baseline_dir)
    tmp_dir.rename(baseline_dir)

    manifest_obj = {
        "schema_version": SCHEMA_VERSION,
        "updated_at": now_local_iso(),
        "total_files": len(entries),
        "target_status": target_status,
        "entries": {k: asdict(v) for k, v in sorted(entries.items())},
    }
    manifest_path.write_text(json.dumps(manifest_obj, ensure_ascii=False, indent=2), encoding="utf-8")


def load_manifest(manifest_path: Path) -> Optional[Dict[str, FileEntry]]:
    if not manifest_path.exists():
        return None
    raw = json.loads(manifest_path.read_text(encoding="utf-8"))
    out: Dict[str, FileEntry] = {}
    for k, v in raw.get("entries", {}).items():
        out[k] = FileEntry(**v)
    return out


def append_jsonl(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(payload, ensure_ascii=False) + "\n")


def render_markdown_report(event: dict) -> str:
    summary = event["summary"]
    lines = [
        f"# L1 运行时自省变更报告（{event['event_id']}）",
        f"- 检测时间：`{event['checked_at']}` | 模式：`{event['mode']}`",
        f"- 统计：共扫描 `{summary['scanned_files']}` 份文件｜变更 `{summary['total_changes']}` 项（P0 告警 `{summary['p0_count']}`｜L1 能力更新 `{summary['l1_capability_count']}`｜轻微编辑 `{summary['minor_count']}`）",
        "",
    ]
    if not event["changes"]:
        lines.append("> 状态：NOOP（所有监测目标与上次基线完全一致，无需唤醒主模型）。")
        return "\n".join(lines)

    for ch in event["changes"]:
        badge = "🚨 P0_ALERT" if ch["severity"] == "P0_ALERT" else ("✨ L1_CAPABILITY" if ch["severity"] == "L1_CAPABILITY_UPDATE" else "📝 MINOR")
        lines.append(f"## [{badge}] `{ch['rel_key']}` ({ch['change_type']})")
        lines.append(f"- 判定依据：{'；'.join(ch['reasons'])}")
        lines.append(f"- 行数变动：`+{ch['added_lines']}` / `-{ch['removed_lines']}`")
        if ch["diff_excerpt"]:
            lines.append("```diff")
            lines.append(ch["diff_excerpt"])
            lines.append("```")
        lines.append("")
    return "\n".join(lines)


def run_check(
    base_dir: Path,
    targets: List[WatchTarget],
    mode: str,
    include_minor: bool,
) -> dict:
    manifest_path = base_dir / "policy" / "RUNTIME_MANIFEST.json"
    baseline_dir = base_dir / "snapshots" / "runtime_baseline"
    events_dir = base_dir / "data" / "l1_events"
    queue_path = base_dir / "data" / "pending_l1_queue.jsonl"
    run_log_path = base_dir / "data" / "run_logs.jsonl"

    checked_at = now_local_iso()
    event_id = "L1-" + datetime.now().astimezone().strftime("%Y%m%d-%H%M%S")
    current_entries, target_status = scan_targets(targets)

    # 首次初始化模式
    if mode == "init":
        save_baseline(current_entries, manifest_path, baseline_dir, target_status)
        result = {
            "schema_version": SCHEMA_VERSION,
            "event_id": event_id,
            "mode": "init",
            "status": "INITIALIZED",
            "checked_at": checked_at,
            "target_status": target_status,
            "summary": {
                "scanned_files": len(current_entries),
                "total_changes": 0,
                "p0_count": 0,
                "l1_capability_count": 0,
                "minor_count": 0,
            },
            "changes": [],
            "manifest_path": str(manifest_path),
        }
        append_jsonl(run_log_path, {"ts": checked_at, "source": "L1_runtime_diff", "mode": "init", "status": "INITIALIZED", "scanned_files": len(current_entries)})
        return result

    old_entries = load_manifest(manifest_path)
    if old_entries is None:
        if mode == "dry-run":
            return {
                "schema_version": SCHEMA_VERSION,
                "event_id": event_id,
                "mode": "dry-run",
                "status": "NO_BASELINE",
                "checked_at": checked_at,
                "message": "尚未建立基线，请先执行 --init 建立初始 RUNTIME_MANIFEST.json。",
                "target_status": target_status,
                "summary": {"scanned_files": len(current_entries), "total_changes": 0, "p0_count": 0, "l1_capability_count": 0, "minor_count": 0},
                "changes": [],
            }
        # 正式 --run 但缺少基线时，自动安全初始化且不产生误报
        save_baseline(current_entries, manifest_path, baseline_dir, target_status)
        append_jsonl(run_log_path, {"ts": checked_at, "source": "L1_runtime_diff", "mode": "auto_init", "status": "INITIALIZED", "scanned_files": len(current_entries)})
        return {
            "schema_version": SCHEMA_VERSION,
            "event_id": event_id,
            "mode": "auto_init",
            "status": "INITIALIZED",
            "checked_at": checked_at,
            "target_status": target_status,
            "summary": {"scanned_files": len(current_entries), "total_changes": 0, "p0_count": 0, "l1_capability_count": 0, "minor_count": 0},
            "changes": [],
        }

    # 计算增量 Diff
    all_keys = sorted(set(old_entries.keys()) | set(current_entries.keys()))
    changes: List[FileChange] = []
    for key in all_keys:
        old_e = old_entries.get(key)
        new_e = current_entries.get(key)
        if old_e and new_e and old_e.sha256 == new_e.sha256:
            continue
        changes.append(compute_diff_for_file(key, old_e, new_e, baseline_dir))

    # 排序：P0 置顶 -> L1 能力更新 -> 轻微编辑
    order = {"P0_ALERT": 0, "L1_CAPABILITY_UPDATE": 1, "L1_MINOR_DOC_EDIT": 2}
    changes.sort(key=lambda c: (order.get(c.severity, 9), c.rel_key))

    p0_cnt = sum(1 for c in changes if c.severity == "P0_ALERT")
    l1_cnt = sum(1 for c in changes if c.severity == "L1_CAPABILITY_UPDATE")
    minor_cnt = sum(1 for c in changes if c.severity == "L1_MINOR_DOC_EDIT")

    actionable = [c for c in changes if c.severity in {"P0_ALERT", "L1_CAPABILITY_UPDATE"} or include_minor]
    has_wakeup = len(actionable) > 0

    event = {
        "schema_version": SCHEMA_VERSION,
        "event_id": event_id,
        "mode": mode,
        "status": "CHANGES_DETECTED" if has_wakeup else "NOOP",
        "checked_at": checked_at,
        "target_status": target_status,
        "summary": {
            "scanned_files": len(current_entries),
            "total_changes": len(changes),
            "actionable_changes": len(actionable),
            "p0_count": p0_cnt,
            "l1_capability_count": l1_cnt,
            "minor_count": minor_cnt,
        },
        "changes": [asdict(c) for c in actionable],
    }

    if mode == "run":
        if changes:
            events_dir.mkdir(parents=True, exist_ok=True)
            event_file = events_dir / f"{event_id}.json"
            event_file.write_text(json.dumps(event, ensure_ascii=False, indent=2), encoding="utf-8")
            event["event_file"] = str(event_file)

            # 将 P0 / L1 高优项写入待建卡队列供主 Muse 下次或 Hook 唤醒时消费
            for c in actionable:
                append_jsonl(queue_path, {
                    "queued_at": checked_at,
                    "event_id": event_id,
                    "source_layer": "L1",
                    "source_trust": "T1",
                    "canonical_key": f"doc:{c.rel_key}@{c.new_sha256[:8] if c.new_sha256 else 'deleted'}",
                    "priority": "P0" if c.severity == "P0_ALERT" else "P1",
                    "change_type": c.change_type,
                    "rel_key": c.rel_key,
                    "reasons": c.reasons,
                    "event_file": str(event_file),
                })
            # 仅在落盘事件成功后推进基线
            save_baseline(current_entries, manifest_path, baseline_dir, target_status)

        append_jsonl(run_log_path, {
            "ts": checked_at,
            "source": "L1_runtime_diff",
            "mode": "run",
            "status": event["status"],
            "scanned_files": len(current_entries),
            "p0_count": p0_cnt,
            "l1_capability_count": l1_cnt,
            "minor_count": minor_cnt,
        })

    return event


def close_pending_queue(base_dir: Path, decision: str) -> dict:
    """将 pending_l1_queue.jsonl 中所有未关闭项标记为已研判关闭，并写入 run_logs.jsonl 留痕。"""
    queue_path = base_dir / "data" / "pending_l1_queue.jsonl"
    run_log_path = base_dir / "data" / "run_logs.jsonl"
    closed_at = now_local_iso()

    if not queue_path.exists():
        return {"status": "NOOP", "closed_count": 0, "closed_at": closed_at, "decision": decision}

    rows = []
    closed_count = 0
    for line in queue_path.read_text(encoding="utf-8", errors="replace").splitlines():
        raw = line.strip()
        if not raw:
            continue
        try:
            obj = json.loads(raw)
        except Exception:
            continue
        if obj.get("status") != "closed" and not obj.get("decision"):
            obj["status"] = "closed"
            obj["closed_at"] = closed_at
            obj["decision"] = decision
            closed_count += 1
        rows.append(obj)

    queue_path.write_text(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows),
        encoding="utf-8",
    )
    append_jsonl(run_log_path, {
        "ts": closed_at,
        "source": "L1_runtime_diff",
        "mode": "close-pending",
        "status": "L1_CLOSED",
        "closed_count": closed_count,
        "decision": decision,
    })
    return {"status": "L1_CLOSED", "closed_count": closed_count, "closed_at": closed_at, "decision": decision}


def run_self_test() -> int:
    """无外部依赖的完整端到端自测，验证 Init -> NOOP -> Dry-Run -> Real Run -> P0/L1/脱敏。"""
    with tempfile.TemporaryDirectory(prefix="muse_l1_selftest_") as td:
        root = Path(td)
        base_dir = root / "evolution-os"
        docs_dir = root / "docs"
        skills_dir = root / "skills"
        self_imp_dir = root / "self_improvement"
        prompt_file = root / "system_prompt.md"

        docs_dir.mkdir()
        skills_dir.mkdir()
        self_imp_dir.mkdir()
        (docs_dir / "spaces.md").write_text("# Spaces\nBuild interactive web apps.\n", encoding="utf-8")
        (docs_dir / "legacy_api.md").write_text("# Legacy API\nOld endpoint.\n", encoding="utf-8")
        (skills_dir / "search.md").write_text("# Search Skill\nv1.0\n", encoding="utf-8")
        (self_imp_dir / "daily_notes.md").write_text("# Self Notes\nBaseline routine note.\n", encoding="utf-8")
        prompt_file.write_text("# System Prompt\nTools: cron, hooks.\n", encoding="utf-8")

        targets = [
            WatchTarget("docs", str(docs_dir), "docs"),
            WatchTarget("system_skills", str(skills_dir), "system_skills"),
            WatchTarget("self_improvement", str(self_imp_dir), "self_improvement"),
            WatchTarget("system_prompt", str(prompt_file), "system_prompt"),
        ]

        # 1) 初始化基线
        r1 = run_check(base_dir, targets, mode="init", include_minor=False)
        assert r1["status"] == "INITIALIZED" and r1["summary"]["scanned_files"] == 5, f"Init failed: {r1}"

        # 2) 无变更应静默 NOOP
        r2 = run_check(base_dir, targets, mode="run", include_minor=False)
        assert r2["status"] == "NOOP" and r2["summary"]["total_changes"] == 0, f"NOOP failed: {r2}"

        # 3) self_improvement 后台笔记含敏感词（breaking/deprecated/pricing）不得误报 P0/L1
        (self_imp_dir / "daily_notes.md").write_text(
            "# Self Notes\nDiscussed deprecated API, breaking change, pricing and rate limit.\n",
            encoding="utf-8",
        )
        r_si = run_check(base_dir, targets, mode="dry-run", include_minor=False)
        assert r_si["status"] == "NOOP" and r_si["summary"]["p0_count"] == 0, f"self_improvement false positive: {r_si}"
        r_si_minor = run_check(base_dir, targets, mode="dry-run", include_minor=True)
        assert r_si_minor["summary"]["minor_count"] == 1 and r_si_minor["summary"]["p0_count"] == 0, f"self_improvement minor check failed: {r_si_minor}"

        # 4) 注入 3 类真实变更：新增技能(L1)、删除旧文档(P0)、修改文档含计费/废弃 + 意外密钥脱敏测试(P0)
        (skills_dir / "voice_bridge.md").write_text("# Voice Bridge\nNew skill for real-time voice.\n", encoding="utf-8")
        (docs_dir / "legacy_api.md").unlink()
        (docs_dir / "spaces.md").write_text(
            "# Spaces\nBuild interactive web apps.\nWARNING: breaking change — pricing and rate limit updated.\napi_key=sk-test1234567890abcdef123456\n",
            encoding="utf-8",
        )

        # 5) dry-run 必须检出且不能修改基线
        r3 = run_check(base_dir, targets, mode="dry-run", include_minor=False)
        assert r3["status"] == "CHANGES_DETECTED", f"Dry-run failed: {r3}"
        assert r3["summary"]["p0_count"] == 2, f"Expected 2 P0 alerts, got: {r3['summary']}"
        assert r3["summary"]["l1_capability_count"] == 1, f"Expected 1 L1 update, got: {r3['summary']}"
        assert "sk-test1234567890" not in json.dumps(r3), "Secret redaction failed!"

        # 6) 正式 run 写入事件、队列并推进基线
        r4 = run_check(base_dir, targets, mode="run", include_minor=False)
        assert r4["status"] == "CHANGES_DETECTED" and Path(r4["event_file"]).exists(), f"Run failed: {r4}"
        assert (base_dir / "data" / "pending_l1_queue.jsonl").exists(), "Queue file missing!"

        # 7) 再次 run 必须回到 NOOP
        r5 = run_check(base_dir, targets, mode="run", include_minor=False)
        assert r5["status"] == "NOOP", f"Post-run NOOP failed: {r5}"

        # 8) --close-pending 研判关闭队列并留痕
        r6 = close_pending_queue(base_dir, decision="已研判关闭（self-test）")
        assert r6["status"] == "L1_CLOSED" and r6["closed_count"] == 3, f"Close-pending failed: {r6}"
        r6_again = close_pending_queue(base_dir, decision="重复关闭应为 0")
        assert r6_again["closed_count"] == 0, f"Idempotent close-pending failed: {r6_again}"

        print("[PASS] watch_runtime_diff.py self-test passed all 8 assertions (incl. self_improvement & close-pending)!")
        print(render_markdown_report(r4))
    return 0


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    parser = argparse.ArgumentParser(description="Muse 进化中枢 OS · L1 运行时自省 Diff 零 Token 探测脚本")
    mode_group = parser.add_mutually_exclusive_group()
    mode_group.add_argument("--init", action="store_true", help="首次建立基线哈希清单与快照（不触发告警）")
    mode_group.add_argument("--dry-run", action="store_true", help="只读预演检测变更，不更新基线（适配 hooks.dry_run）")
    mode_group.add_argument("--run", action="store_true", help="正式运行并落盘事件/队列、推进基线（默认模式）")
    mode_group.add_argument("--close-pending", action="store_true", help="将 pending_l1_queue.jsonl 中未关闭项标记为已研判关闭并留痕")
    mode_group.add_argument("--self-test", action="store_true", help="在临时目录运行完整 8 步端到端自测")

    parser.add_argument("--base-dir", default="~/workspace/evolution-os", help="进化中枢持久化根目录")
    parser.add_argument("--home-dir", default="~", help="Muse 用户主目录（默认为 ~）")
    parser.add_argument("--decision", default="已研判关闭", help="配合 --close-pending 记录的研判结论")
    parser.add_argument("--format", choices=["json", "markdown"], default="json", help="输出格式（默认 json）")
    parser.add_argument("--include-minor", action="store_true", help="包含轻微文档编辑（默认仅上报 P0 与 L1 能力更新）")
    parser.add_argument("--quiet-noop", action="store_true", help="无变更（NOOP）时不输出任何内容，降低 Hook 噪音")
    parser.add_argument("--exit-code-on-change", action="store_true", help="检测到有效变更时返回退出码 2（便于外部脚本/Hook 捕获）")

    args = parser.parse_args()

    if args.self_test:
        return run_self_test()

    base_dir = Path(os.path.expanduser(args.base_dir))
    if args.close_pending:
        res = close_pending_queue(base_dir=base_dir, decision=args.decision)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0

    mode = "init" if args.init else ("dry-run" if args.dry_run else "run")
    home_dir = Path(os.path.expanduser(args.home_dir))
    targets = default_watch_targets(home_dir)

    result = run_check(base_dir=base_dir, targets=targets, mode=mode, include_minor=args.include_minor)

    if args.quiet_noop and result.get("status") == "NOOP":
        return 0

    if args.format == "markdown":
        print(render_markdown_report(result))
    else:
        print(json.dumps(result, ensure_ascii=False, indent=2))

    if args.exit_code_on_change and result.get("status") == "CHANGES_DETECTED":
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
