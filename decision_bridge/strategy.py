"""Read-only daily and weekly decision review agenda for one host space. Never schedules jobs."""
from __future__ import annotations

from datetime import date, timedelta
import json
from typing import Any, Dict, Iterable, List

from .bridge import decision_key, reminders


def agenda(
    config: Dict[str, Any],
    rows: Iterable[Dict[str, Any]],
    today: date,
    weekly: bool = False,
    handled: Iterable[str] = (),
) -> List[Dict[str, str]]:
    """rows: latest decision + trusted host metadata. handled: acknowledged private task IDs."""
    if config.get("enabled") is not True:
        return []
    if config.get("mode") != "advisory" or any(config.get("authority", {}).values()):
        raise ValueError("This planner only supports advisory mode.")
    handled_set = set(handled)
    jobs: List[Dict[str, str]] = []
    seen = set()
    for item in rows:
        card = item["card_id"]
        space, change = item["space_id"], item["change_id"]
        row = item["latest"]
        if row["key"] != decision_key(card) or not all(isinstance(v, str) and v.strip() for v in (space, change)):
            raise ValueError("Invalid mapping.")
        ref = (space, card, change)
        if ref in seen:
            raise ValueError("Pass one latest state per decision.")
        seen.add(ref)
        reported = date.fromisoformat(item["revised_on"])
        landed = date.fromisoformat(item["landed_on"]) if item.get("landed_on") else None
        if reported > today or (landed and landed > today):
            raise ValueError("Future observations are not evidence.")
        # Recent means seven local calendar days, counting today.
        if row["closed"] and (not weekly or today - reported >= timedelta(days=7)):
            continue
        reasons: List[str] = []
        if not row["closed"]:
            if row["counter"]:
                reasons.append("counter")
            if item.get("card_changed") is True:
                reasons.append("changed")
            if row.get("check_on") and date.fromisoformat(row["check_on"]) <= today:
                reasons.append("due")
            reasons.extend("D+" + str(d) for d in reminders(landed, today, item.get("completed", ()), config))
        if weekly:
            monday = today - timedelta(days=today.weekday())
            reasons.append("week:" + monday.isoformat())
        for reason in reasons:
            if reason == "changed" and not item.get("card_version"):
                raise ValueError("A changed card requires its current version.")
            suffix: Any = (
                item["card_version"]
                if reason == "changed"
                else landed.isoformat()
                if reason.startswith("D+")
                else row["rev"]
            )
            ident = json.dumps([*ref, reason, suffix], separators=(",", ":"))
            if ident not in handled_set:
                jobs.append({"id": ident, "card_id": card, "change_id": change, "reason": reason})
    return jobs
