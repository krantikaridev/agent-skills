#!/usr/bin/env bash
# drive-archive.sh <repo> <YYYY-MM-DD> <chat-label> <ingested-by> <last-message-timestamp>
# After a day's material is ingested: move incoming/<date> to archive/<date> inside the same Drive folder
# and add a row to INGEST-LEDGER.md. The timestamp is "YYYY-MM-DD HH:MM:SS", the last ingested message of
# that chat; it becomes the baseline for the next incremental run. Never deletes anything outside the move.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
. "$HERE/common.sh"
resolve_repo "${1:-}"
DATE=${2:-}; LABEL=${3:-}; BY=${4:-}; TS=${5:-}
check_date "$DATE"
[ -n "$LABEL" ] && [ -n "$BY" ] || die "chat label and ingested-by are required"
case "$LABEL$BY" in *'|'*) die "label and ingested-by must not contain '|'";; esac
[[ "$TS" =~ ^20[0-9]{2}-[0-9]{2}-[0-9]{2}\ [0-9]{2}:[0-9]{2}:[0-9]{2}$ ]] || die "timestamp must look like 'YYYY-MM-DD HH:MM:SS'"

stats=$({ rc lsl "$REMOTE:${CHANNEL_PREFIX}incoming/$DATE" 2>/dev/null || true; } | awk '{n++; s+=$1} END {print n+0, s+0}')
FILES=${stats% *}; BYTES=${stats#* }
[ "$FILES" -gt 0 ] || die "incoming/$DATE is empty or missing"

rc move "$REMOTE:${CHANNEL_PREFIX}incoming/$DATE" "$REMOTE:${CHANNEL_PREFIX}archive/$DATE" --delete-empty-src-dirs

TMP=$(mktemp); NEW=$(mktemp)
trap 'rm -f "$TMP" "$NEW"' EXIT
rc cat "$REMOTE:INGEST-LEDGER.md" > "$TMP" 2>/dev/null || true
if [ ! -s "$TMP" ]; then
  cat > "$TMP" <<'HDR'
# Ingest ledger

| Date range | Chat label | Files | Bytes | Ingested on | Ingested by | Last message timestamp (baseline) |
|---|---|---|---|---|---|---|
HDR
fi
ROW="| $DATE | $LABEL | $FILES | $BYTES | $(date +%Y-%m-%d) | $BY | $TS |"
# Insert after the last row of the first table so later sections stay where they are.
awk -v row="$ROW" '
  { lines[NR]=$0 }
  END {
    last=0; started=0
    for (i=1; i<=NR; i++) {
      if (lines[i] ~ /^\|/) { started=1; last=i }
      else if (started) break
    }
    if (!last) last=NR
    for (i=1; i<=NR; i++) { print lines[i]; if (i==last) print row }
  }' "$TMP" > "$NEW"
rc copyto "$NEW" "$REMOTE:INGEST-LEDGER.md"
echo "archived $DATE: $FILES files, $BYTES bytes; ledger baseline for '$LABEL' is $TS"
