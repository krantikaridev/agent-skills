#!/usr/bin/env bash
# Write one dated drop under input/ and append one ledger line. Idempotent.
# --check prints the path and writes nothing. No secrets.
set -euo pipefail

usage() {
  printf '%s\n' "usage: write-drop.sh --channel <slug> --profile <profile> --source <text> [--check]"
}

CHECK=0
channel=
profile=
source=
while [[ $# -gt 0 ]]; do
  case "$1" in
    -h|--help) usage; exit 0 ;;
    --check) CHECK=1; shift ;;
    --channel) channel=${2:-}; shift 2 ;;
    --profile) profile=${2:-}; shift 2 ;;
    --source) source=${2:-}; shift 2 ;;
    *) printf '%s\n' "unknown argument: $1" >&2; usage >&2; exit 2 ;;
  esac
done

if [[ -z "$channel" || -z "$profile" || -z "$source" ]]; then
  usage >&2
  exit 2
fi
if [[ "$channel" == *"<"* || "$profile" == *"<"* || "$source" == *"<"* ]]; then
  printf '%s\n' "skip drop: placeholder config"
  exit 0
fi
if [[ ! "$channel" =~ ^[A-Za-z0-9._-]+$ ]]; then
  printf '%s\n' "channel must be a slug without spaces" >&2
  exit 2
fi
if [[ -n "${CURRENT_PROFILE:-}" && "$CURRENT_PROFILE" != "$profile" ]]; then
  printf '%s\n' "blocked: profile ${CURRENT_PROFILE} may not read ${channel}" >&2
  exit 2
fi

ROOT=$(git rev-parse --show-toplevel)
cd "$ROOT"
day=$(date -u +%Y-%m-%d)
drop="input/${day} - ${channel}.md"

if [[ "$CHECK" -eq 1 ]]; then
  printf '%s\n' "check: ${drop} profile ${profile} source ${source}"
  exit 0
fi

mkdir -p input/processed
if [[ ! -f "$drop" ]]; then
  printf '%s\n' "# Drop ${day} ${channel}" "Read profile: ${profile}" "Source: ${source}" "" > "$drop"
fi
ledger=input/processed/LEDGER.md
line="${day} | ${source} | drop written | ${drop}"
if [[ ! -f "$ledger" ]]; then
  printf '%s\n' "# Ledger. One line: date, source, what it implied, where it went." > "$ledger"
fi
if ! grep -F -x -q -e "$line" "$ledger"; then
  printf '%s\n' "$line" >> "$ledger"
fi
printf '%s\n' "wrote ${drop}"
