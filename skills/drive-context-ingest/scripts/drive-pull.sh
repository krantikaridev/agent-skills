#!/usr/bin/env bash
# drive-pull.sh <repo> <dest-dir>
# Copy every dated folder under incoming/ to <dest-dir>/<date>/. Copy only: nothing is deleted or moved
# on Drive. Prints counts and sizes, never contents. Run drive-archive.sh once the material is ingested.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
. "$HERE/common.sh"
resolve_repo "${1:-}"
DEST=${2:-}
[ -n "$DEST" ] || die "destination directory missing"
mkdir -p "$DEST"
dates=$(rc lsf --dirs-only "$REMOTE:${CHANNEL_PREFIX}incoming" 2>/dev/null | sed 's#/$##' | grep -E '^20[0-9]{2}-[0-9]{2}-[0-9]{2}$' | sort || true)
if [ -z "$dates" ]; then echo "incoming: nothing to ingest"; exit 0; fi
total=0
for d in $dates; do
  rc copy "$REMOTE:${CHANNEL_PREFIX}incoming/$d" "$DEST/$d"
  n=$(find "$DEST/$d" -type f | wc -l | tr -d ' ')
  b=$(find "$DEST/$d" -type f -exec stat -c %s {} + 2>/dev/null || find "$DEST/$d" -type f -exec stat -f %z {} +)
  b=$(printf '%s\n' "$b" | awk '{s+=$1} END {print s+0}')
  if rc lsf --dirs-only "$REMOTE:${CHANNEL_PREFIX}archive" 2>/dev/null | grep -qx "$d/"; then
    echo "warning: archive/$d already exists; check the ledger baseline before ingesting $d again"
  fi
  echo "$d: $n files, $b bytes -> $DEST/$d"
  total=$((total + n))
done
echo "pulled: $total files"
