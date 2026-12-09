#!/usr/bin/env bash
# Confirm the Mac-wide tools exist. Do not install them, and do not install a copy per profile.
# On any other OS this check skips. Set MAC_SOFTWARE_CHECK=1 to run it anyway.
set -euo pipefail

os_family=${OS_FAMILY:-}
if [[ -z "$os_family" ]]; then
  case "$(uname -s)" in
    Darwin) os_family=mac ;;
    *) os_family=other ;;
  esac
fi
if [[ "$os_family" != "mac" && "${MAC_SOFTWARE_CHECK:-}" != "1" ]]; then
  printf '%s\n' "skip: shared software is checked on macOS"
  exit 0
fi

missing=0
require() {
  local label=$1 path=$2
  if [[ -n "$path" && -x "$path" ]]; then
    printf '%s\n' "mac-wide: ${label} ${path}"
    return 0
  fi
  if [[ -z "$path" ]]; then
    path=$(command -v "$label" 2>/dev/null || true)
  fi
  if [[ -n "$path" && -x "$path" ]]; then
    printf '%s\n' "mac-wide: ${label} ${path}"
    return 0
  fi
  printf '%s\n' "missing: ${label}. It is installed once for the Mac, not per profile." >&2
  missing=1
}

chrome=${CHROME_BIN:-}
if [[ -z "$chrome" && -x "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" ]]; then
  chrome="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
fi
require chrome "$chrome"
require docker "${DOCKER_BIN:-}"
require python3 "${PYTHON_BIN:-}"
require brew "${BREW_BIN:-}"

if [[ "$missing" -ne 0 ]]; then
  exit 1
fi
printf '%s\n' "skip per-profile install"
