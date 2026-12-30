"""Private, per-space, optimistic-concurrency atomic journal store for decision revisions.

Invariants enforced:
  1. Strict space isolation: histories live under `<base_dir>/data/decisions/<space_id>/`.
     Identical card IDs in different spaces never share or bleed state.
  2. Atomic writes: every write goes to a sibling temp file + fsync + `os.replace()`,
     guaranteeing interrupted writes never leave partial/corrupt JSON on disk.
  3. Optimistic concurrency + exclusive lockfile: two concurrent writers attempting to
     append from the same `rev` can succeed at most once; the loser fails cleanly with
     `ValueError("决策版本已改变，请重读")`.
"""
from __future__ import annotations

from contextlib import contextmanager
from datetime import date
import json
import os
import re
import time
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Set

from .bridge import decision_key, revision

SAFE_TAG_RE = re.compile(r"^[a-z0-9][a-z0-9._-]{0,63}$")


def _validate_tag(value: str, label: str) -> str:
    if not isinstance(value, str) or not SAFE_TAG_RE.fullmatch(value):
        raise ValueError(f"Invalid {label}: {value!r} (expected lowercase tag [a-z0-9._-])")
    return value


def _atomic_write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.{os.getpid()}.{time.time_ns()}.tmp")
    data = (json.dumps(payload, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    try:
        with open(tmp, "wb") as fh:
            fh.write(data)
            fh.flush()
            try:
                os.fsync(fh.fileno())
            except OSError:
                pass
        os.replace(tmp, path)
    finally:
        if tmp.exists():
            try:
                tmp.unlink()
            except OSError:
                pass


@contextmanager
def _exclusive_lock(lock_path: Path, timeout_secs: float = 3.0):
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    deadline = time.monotonic() + timeout_secs
    fd = None
    while True:
        try:
            fd = os.open(str(lock_path), os.O_CREAT | os.O_EXCL | os.O_RDWR)
            os.write(fd, f"{os.getpid()}\n".encode("ascii"))
            break
        except FileExistsError:
            if time.monotonic() >= deadline:
                raise TimeoutError(f"Could not acquire lock {lock_path} within {timeout_secs}s")
            time.sleep(0.01)
    try:
        yield
    finally:
        if fd is not None:
            try:
                os.close(fd)
            except OSError:
                pass
        try:
            lock_path.unlink()
        except OSError:
            pass


class DecisionStore:
    """Private versioned store rooted at `<base_dir>/data/decisions/<space_id>/`."""

    def __init__(self, base_dir: Path, space_id: str = "default"):
        self.base_dir = Path(base_dir)
        self.space_id = _validate_tag(space_id, "space_id")
        self.root = self.base_dir / "data" / "decisions" / self.space_id
        self.records_dir = self.root / "records"
        self.handled_path = self.root / "handled.json"

    def _record_path(self, card_id: str, change_id: str) -> Path:
        c_key = decision_key(card_id)
        ch_tag = _validate_tag(change_id, "change_id")
        return self.records_dir / f"{c_key}__{ch_tag}.json"

    def get_record(self, card_id: str, change_id: str) -> Optional[Dict[str, Any]]:
        path = self._record_path(card_id, change_id)
        if not path.exists():
            return None
        return json.loads(path.read_text(encoding="utf-8"))

    def append_revision(
        self,
        card_id: str,
        change_id: str,
        event: Dict[str, Any],
        today: date,
        landed_on: Optional[str] = None,
        completed: Optional[List[int]] = None,
    ) -> Dict[str, Any]:
        """Validate and atomically append a revision under an exclusive lock."""
        path = self._record_path(card_id, change_id)
        lock_path = path.with_suffix(".lock")
        with _exclusive_lock(lock_path):
            existing = json.loads(path.read_text(encoding="utf-8")) if path.exists() else None
            prev_row = existing["latest"] if existing else None
            next_row = revision(card_id, event, prev_row, today)
            history = list(existing["history"]) if existing else []
            history.append({"revised_on": today.isoformat(), "state": next_row})
            envelope = {
                "space_id": self.space_id,
                "card_id": card_id,
                "change_id": _validate_tag(change_id, "change_id"),
                "revised_on": today.isoformat(),
                "landed_on": landed_on if landed_on is not None else (existing.get("landed_on") if existing else None),
                "completed": sorted(set(completed)) if completed is not None else (existing.get("completed", []) if existing else []),
                "latest": next_row,
                "history": history,
            }
            _atomic_write_json(path, envelope)
            return envelope

    def list_records(self) -> List[Dict[str, Any]]:
        if not self.records_dir.exists():
            return []
        rows: List[Dict[str, Any]] = []
        for p in sorted(self.records_dir.glob("*.json")):
            try:
                rec = json.loads(p.read_text(encoding="utf-8"))
                if rec.get("space_id") == self.space_id and isinstance(rec.get("latest"), dict):
                    rows.append(rec)
            except Exception:
                continue
        return rows

    def latest_by_card(self, visible_card_ids: Iterable[str]) -> Dict[str, Dict[str, Any]]:
        """Return only the latest decision row for cards currently visible in this space."""
        allowed = set(visible_card_ids)
        chosen: Dict[str, Dict[str, Any]] = {}
        chosen_meta: Dict[str, tuple] = {}
        for rec in self.list_records():
            cid = rec.get("card_id")
            if cid not in allowed:
                continue
            latest = rec["latest"]
            # Prefer open decision over closed; break ties by revised_on and rev
            rank = (0 if latest.get("closed") else 1, rec.get("revised_on", ""), int(latest.get("rev", 0)))
            if cid not in chosen_meta or rank > chosen_meta[cid]:
                chosen[cid] = latest
                chosen_meta[cid] = rank
        return chosen

    def get_handled(self) -> Set[str]:
        if not self.handled_path.exists():
            return set()
        try:
            data = json.loads(self.handled_path.read_text(encoding="utf-8"))
            return set(data.get("handled", [])) if isinstance(data, dict) else set()
        except Exception:
            return set()

    def mark_handled(self, task_ids: Iterable[str]) -> Set[str]:
        lock_path = self.handled_path.with_suffix(".lock")
        with _exclusive_lock(lock_path):
            cur = self.get_handled()
            cur.update(str(t) for t in task_ids)
            _atomic_write_json(self.handled_path, {"space_id": self.space_id, "handled": sorted(cur)})
            return cur
