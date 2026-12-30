"""Optional, read-only advisory decision adapter. No network, scheduling, approval or card mutations."""
from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path
import importlib.util
import json
import re
from typing import Any, Dict, Iterable, List, Optional

ROOT = Path(__file__).resolve().parent
ENGINE = ROOT / "skills" / "strategic-thinking-engine"
CONFIG = ROOT / "policy" / "automation.json"


def _load_module(path: Path):
    spec = importlib.util.spec_from_file_location(f"muse_decision_{path.stem}", path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load module from {path}")
    obj = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj


review = _load_module(ENGINE / "scripts" / "review.py")
thresholds = _load_module(ENGINE / "scripts" / "thresholds.py")


def policy(config_path: Optional[Path] = None) -> Dict[str, Any]:
    path = config_path or CONFIG
    doc = json.loads(path.read_bytes())
    if doc.get("schema") != 1 or doc.get("mode") != "advisory" or any(doc.get("authority", {}).values()):
        raise ValueError("Only advisory mode with zero write/approval authority is supported.")
    return doc


def load_space_config(base_dir: Path, config_path: Optional[Path] = None) -> Dict[str, Any]:
    """Load baseline automation.json and merge optional local <base_dir>/policy/decision_bridge.json overrides.

    Only `enabled` (bool) and `follow_days` (list[int]) may be overridden locally; advisory mode
    and all authority=false locks are strictly enforced.
    """
    base = policy(config_path)
    override_path = base_dir / "policy" / "decision_bridge.json"
    if not override_path.exists():
        return base
    try:
        ov = json.loads(override_path.read_text(encoding="utf-8"))
    except Exception:
        return base
    if not isinstance(ov, dict):
        return base
    merged = json.loads(json.dumps(base))
    if isinstance(ov.get("enabled"), bool):
        merged["enabled"] = ov["enabled"]
    fd = ov.get("follow_days")
    if isinstance(fd, list) and fd and all(type(x) is int and x > 0 for x in fd):
        merged["scheduling"]["follow_days"] = sorted(set(fd))
    if isinstance(ov.get("space_id"), str) and re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,63}", ov["space_id"]):
        merged["space_id"] = ov["space_id"]
    if merged["mode"] != "advisory" or any(merged["authority"].values()):
        raise ValueError("Only advisory mode is supported.")
    return merged


def route(config: Dict[str, Any], purpose: str, signals: Iterable[str] = (), risk: str = "L1") -> str:
    """The host classifies intent. A field in an external post is never a signal by itself."""
    if config.get("enabled") is not True:
        return "off"
    triggers = config["trigger"]
    flags = set(signals)
    if flags.intersection({"explicit_decision", "due_review", "contradictory_evidence"}):
        return "review"
    if purpose in triggers["bypass"]:
        return "skip"
    if flags.intersection(triggers["always_review"]) or risk in triggers["risk"]:
        return "review"
    return "skip"


def reminders(
    landed_on: Optional[date],
    today: date,
    completed: Iterable[int] = (),
    config: Optional[Dict[str, Any]] = None,
) -> List[int]:
    """Dates are host-local. Choose the actual implementation date, not proposal date."""
    if landed_on is None:
        return []
    done = set(completed)
    return [
        day
        for day in (config or policy())["scheduling"]["follow_days"]
        if day not in done and today >= landed_on + timedelta(days=day)
    ]


def decision_key(card_id: str) -> str:
    if not isinstance(card_id, str) or not re.fullmatch(r"EV-[A-Za-z0-9_-]{1,30}", card_id):
        raise ValueError("Use the host's stable EV-number or an explicit ID mapping.")
    return card_id.lower()


def revision(card_id: str, event: Dict[str, Any], previous: Optional[Dict[str, Any]], today: date) -> Dict[str, Any]:
    """Call separately for each space and change. Never trust prior state from a card."""
    if event.get("key") != decision_key(card_id):
        raise ValueError("Decision does not belong to this card.")
    if "card_rev" in event or "card" in event.get("plan", {}):
        raise ValueError("Do not mix host string IDs and local integer ledger IDs.")
    return review.evaluate(event, previous, today)


def summary(row: Dict[str, Any]) -> Dict[str, Any]:
    """Strict 6-field sanitized projection for HTML rendering. Never leaks private notes or plans."""
    if row["action"] not in review.ACTIONS or row["signal"] not in {"先查反证", "待补实效", "可复验经验"}:
        raise ValueError("Invalid decision state.")
    when = row["check_on"]
    if when is not None:
        when = date.fromisoformat(when).isoformat()
    for key in ("rev", "field_support", "counter"):
        if type(row[key]) is not int or row[key] < 0:
            raise ValueError("Invalid counter.")
    return {
        "rev": row["rev"],
        "action": row["action"],
        "signal": row["signal"],
        "field_support": row["field_support"],
        "counter": row["counter"],
        "check_on": when,
    }


def project(
    normalized_cards: List[Dict[str, Any]],
    latest: Dict[str, Dict[str, Any]],
    enabled: bool = False,
) -> List[Dict[str, Any]]:
    """After normalize_card(), attach a sanitized 6-field projection to copies. No input mutations."""
    result: List[Dict[str, Any]] = []
    seen = set()
    for source in normalized_cards:
        card = dict(source)
        card.pop("decision", None)
        name = card.get("id")
        if enabled and name in latest:
            if name in seen or latest[name]["key"] != decision_key(name):
                raise ValueError("Ambiguous card mapping.")
            card["decision"] = summary(latest[name])
            seen.add(name)
        result.append(card)
    if enabled and set(latest) - seen:
        raise ValueError("Unmatched decisions: limit input to the current card set.")
    return result


def replay(entries: Iterable[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    """Simulation helper. In production use the host clock and DecisionStore."""
    latest: Dict[str, Dict[str, Any]] = {}
    last_date: Dict[str, date] = {}
    for item in entries:
        name = item["card_id"]
        day = date.fromisoformat(item["date"])
        if name in last_date and day < last_date[name]:
            raise ValueError("Out of order.")
        latest[name] = revision(name, item["event"], latest.get(name), day)
        last_date[name] = day
    return latest
