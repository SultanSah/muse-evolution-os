#!/usr/bin/env bash
# Muse Evolution OS · Native Zero-Token Deterministic Guardrails Hatch Hook
# Runs `scripts/checks/guardrails.py` (read-only, zero network, zero token).
# Exits silently on PASS; wakes Muse ONLY when dangerous skill patterns,
# unwaived MCP write flags, or corrupt JSON state are detected.
set -euo pipefail

if [[ -n "${HATCH_HOOK_RUNTIME:-}" && -f "${HATCH_HOOK_RUNTIME}" ]]; then
  # shellcheck disable=SC1090
  source "$HATCH_HOOK_RUNTIME"
else
  silent() {
    local reason="$1"
    local data="${2:-}"
    [[ -n "$data" ]] || data='{}'
    python3 - "$reason" "$data" <<'PY'
import json, sys
try: d = json.loads(sys.argv[2])
except Exception: d = {"raw": sys.argv[2]}
print(json.dumps({"action": "silent", "reason": sys.argv[1], "data": d}, ensure_ascii=False))
PY
    exit 0
  }
  wake() {
    local reason="$1"
    local payload="${2:-}"
    [[ -n "$payload" ]] || payload='{}'
    python3 - "$reason" "$payload" <<'PY'
import json, sys
try: p = json.loads(sys.argv[2])
except Exception: p = {"raw": sys.argv[2]}
print(json.dumps({"action": "wake", "reason": sys.argv[1], "payload": p}, ensure_ascii=False))
PY
    exit 0
  }
  log() { :; }
fi

BASE_DIR="${EVOLUTION_OS_DIR:-$HOME/workspace/evolution-os}"
SKILLS_DIR="${EVOLUTION_SKILLS_DIR:-$HOME/workspace/custom-skills}"
GUARD_SCRIPT="$BASE_DIR/scripts/checks/guardrails.py"
LOCK_SCRIPT="$BASE_DIR/scripts/skill_lock.py"
LOCK_FILE="$BASE_DIR/policy/SKILL_LOCK.json"

if [[ ! -f "$GUARD_SCRIPT" ]]; then
  silent "guardrails.py not installed yet" "{\"script\":\"$GUARD_SCRIPT\"}"
fi

set +e
OUT="$(python3 "$GUARD_SCRIPT" --base-dir "$BASE_DIR" --skills-dir "$SKILLS_DIR" --format json 2>/dev/null)"
RC=$?
SL_OUT='{}'
SL_RC=0
if [[ -f "$LOCK_SCRIPT" && -f "$LOCK_FILE" ]]; then
  SL_OUT="$(python3 "$LOCK_SCRIPT" audit --base-dir "$BASE_DIR" --skills-dir "$SKILLS_DIR" --format json 2>/dev/null)"
  SL_RC=$?
fi
set -e

if [[ "$RC" -eq 0 && "$SL_RC" -eq 0 ]]; then
  silent "deterministic guardrails & skill lock PASS (zero token cost)" "$OUT"
fi

COMBINED="$(GR_OUT="$OUT" SL_OUT="$SL_OUT" GR_RC="$RC" SL_RC="$SL_RC" python3 - <<'PY'
import json, os
try:
    g = json.loads(os.environ.get("GR_OUT", "{}") or "{}")
except Exception:
    g = {"raw": os.environ.get("GR_OUT", "")}
try:
    s = json.loads(os.environ.get("SL_OUT", "{}") or "{}")
except Exception:
    s = {}
alerts = list(g.get("alerts", [])) + list(s.get("alerts", []))
out = {
    "verdict": "ALERTS" if alerts or int(os.environ.get("GR_RC", "0")) != 0 or int(os.environ.get("SL_RC", "0")) != 0 else "PASS",
    "guardrails_verdict": g.get("verdict", "UNKNOWN"),
    "skill_lock_verdict": s.get("verdict", "SKIPPED"),
    "alert_count": len(alerts),
    "alerts": alerts,
    "tampered_skills": s.get("tampered", []),
}
print(json.dumps(out, ensure_ascii=False))
PY
)"

if [[ "${HATCH_HOOK_DRY_RUN:-0}" == "1" ]]; then
  silent "dry-run: guardrails/skill-lock detected alerts (would wake Muse)" "$COMBINED"
fi

log "guardrails or skill-lock detected security/integrity alerts" "$COMBINED"
wake "Muse 进化中枢确定性护栏/防篡改锁巡检发现告警（绝不擅自删除，请向用户汇报待批）" "$COMBINED"
