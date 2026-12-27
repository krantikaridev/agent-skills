#!/usr/bin/env bash
# Block tool calls that touch a protected path, and heavy commands outside a booked window.
# Wire this to the harness hook that runs before a tool call. Exit 0 allows. Exit 2 blocks.
set -euo pipefail

ROOT=$(git rev-parse --show-toplevel)
# Only the parts of the call that name a file or a command. A file's contents are not checked, so editing
# code that mentions a protected name is allowed. A call that cannot be read is blocked.
text=$(python3 -c '
import json, sys
args = json.load(sys.stdin).get("tool_input") or {}
keys = ("command", "file_path", "path", "pattern", "glob", "notebook_path")
print("\n".join(str(args[k]) for k in keys if args.get(k)))
') || { printf '%s\n' "blocked: the tool call could not be read" >&2; exit 2; }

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
  if [[ "$text" =~ (^|[^A-Za-z0-9_])"$fragment" ]]; then
    printf '%s\n' "blocked: protected path ${fragment}" >&2
    exit 2
  fi
done < <(each_entry "$ROOT/scripts/checks/protected-paths.txt")

window=$(first_word "$ROOT/scripts/checks/window.txt" || true)
# "open until 2026-01-31T14:30Z": fixed-width UTC, so comparing the text compares the times.
# Anything else, including a bare "open", counts as closed: a window always ends by itself.
open=0
if [[ "$window" =~ ^open\ until\ ([0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}Z)$ ]]; then
  until=${BASH_REMATCH[1]}
  if [[ "$(date -u +%Y-%m-%dT%H:%MZ)" < "$until" ]]; then
    open=1
  fi
fi
if [[ "$open" -eq 0 ]]; then
  while IFS= read -r cmd; do
    [[ -z "$cmd" ]] && continue
    if [[ "$text" =~ (^|[^A-Za-z0-9_-])"$cmd"([^A-Za-z0-9_-]|$) ]]; then
      printf '%s\n' "blocked: ${cmd} outside a booked window" >&2
      exit 2
    fi
  done < <(each_entry "$ROOT/scripts/checks/heavy-commands.txt")
fi

exit 0
