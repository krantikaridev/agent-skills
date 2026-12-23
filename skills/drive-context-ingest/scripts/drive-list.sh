#!/usr/bin/env bash
# drive-list.sh <repo>
# List the repository's Drive folder: size and relative path, one per line. Read-only; prints no contents.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
. "$HERE/common.sh"
resolve_repo "${1:-}"
rc lsl "$REMOTE:" | sed -E 's/^ *([0-9-]+) +[0-9-]+ +[0-9:.]+ +(.*)$/\1  \2/' | sort -k2
