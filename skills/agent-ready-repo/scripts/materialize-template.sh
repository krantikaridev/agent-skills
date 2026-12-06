#!/usr/bin/env bash
# Write the template tree from templates/, or check a directory against it.
set -euo pipefail

usage() {
  cat <<'EOF'
usage: materialize-template.sh <out-dir>
       materialize-template.sh --check <dir>

Copy templates/ to <out-dir>, write TEMPLATE-SOURCE.md, and regenerate docs/CODEMAP.md.
Running it again replaces that tree and leaves an existing .git directory in place.
--check exits non-zero when <dir> differs. The source commit line in TEMPLATE-SOURCE.md may differ.
EOF
}

die() {
  local code=$1
  shift
  printf '%s\n' "$*" >&2
  exit "$code"
}

SCRIPT_DIR=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
SKILL_DIR=$(CDPATH='' cd -- "${SCRIPT_DIR}/.." && pwd)
TEMPLATES=${SKILL_DIR}/templates
ROOT=$(git -C "$SCRIPT_DIR" rev-parse --show-toplevel)

MODE="write"
TARGET=
case "${1:-}" in
  -h|--help)
    usage
    exit 0
    ;;
  --check)
    [[ $# -eq 2 ]] || die 2 "error: --check needs a directory"
    MODE="check"
    TARGET=$2
    ;;
  "")
    die 2 "error: need an output directory or --check"
    ;;
  *)
    [[ $# -eq 1 ]] || die 2 "error: unexpected arguments"
    MODE="write"
    TARGET=$1
    ;;
esac

abs_path() {
  local path=$1
  local parent base
  parent=$(dirname -- "$path")
  base=$(basename -- "$path")
  if [[ ! -d "$parent" ]]; then
    die 2 "error: parent of ${path} does not exist"
  fi
  parent=$(CDPATH='' cd -- "$parent" && pwd)
  printf '%s/%s' "$parent" "$base"
}

source_repo() {
  local url
  url=$(git -C "$ROOT" remote get-url origin)
  url=${url%.git}
  case "$url" in
    *github.com:*) url=${url##*github.com:} ;;
    *github.com/*) url=${url##*github.com/} ;;
  esac
  printf '%s' "$url"
}

build_tree() {
  local dest=$1
  local repo rel sha
  mkdir -p "$dest"
  cp -a "${TEMPLATES}/." "$dest/"
  [[ -f "$dest/scripts/bootstrap-tracker.sh" && -f "$dest/scripts/generate-codemap.sh" ]] || die 1 "error: template scripts were not copied"
  repo=$(source_repo)
  rel=${TEMPLATES#"${ROOT}/"}
  sha=$(git -C "$ROOT" rev-parse HEAD)
  {
    printf '%s\n' "# Template source"
    printf '\n'
    printf '%s\n' "Source repo: ${repo}"
    printf '%s\n' "Source path: ${rel}"
    printf '%s\n' "Source commit: ${sha}"
    printf '\n'
    printf '%s\n' "Generated file. Change the source repository, then run the materialize script again."
  } > "$dest/TEMPLATE-SOURCE.md"
  git -C "$dest" init -q -b main
  git -C "$dest" add --all
  (cd "$dest" && bash scripts/generate-codemap.sh)
  rm -rf "$dest/.git"
}

sync_tree() {
  local src=$1 dest=$2
  mkdir -p "$dest"
  find "$dest" -mindepth 1 -maxdepth 1 ! -name .git -exec rm -rf {} +
  cp -a "${src}/." "$dest/"
}

normalize_source() {
  sed 's/^Source commit: .*/Source commit: <ignored>/' "$1"
}

TARGET=$(abs_path "$TARGET")
case "$TARGET" in
  "$ROOT"|"$ROOT"/*) die 2 "error: the directory must be outside the source repository" ;;
esac

stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT
build_tree "$stage/tree"

if [[ "$MODE" == "check" ]]; then
  if [[ ! -d "$TARGET" ]]; then
    die 1 "error: ${TARGET} is not a directory"
  fi
  if [[ ! -f "$TARGET/TEMPLATE-SOURCE.md" ]]; then
    die 1 "error: TEMPLATE-SOURCE.md is missing"
  fi
  if ! diff -rq -x TEMPLATE-SOURCE.md -x .git "$stage/tree" "$TARGET" >&2; then
    die 1 "error: the directory differs from the generated template"
  fi
  normalize_source "$stage/tree/TEMPLATE-SOURCE.md" > "$stage/built-source.md"
  normalize_source "$TARGET/TEMPLATE-SOURCE.md" > "$stage/target-source.md"
  if ! cmp -s "$stage/built-source.md" "$stage/target-source.md"; then
    diff -u "$stage/target-source.md" "$stage/built-source.md" >&2 || true
    die 1 "error: TEMPLATE-SOURCE.md differs apart from the commit sha"
  fi
else
  sync_tree "$stage/tree" "$TARGET"
fi
