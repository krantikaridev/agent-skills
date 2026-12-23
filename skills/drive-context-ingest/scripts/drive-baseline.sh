#!/usr/bin/env bash
# drive-baseline.sh <repo>
# Print the ingest baseline: for each chat label in INGEST-LEDGER.md, the last ingested message
# timestamp, as "<label><TAB><timestamp>". Prints "none" when there is no ledger or no rows.
# A producer exports only material after these timestamps; a consumer uses them to spot duplicates.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
. "$HERE/common.sh"
resolve_repo "${1:-}"
ledger=$(rc cat "$REMOTE:INGEST-LEDGER.md" 2>/dev/null || true)
out=$(printf '%s\n' "$ledger" | awk -F'|' '
  /^\|/ && $2 ~ /[0-9]{4}-[0-9]{2}-[0-9]{2}/ {
    label=$3; ts=$8
    gsub(/^ +| +$/, "", label); gsub(/^ +| +$/, "", ts)
    if (ts ~ /^[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9:]+$/ && ts > last[label]) last[label]=ts
  }
  END { for (l in last) printf "%s\t%s\n", l, last[l] }' | sort)
if [ -n "$out" ]; then printf '%s\n' "$out"; else echo none; fi
