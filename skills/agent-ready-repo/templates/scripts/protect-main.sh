#!/usr/bin/env bash
# Apply branch protection to main, or print the GitHub API call.
set -euo pipefail

usage() {
  cat <<'EOF'
usage: protect-main.sh [--dry-run|--apply] --repo owner/name [--reviews <n>] [--linear-history]

Dry-run is the default: print the branch-protection call and do not change the repository.
--apply sends PUT repos/<owner>/<name>/branches/main/protection.
--reviews is how many approving reviews to require, from 0 to 6. The default is 0.
--linear-history also requires a linear history. The default leaves that off.

Require a pull request and the status check ci.
Do not allow force-pushes or deletion. Enforce the rules for administrators.
Uses the caller's gh authentication. Does not take a token.
EOF
}

die() {
  local code=$1
  shift
  printf '%s\n' "$*" >&2
  exit "$code"
}

MODE=dry-run
MODE_SET=0
REPO=
LINEAR=0
REVIEWS=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --dry-run)
      [[ "$MODE_SET" -eq 1 ]] && die 2 "error: pass only one of --dry-run or --apply"
      MODE=dry-run
      MODE_SET=1
      shift
      ;;
    --apply)
      [[ "$MODE_SET" -eq 1 ]] && die 2 "error: pass only one of --dry-run or --apply"
      MODE=apply
      MODE_SET=1
      shift
      ;;
    --repo)
      [[ $# -ge 2 && "$2" != --* ]] || die 2 "error: --repo needs owner/name"
      REPO=$2
      shift 2
      ;;
    --linear-history)
      LINEAR=1
      shift
      ;;
    --reviews)
      [[ $# -ge 2 && "$2" != --* ]] || die 2 "error: --reviews must be an integer from 0 to 6"
      REVIEWS=$2
      shift 2
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      die 2 "error: unknown argument $1"
      ;;
  esac
done

[[ -n "$REPO" ]] || die 2 "error: --repo is required"
[[ "$REPO" =~ ^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$ ]] || die 2 "error: --repo must be owner/name"
owner=${REPO%%/*}
name=${REPO#*/}
[[ "$owner" != .* && "$name" != .* && "$name" != */* ]] || die 2 "error: --repo must be owner/name"
# Compare the text only. A numeric test wraps past 2^64 and would accept a huge value.
[[ "$REVIEWS" =~ ^[0-6]$ ]] || die 2 "error: --reviews must be an integer from 0 to 6"
command -v gh >/dev/null 2>&1 || die 1 "error: gh is not on PATH. This script uses the caller's gh authentication and does not take a token."

linear=false
if [[ "$LINEAR" -eq 1 ]]; then
  linear=true
fi

body=$(cat <<EOF
{
  "required_status_checks": {
    "strict": false,
    "contexts": ["ci"]
  },
  "enforce_admins": true,
  "required_pull_request_reviews": {
    "required_approving_review_count": ${REVIEWS}
  },
  "restrictions": null,
  "required_linear_history": ${linear},
  "allow_force_pushes": false,
  "allow_deletions": false
}
EOF
)

endpoint="repos/${REPO}/branches/main/protection"
printf 'mode: %s\n' "$MODE"
printf 'call:'
printf ' %q' gh api --method PUT "$endpoint" --input -
printf '\n'
printf 'body: %s\n' "$body"
if [[ "$MODE" == "apply" ]]; then
  printf '%s' "$body" | gh api --method PUT "$endpoint" --input -
fi
