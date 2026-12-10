#!/usr/bin/env bash
# Shared helpers, sourced by the other scripts. Not run on its own.
#
# Config: a tab-separated file with one row per repository: <repo> <drive-folder-id> <rclone-remote>
# Default path: $XDG_CONFIG_HOME/drive-context-ingest/repos.tsv (or ~/.config/...). Override with DRIVE_INGEST_REPOS.
# The file holds folder ids, so keep it outside git. Lines starting with # are ignored.
# Optional: DRIVE_INGEST_CHANNEL names a subfolder that holds incoming/ and archive/ (default: none, at the folder root).

REPOS_FILE=${DRIVE_INGEST_REPOS:-${XDG_CONFIG_HOME:-$HOME/.config}/drive-context-ingest/repos.tsv}
CHANNEL=${DRIVE_INGEST_CHANNEL:-}
CHANNEL_PREFIX=""
[ -n "$CHANNEL" ] && CHANNEL_PREFIX="${CHANNEL%/}/"

die() { echo "error: $*" >&2; exit 2; }

resolve_repo() {
  local repo=${1:-}
  [ -n "$repo" ] || die "repo name missing"
  [ -f "$REPOS_FILE" ] || die "mapping file not found: $REPOS_FILE"
  local row
  row=$(awk -F'\t' -v r="$repo" '!/^#/ && $1==r {print; exit}' "$REPOS_FILE")
  [ -n "$row" ] || die "repo '$repo' is not in the mapping file"
  FOLDER=$(printf '%s' "$row" | cut -f2)
  REMOTE=$(printf '%s' "$row" | cut -f3)
  [ -n "$FOLDER" ] && [ -n "$REMOTE" ] || die "mapping row for '$repo' needs a folder id and an rclone remote"
}

# Every rclone call is pinned to the repository's folder. Errors still reach stderr; notices do not.
rc() { local sub=$1; shift; rclone "$sub" -q "$@" --drive-root-folder-id "$FOLDER"; }

check_relative() {
  case "$1" in
    ""|/*|*..*) die "path must be relative and stay inside the repository folder" ;;
  esac
}

check_date() {
  [[ "$1" =~ ^20[0-9]{2}-[0-9]{2}-[0-9]{2}$ ]] || die "date must look like YYYY-MM-DD"
}
