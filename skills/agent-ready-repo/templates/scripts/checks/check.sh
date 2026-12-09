#!/usr/bin/env bash
# Lint, format and generated-file checks before commit.
# Puts the project's virtual environment first on PATH so versions match CI.
# Wire as a pre-commit hook. The pre-push hook runs the full test command with the same PATH rule.
set -euo pipefail

ROOT=$(git rev-parse --show-toplevel)
cd "$ROOT"

if [[ -d "$ROOT/.venv/bin" ]]; then
  export PATH="$ROOT/.venv/bin:${PATH}"
fi

if [[ "${1:-}" == "--print-path" ]]; then
  printf '%s\n' "$PATH"
  exit 0
fi

# Fill these with the project's own tools, the binaries in .venv/bin, not a system install.
# Example: lint=(ruff check .)
lint=()
format=()

run_array() {
  local label=$1
  shift
  if [[ $# -eq 0 ]]; then
    printf '%s\n' "skip ${label}: command not set in scripts/checks/check.sh"
    return 0
  fi
  printf '%s\n' "run ${label}"
  "$@"
}

run_array lint ${lint[@]+"${lint[@]}"}
run_array format ${format[@]+"${format[@]}"}

bash scripts/checks/no-large-files.sh
bash scripts/checks/mac-shared-software.sh
bash scripts/checks/profile-budget.sh
bash scripts/generate-codemap.sh --check
bash scripts/check-client-terms.sh
