#!/usr/bin/env bash
# Ingest WhatsApp routes into today's dated drops. Config: config/whatsapp-drop/routes.conf.
# One line: group | channel-slug | profile-that-may-read. A <placeholder> line is skipped.
# Override the config path with WHATSAPP_ROUTES. No secrets.
set -euo pipefail

ROOT=$(git rev-parse --show-toplevel)
cd "$ROOT"
routes=${WHATSAPP_ROUTES:-$ROOT/config/whatsapp-drop/routes.conf}
args=()
if [[ "${1:-}" == "--check" ]]; then
  args=(--check)
fi

trim() {
  local s=$1
  s=${s#"${s%%[![:space:]]*}"}
  s=${s%"${s##*[![:space:]]}"}
  printf '%s' "$s"
}

if [[ ! -f "$routes" ]]; then
  printf '%s\n' "skip whatsapp drop: missing ${routes}"
  exit 0
fi

found=0
while IFS= read -r raw || [[ -n "$raw" ]]; do
  line=${raw%%#*}
  line=$(trim "$line")
  [[ -z "$line" ]] && continue
  IFS='|' read -r group channel profile <<< "$line"
  group=$(trim "$group")
  channel=$(trim "$channel")
  profile=$(trim "$profile")
  [[ -z "$group" || -z "$channel" || -z "$profile" ]] && continue
  if [[ "$group" == *"<"* || "$channel" == *"<"* || "$profile" == *"<"* ]]; then
    printf '%s\n' "skip whatsapp route: placeholder"
    continue
  fi
  found=1
  bash "$ROOT/scripts/drops/write-drop.sh" ${args[@]+"${args[@]}"} --channel "$channel" --profile "$profile" --source "whatsapp/${group}"
done < "$routes"

if [[ "$found" -eq 0 ]]; then
  printf '%s\n' "no whatsapp routes configured"
fi
