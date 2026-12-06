#!/usr/bin/env bash
# Fail when a name in .github/client-terms.txt appears in another tracked file.
set -euo pipefail

ROOT=$(git rev-parse --show-toplevel)
cd "$ROOT" || exit 1
terms=$ROOT/.github/client-terms.txt
if [[ ! -f "$terms" ]]; then
  printf '%s\n' "missing .github/client-terms.txt" >&2
  exit 1
fi

trim() {
  local s=$1
  s=${s#"${s%%[![:space:]]*}"}
  s=${s%"${s##*[![:space:]]}"}
  printf '%s' "$s"
}

failed=0
found_term=0
while IFS= read -r raw || [[ -n "$raw" ]]; do
  raw=${raw%$'\r'}
  term=$(trim "$raw")
  [[ -z "$term" || "$term" == \#* ]] && continue
  found_term=1
  while IFS= read -r -d '' path || [[ -n "${path:-}" ]]; do
    [[ -z "${path:-}" ]] && continue
    [[ "$path" == ".github/client-terms.txt" ]] && continue
    if grep -F -I -i -n -e "$term" -- "$path" >&2; then
      printf '%s\n' "client term found: ${term}" >&2
      failed=1
    fi
  done < <(git ls-files -z)
done < "$terms"

if [[ "$failed" -ne 0 ]]; then
  exit 1
fi
if [[ "$found_term" -eq 0 ]]; then
  printf '%s\n' "no client terms configured"
fi
