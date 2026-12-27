#!/usr/bin/env bash
# Compare a profile's CPU, RAM, login items and LaunchAgents with config/profile-budget.conf.
# Exit non-zero and name each field that is over budget. --record writes input/profile-baseline.txt.
set -euo pipefail

ROOT=$(git rev-parse --show-toplevel)
cd "$ROOT"
record=0
if [[ "${1:-}" == "--record" ]]; then
  record=1
fi

budget=${PROFILE_BUDGET:-$ROOT/config/profile-budget.conf}

trim() {
  local s=$1
  s=${s#"${s%%[![:space:]]*}"}
  s=${s%"${s##*[![:space:]]}"}
  printf '%s' "$s"
}

budget_value() {
  local want=$1 line key value
  [[ -f "$budget" ]] || return 0
  while IFS= read -r line || [[ -n "$line" ]]; do
    line=${line%%#*}
    line=$(trim "$line")
    [[ -z "$line" || "$line" != *"="* ]] && continue
    key=$(trim "${line%%=*}")
    value=$(trim "${line#*=}")
    if [[ "$key" == "$want" ]]; then
      printf '%s' "$value"
      return 0
    fi
  done < "$budget"
}

cpu_fallback=
ram_fallback=
login_fallback=
agent_fallback=
if [[ "$(uname -s)" == "Darwin" ]]; then
  cpu_fallback=$(sysctl -n hw.ncpu 2>/dev/null || true)
  ram_bytes=$(sysctl -n hw.memsize 2>/dev/null || true)
  if [[ -n "$ram_bytes" ]]; then
    ram_fallback=$((ram_bytes / 1048576))
  fi
  if [[ -d "${HOME:-}/Library/LaunchAgents" ]]; then
    agent_fallback=$(find "${HOME}/Library/LaunchAgents" -maxdepth 1 -type f | wc -l | tr -d '[:space:]')
  fi
fi

cpu=${MEASURE_CPU:-$cpu_fallback}
ram=${MEASURE_RAM_MB:-$ram_fallback}
login=${MEASURE_LOGIN_ITEMS:-$login_fallback}
agents=${MEASURE_LAUNCH_AGENTS:-$agent_fallback}

if [[ -n "${LAUNCH_AGENTS_DIR:-}" && -d "$LAUNCH_AGENTS_DIR" ]]; then
  agents=$(find "$LAUNCH_AGENTS_DIR" -maxdepth 1 -type f | wc -l | tr -d '[:space:]')
fi
if [[ -n "${LOGIN_ITEMS_FILE:-}" && -f "$LOGIN_ITEMS_FILE" ]]; then
  login=$(grep -c -v -e '^#' -e '^$' "$LOGIN_ITEMS_FILE" || true)
fi

baseline=input/profile-baseline.txt
if [[ "$record" -eq 1 ]]; then
  mkdir -p input
  {
    printf '%s\n' "# Resource baseline recorded for this profile. Not a secret."
    printf '%s\n' "cpu_count=${cpu:-unmeasured}"
    printf '%s\n' "ram_mb=${ram:-unmeasured}"
    printf '%s\n' "login_items=${login:-unmeasured}"
    printf '%s\n' "launch_agents=${agents:-unmeasured}"
  } > "$baseline"
  printf '%s\n' "recorded ${baseline}"
fi

over=0
compare() {
  local label=$1 have=$2 limit=$3
  if [[ -z "$have" || "$have" == "unmeasured" || -z "$limit" ]]; then
    printf '%s\n' "unmeasured: ${label}"
    return 0
  fi
  if [[ "$have" -gt "$limit" ]]; then
    printf '%s\n' "over budget: ${label} ${have} > ${limit}" >&2
    over=1
  else
    printf '%s\n' "within budget: ${label} ${have} <= ${limit}"
  fi
}

compare cpu_count "$cpu" "$(budget_value cpu_count_max)"
compare ram_mb "$ram" "$(budget_value ram_mb_max)"
compare login_items "$login" "$(budget_value login_items_max)"
compare launch_agents "$agents" "$(budget_value launch_agents_max)"

if [[ "$over" -ne 0 ]]; then
  printf '%s\n' "stopped: the new profile is over its resource budget." >&2
  exit 1
fi
