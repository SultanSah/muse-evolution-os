"""Read-only sensitivity analysis for one variable and comparable linear options."""
import argparse
import json
import sys
from decimal import Decimal
from fractions import Fraction
from itertools import combinations
from pathlib import Path


def require(ok, message):
    if not ok:
        raise ValueError(message)


def invalid_constant(_):
    raise ValueError("不接受非有限值")


def unique(pairs):
    out = {}
    for key, val in pairs:
        require(key not in out, "JSON 字段重复")
        out[key] = val
    return out


def label(value, key):
    require(isinstance(value, str) and 0 < len(value.strip()) <= 160, "缺少或无效的 " + key)
    return value.strip()


def number(value):
    require(type(value) in (int, Decimal), "必须填写有限的 JSON 数字，缺测不可填空或代零")
    val = Decimal(value)
    require(val.is_finite() and len(val.as_tuple().digits) <= 30 and abs(val.as_tuple().exponent) <= 30,
            "只接受有限数且有效位与指数绝对值不超过 30")
    return Fraction(val)


def fmt(f):
    """Emit a terminating decimal when possible. Otherwise retain the exact fraction."""
    rem = f.denominator
    decimals = 0
    while rem % 2 == 0 or rem % 5 == 0:
        rem //= 10 if rem % 10 == 0 else (2 if rem % 2 == 0 else 5)
        decimals += 1
    if rem != 1 or not decimals:
        return str(f)
    digits = str(abs(f.numerator) * 10**decimals // f.denominator).zfill(decimals + 1)
    return ("-" if f < 0 else "") + digits[:-decimals] + "." + digits[-decimals:]


def evaluate(doc):
    required = {"variable", "unit", "direction", "domain", "options"}
    require(isinstance(doc, dict) and required <= doc.keys() <= required | {"probes"}, "核对顶层字段")
    title, unit = label(doc["variable"], "variable"), label(doc["unit"], "unit")
    direction = doc["direction"]
    require(direction in ("min", "max"), "direction 仅支持 min 或 max")
    domain = doc["domain"]
    require(isinstance(domain, list) and len(domain) == 2, "domain 需要下界与上界")
    lo, hi = map(number, domain)
    require(lo < hi, "domain 需要下界小于上界")
    probes = doc.get("probes", [])
    require(isinstance(probes, list) and len(probes) <= 100, "probes 最多 100 个数字")
    points = set(map(number, probes))
    require(all(lo <= x <= hi for x in points), "验证点超出范围")
    options = doc["options"]
    require(isinstance(options, list) and 2 <= len(options) <= 24, "需提供 2 至 24 个候选")
    lines, excluded, pending, seen = {}, [], [], set()
    for row in options:
        require(isinstance(row, dict) and {"name", "eligible"} <= row.keys() <=
                {"name", "eligible", "fixed", "rate", "reason"}, "核对方案字段")
        name = label(row["name"], "name")
        require(name.casefold() not in seen, "方案名称重复")
        seen.add(name.casefold())
        gate = row["eligible"]
        require(type(gate) is bool or gate is None, "eligible 必须为 true、false 或 null")
        if gate is not True:
            (pending if gate is None else excluded).append(
                {"name": name, "reason": label(row.get("reason"), "reason")})
            continue
        lines[name] = (number(row.get("fixed")), number(row.get("rate")))

    result = dict(variable=title, unit=unit, direction=direction, excluded=excluded, pending=pending,
                  eligible=list(lines), limits="仅比较通过约束的方案和这一项指标。待核方案可能改变结论。")
    if len(lines) < 2:
        return dict(result, status="insufficient", switches=[], points=[], intervals=[])
    optimum = min if direction == "min" else max

    def values(x):
        return {k: a + b*x for k, (a, b) in lines.items()}

    def best(x):
        costs = values(x)
        value = optimum(costs.values())
        return [k for k, cost in costs.items() if cost == value]

    cuts = {lo, hi}
    for (left, (a, b)), (_, (c, d)) in combinations(lines.items(), 2):
        if b == d:
            continue
        x = (c-a)/(b-d)
        if lo < x < hi and left in best(x):
            cuts.add(x)
    ordered = sorted(cuts)
    intervals = [{"open": [fmt(x), fmt(y)], "best": best((x+y)/2)}
                 for x, y in zip(ordered, ordered[1:])]
    samples = [{"x": fmt(x), "values": {k: fmt(v) for k, v in values(x).items()}, "best": best(x)}
               for x in sorted(points | cuts)]
    return dict(result, status="conditional" if pending else "compared",
                switches=list(map(fmt, ordered[1:-1])), points=samples, intervals=intervals)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    args = parser.parse_args()
    try:
        require(args.case.is_file() and args.case.stat().st_size <= 262144, "需要不超过 256 KiB 的本地 JSON 文件")
        data = json.loads(args.case.read_text(encoding="utf-8-sig"), object_pairs_hook=unique,
                          parse_float=Decimal, parse_constant=invalid_constant)
        print(json.dumps(evaluate(data), ensure_ascii=False, indent=2))
    except (OSError, ValueError, ArithmeticError, RecursionError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
