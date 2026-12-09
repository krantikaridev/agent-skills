#!/usr/bin/env bash
# Block tool calls that touch a protected path, and heavy commands outside a booked window.
# Wire this to the harness hook that runs before a tool call. Exit 0 allows. Exit 2 blocks.
set -euo pipefail

ROOT=$(git rev-parse --show-toplevel)
event=$(cat || true)

first_word() {
  local file=$1 line
  [[ -f "$file" ]] || return 0
  while IFS= read -r line || [[ -n "$line" ]]; do
    line=${line%%#*}
    line=${line#"${line%%[![:space:]]*}"}
    line=${line%"${line##*[![:space:]]}"}
    [[ -z "$line" ]] && continue
    printf '%s\n' "$line"
    return 0
  done < "$file"
}

each_entry() {
  local file=$1 line
  [[ -f "$file" ]] || return 0
  while IFS= read -r line || [[ -n "$line" ]]; do
    line=${line%%#*}
    line=${line#"${line%%[![:space:]]*}"}
    line=${line%"${line##*[![:space:]]}"}
    [[ -z "$line" || "$line" == "<"* ]] && continue
    printf '%s\n' "$line"
  done < "$file"
}

while IFS= read -r fragment; do
  [[ -z "$fragment" ]] && continue
  if [[ "$event" == *"$fragment"* ]]; then
    printf '%s\n' "blocked: protected path ${fragment}" >&2
    exit 2
  fi
done < <(each_entry "$ROOT/scripts/checks/protected-paths.txt")

window=$(first_word "$ROOT/scripts/checks/window.txt" || true)
if [[ "$window" != "open" ]]; then
  while IFS= read -r cmd; do
    [[ -z "$cmd" ]] && continue
    if [[ "$event" == *"$cmd"* ]]; then
      printf '%s\n' "blocked: ${cmd} outside a booked window" >&2
      exit 2
    fi
  done < <(each_entry "$ROOT/scripts/checks/heavy-commands.txt")
fi

exit 0
