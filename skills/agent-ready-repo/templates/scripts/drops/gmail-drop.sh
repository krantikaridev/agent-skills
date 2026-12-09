#!/usr/bin/env bash
# Ingest one Gmail label into today's dated drop. Config: config/gmail-drop.conf.
# Override the config path with GMAIL_DROP_CONF. No passwords or tokens.
set -euo pipefail

ROOT=$(git rev-parse --show-toplevel)
cd "$ROOT"
conf=${GMAIL_DROP_CONF:-$ROOT/config/gmail-drop.conf}
CHECK=()
if [[ "${1:-}" == "--check" ]]; then
  CHECK=(--check)
fi

trim() {
  local s=$1
  s=${s#"${s%%[![:space:]]*}"}
  s=${s%"${s##*[![:space:]]}"}
  printf '%s' "$s"
}

value_of() {
  local want=$1 line key value
  [[ -f "$conf" ]] || return 1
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
  done < "$conf"
  return 1
}

if [[ ! -f "$conf" ]]; then
  printf '%s\n' "skip gmail drop: missing ${conf}"
  exit 0
fi
label=$(value_of label || true)
channel=$(value_of channel || true)
profile=$(value_of read_profile || true)
if [[ -z "$label" || -z "$channel" || -z "$profile" ]]; then
  printf '%s\n' "skip gmail drop: config is incomplete"
  exit 0
fi
exec bash "$ROOT/scripts/drops/write-drop.sh" --channel "$channel" --profile "$profile" --source "gmail/${label}" ${CHECK[@]+"${CHECK[@]}"}
