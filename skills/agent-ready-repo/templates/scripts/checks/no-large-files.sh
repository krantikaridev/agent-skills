#!/usr/bin/env bash
# Fail when a tracked file is over 1 MiB. Documents and large binaries belong in the Drive folder.
set -euo pipefail

ROOT=$(git rev-parse --show-toplevel)
cd "$ROOT"
limit=1048576
fail=0
while IFS= read -r -d '' path || [[ -n "${path:-}" ]]; do
  [[ -z "${path:-}" || ! -f "$path" ]] && continue
  size=$(wc -c < "$path" | tr -d '[:space:]')
  if [[ "$size" -gt "$limit" ]]; then
    printf '%s\n' "large file: ${path} (${size} bytes). Put documents in the Drive folder." >&2
    fail=1
  fi
done < <(git ls-files -z)
if [[ "$fail" -ne 0 ]]; then
  exit 1
fi
