#!/usr/bin/env bash
# drive-read.sh <repo> <relative-path>
# Print one file from the repository's Drive folder to standard output. Read-only.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
. "$HERE/common.sh"
resolve_repo "${1:-}"
check_relative "${2:-}"
rc cat "$REMOTE:$2"
