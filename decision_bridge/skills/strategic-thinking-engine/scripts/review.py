"""Evaluate a decision revision. Pure data only, no persistence or action."""
import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path

FIELDS = {"question", "choice", "alternative", "assumption", "measure", "stop", "skill"}
ACTIONS = {"观察", "维持", "调整", "暂停", "撤回", "结束"}


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def text(value):
    check(isinstance(value, str) and 0 < len(value.strip()) <= 500, "每项说明需为 1 至 500 字")
    return value.strip()


def tag(value):
    check(isinstance(value, str) and re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,95}", value),
          "标识请用小写字母、数字、点、下划线或短横线")
    return value


def signal(evidence):
    groups = {e["origin"] for e in evidence}
    field = {e["origin"] for e in evidence if e["kind"] == "field" and e["effect"] == "support"}
    against = {e["origin"] for e in evidence if e["effect"] == "counter"}
    # Later observations can fill a gap, but a contrary observation stays visible.
    latest = {e["origin"]: e["effect"] for e in evidence}
    unclear = {source for source, effect in latest.items() if effect == "unknown"}
    if against:
        label = "先查反证"
    elif unclear or len(field) < 2:
        label = "待补实效"
    else:
        label = "可复验经验"
    return dict(signal=label, sources=len(groups), field_support=len(field),
                counter=len(against), unknown=len(unclear))


def evaluate(event, previous, today):
    """previous is always reloaded from the private journal by the caller."""
    required = {"key", "rev", "action", "reason", "next", "check_on", "evidence"}
    check(isinstance(event, dict) and required <= event.keys() <= required | {"plan", "card_rev", "lesson"},
          "核对决策事件字段")
    key = tag(event["key"])
    rev = event["rev"]
    check(type(rev) is int and rev == (previous["rev"] if previous else 0), "决策版本已改变，请重读")
    if previous:
        check(previous["key"] == key and "plan" not in event, "原始决定不可改写")
        check(not previous["closed"], "已结束，请另建决策并说明关联")
        plan = previous["plan"]
    else:
        raw = event.get("plan")
        check(isinstance(raw, dict) and FIELDS <= raw.keys() <= FIELDS | {"card"}, "首次登记需完整决策基线")
        plan = {k: text(raw[k]) for k in sorted(FIELDS)}
        tag(plan["skill"])
        check(plan["choice"] != plan["alternative"], "首选与备选需不同")
        if "card" in raw:
            check(type(raw["card"]) is int and raw["card"] > 0, "卡号应为正整数")
            plan["card"] = raw["card"]
    check(("card" not in plan and "card_rev" not in event) or
          ("card" in plan and type(event.get("card_rev")) is int and event["card_rev"] >= 0),
          "关联卡片请提供当前 card_rev")
    action = text(event["action"])
    check(action in ACTIONS, "未知决策动作")
    closed = action in ("结束", "撤回")
    when = event["check_on"]
    if closed:
        check(previous and when is None, "仅已登记决策可收束，日期应为 null")
    else:
        check(isinstance(when, str) and date.fromisoformat(when).isoformat() == when and
              date.fromisoformat(when) > today, "应指定未来复核日 YYYY-MM-DD")
    evidence = list(previous["evidence"]) if previous else []
    incoming = event["evidence"]
    check(isinstance(incoming, list) and len(incoming) <= 50, "每次提供 0 到 50 条新增依据")
    fresh = []
    for item in incoming:
        check(isinstance(item, dict) and set(item) == {"origin", "kind", "effect", "observation"},
              "请记录证据家族、类型、方向和实际观察")
        e = dict(origin=tag(item["origin"]), kind=text(item["kind"]),
                 effect=text(item["effect"]), observation=text(item["observation"]))
        check(e["kind"] in ("field", "trial", "reference") and e["effect"] in ("support", "counter", "unknown"),
              "证据类型或方向无效")
        if e not in evidence:
            fresh.append(e)
            evidence.append(e)
    state = signal(evidence)
    if action == "维持":
        check(evidence and state["counter"] == 0 and any(e["effect"] == "support" for e in evidence),
              "依据不足或有反证，先观察、调整或暂停")
    result = dict(key=key, rev=rev + 1, plan=plan, action=action, closed=closed,
                  reason=text(event["reason"]), next=text(event["next"]), check_on=when,
                  evidence=evidence, added=len(fresh), **state)
    if "card" in plan:
        result["card_rev"] = event["card_rev"]
    if "lesson" in event:
        result["lesson"] = text(event["lesson"])
    elif previous and previous.get("lesson") and action == previous["action"]:
        result["lesson"] = previous["lesson"]
    if previous:
        check(fresh or any(previous.get(k) != result.get(k) for k in
                          ("action", "reason", "next", "check_on", "card_rev", "lesson")), "重复记录")
    return result


def parse(raw):
    def unique(pairs):
        row = dict(pairs)
        check(len(row) == len(pairs), "重复字段")
        return row
    check(len(raw) <= 262144, "事件文件过大")
    return json.loads(raw, object_pairs_hook=unique)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("event", type=Path)
    parser.add_argument("--previous", type=Path, help="前一版单条完整决策 JSON")
    args = parser.parse_args()
    try:
        prev = json.loads(args.previous.read_bytes()) if args.previous else None
        result = evaluate(parse(args.event.read_bytes()), prev, date.today())
        sys.stdout.reconfigure(encoding="utf-8")
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (ValueError, TypeError, OSError, KeyError, RecursionError) as exc:
        parser.error(str(exc))
