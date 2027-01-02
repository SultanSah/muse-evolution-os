#!/usr/bin/env bash
# Muse Evolution OS · Native Zero-Token L1 Runtime Diff Hatch Hook
# Runs `watch_runtime_diff.py --run --quiet-noop --exit-code-on-change` locally
# (0 LLM / token usage). Exits via `$HATCH_HOOK_RUNTIME`'s `silent` when idle,
# and calls `wake` ONLY on verified P0/L1 runtime changes (with cooldown dedup
# and 5-consecutive-failure self-reporting).
#
# Standalone dry-run outside Hatch runtime:
#   HATCH_HOOK_DRY_RUN=1 bash ops/muse-hook/evolution-l1-hook.sh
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
try:
    d = json.loads(sys.argv[2])
except Exception:
    d = {"raw": sys.argv[2]}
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
try:
    p = json.loads(sys.argv[2])
except Exception:
    p = {"raw": sys.argv[2]}
print(json.dumps({"action": "wake", "reason": sys.argv[1], "payload": p}, ensure_ascii=False))
PY
    exit 0
  }
  log() { :; }
fi

BASE_DIR="${EVOLUTION_OS_DIR:-$HOME/workspace/evolution-os}"
WATCH_SCRIPT="${EVOLUTION_WATCH_SCRIPT:-$BASE_DIR/scripts/watch_runtime_diff.py}"
STATE_DIR="${EVOLUTION_HOOK_STATE_DIR:-$HOME/hooks/state}"
FAIL_FILE="$STATE_DIR/evolution-l1-fail-count"
LAST_WAKE_FILE="$STATE_DIR/evolution-l1-last-wake"
COOLDOWN_SECS="${EVOLUTION_WAKE_COOLDOWN_SECS:-300}"
mkdir -p "$STATE_DIR"

if [[ ! -f "$WATCH_SCRIPT" ]]; then
  silent "watch_runtime_diff.py not installed yet" "{\"script\":\"$WATCH_SCRIPT\"}"
fi

MODE_FLAG="--run"
if [[ "${HATCH_HOOK_DRY_RUN:-0}" == "1" ]]; then
  MODE_FLAG="--dry-run"
fi

WATCH_ARGS=("$MODE_FLAG" --base-dir "$BASE_DIR" --quiet-noop --exit-code-on-change)
if [[ -n "${EVOLUTION_HOME_DIR:-}" ]]; then
  WATCH_ARGS+=(--home-dir "$EVOLUTION_HOME_DIR")
fi

set +e
OUT="$(python3 "$WATCH_SCRIPT" "${WATCH_ARGS[@]}" 2>/dev/null)"
RC=$?
set -e

# Exit 0 = NOOP (zero token cost)
if [[ "$RC" -eq 0 ]]; then
  if [[ "${HATCH_HOOK_DRY_RUN:-0}" != "1" ]]; then
    echo 0 > "$FAIL_FILE"
  fi
  silent "L1 runtime baseline unchanged (NOOP, zero token cost)" "{\"status\":\"NOOP\"}"
fi

# Non-0 and non-2 = execution error; self-report after 5 consecutive failures
if [[ "$RC" -ne 2 ]]; then
  if [[ "${HATCH_HOOK_DRY_RUN:-0}" == "1" ]]; then
    silent "dry-run: L1 runtime diff exited with error" "{\"exit_code\":$RC}"
  fi
  FAILS="$(( $(cat "$FAIL_FILE" 2>/dev/null || echo 0) + 1 ))"
  echo "$FAILS" > "$FAIL_FILE"
  if [[ "$FAILS" -ge 5 ]]; then
    echo 0 > "$FAIL_FILE"
    wake "Muse 进化中枢 L1 自省钩子连续 ${FAILS} 次运行异常，请运行 scripts/doctor.py 排查" "{\"consecutive_failures\":$FAILS,\"exit_code\":$RC}"
  fi
  silent "L1 runtime diff transient error" "{\"consecutive_failures\":$FAILS,\"exit_code\":$RC}"
fi

if [[ "${HATCH_HOOK_DRY_RUN:-0}" != "1" ]]; then
  echo 0 > "$FAIL_FILE"
fi

SUMMARY_JSON="$(HOOK_OUT="$OUT" python3 - <<'PY'
import json, os, sys
try:
    d = json.loads(os.environ.get("HOOK_OUT", ""))
except Exception:
    print(json.dumps({"event_id": "UNKNOWN", "p0_count": 0, "l1_count": 0, "changed_keys": [], "fingerprint": "parse_err"}))
    sys.exit(0)
s = d.get("summary", {})
keys = [c.get("rel_key", "") for c in d.get("changes", [])][:12]
ev_id = d.get("event_id", "")
p0_cnt = s.get("p0_count", 0)
l1_cnt = s.get("l1_capability_count", 0)
# 指纹严禁包含时间戳型 ev_id，否则 300s 重复唤醒冷却永远无法命中
fp = f"{p0_cnt}:{l1_cnt}:" + ",".join(sorted(keys))
print(json.dumps({
    "event_id": ev_id,
    "p0_count": p0_cnt,
    "l1_count": l1_cnt,
    "event_file": d.get("event_file", ""),
    "changed_keys": keys,
    "fingerprint": fp,
}, ensure_ascii=False))
PY
)"

FP="$(HOOK_SUMMARY="$SUMMARY_JSON" python3 - <<'PY'
import json, os
print(json.loads(os.environ.get("HOOK_SUMMARY", "{}")).get("fingerprint", ""))
PY
)"
NOW_SEC="$(date +%s)"
if [[ -f "$LAST_WAKE_FILE" ]]; then
  IFS='|' read -r PREV_TS PREV_FP < "$LAST_WAKE_FILE" || true
  if [[ "$PREV_FP" == "$FP" && $(( NOW_SEC - ${PREV_TS:-0} )) -lt "$COOLDOWN_SECS" ]]; then
    silent "duplicate L1 wake suppressed within cooldown window" "$SUMMARY_JSON"
  fi
fi

if [[ "${HATCH_HOOK_DRY_RUN:-0}" == "1" ]]; then
  silent "dry-run: L1 changes detected (would wake Muse)" "$SUMMARY_JSON"
fi

echo "${NOW_SEC}|${FP}" > "$LAST_WAKE_FILE"
log "L1 runtime diff detected actionable changes" "$SUMMARY_JSON"
wake "Muse 进化中枢 L1 自省检测到运行时更新（P0/L1），请审阅并决定是否建卡" "$SUMMARY_JSON"
