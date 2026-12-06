#!/usr/bin/env bash
# Create labels, milestones, one proposed epic per milestone, and the questions that block it.
set -euo pipefail

usage() {
  cat <<'EOF'
usage: bootstrap-tracker.sh [--dry-run|--apply] --repo owner/name --milestones "M0 Foundation,M1 ..." --maintainer <login> [--questions file]

Dry-run is the default: print every gh call and do not change the repository.
It still reads labels, milestones, issues and issue types through gh, so it needs authentication and network.
--apply performs the writes. Re-running skips labels, milestones, issue types and issues that already exist, and skips a relationship that is already linked.

--questions file: one title per line, then " | ", then the milestone that question blocks.
Blank lines and lines starting with # are ignored.

Reads .github/labels.yml next to this script's parent. Uses the caller's gh authentication. Does not take a token.
EOF
}

die() {
  local code=$1
  shift
  printf '%s\n' "$*" >&2
  exit "$code"
}

trim() {
  local s=$1
  s=${s#"${s%%[![:space:]]*}"}
  s=${s%"${s##*[![:space:]]}"}
  printf '%s' "$s"
}

MODE=dry-run
MODE_SET=0
REPO=
MILESTONES=
MAINTAINER=
QUESTIONS=
SEND_TYPE=0
LABELS_FILE=
WORKDIR=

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
    --milestones)
      [[ $# -ge 2 && "$2" != --* ]] || die 2 "error: --milestones needs a comma-separated list"
      MILESTONES=$2
      shift 2
      ;;
    --maintainer)
      [[ $# -ge 2 && "$2" != --* ]] || die 2 "error: --maintainer needs a login"
      MAINTAINER=$2
      shift 2
      ;;
    --questions)
      [[ $# -ge 2 && "$2" != --* ]] || die 2 "error: --questions needs a file"
      QUESTIONS=$2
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

[[ -n "$REPO" && -n "$MILESTONES" && -n "$MAINTAINER" ]] || die 2 "error: --repo, --milestones and --maintainer are required"
[[ "$REPO" =~ ^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$ ]] || die 2 "error: --repo must be owner/name"
owner=${REPO%%/*}
name=${REPO#*/}
[[ "$owner" != .* && "$name" != .* && "$name" != */* ]] || die 2 "error: --repo must be owner/name"
[[ "$MAINTAINER" =~ ^[A-Za-z0-9-]+$ ]] || die 2 "error: --maintainer must be a login, without @"
if [[ -n "$QUESTIONS" && ! -f "$QUESTIONS" ]]; then
  die 2 "error: --questions file not found"
fi

SCRIPT_DIR=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
if [[ ! -f "${SCRIPT_DIR}/../.github/labels.yml" ]]; then
  die 1 "error: ${SCRIPT_DIR}/../.github/labels.yml is missing. Copy the templates first."
fi
LABELS_FILE=$(CDPATH='' cd -- "${SCRIPT_DIR}/../.github" && pwd)/labels.yml

reject_bad() {
  local what=$1 value=$2
  if [[ "$value" == *\"* || "$value" == *\\* || "$value" == *$'\t'* ]]; then
    die 2 "error: ${what} contains a quote, backslash or tab"
  fi
}

WORKDIR=$(mktemp -d)
trap 'rm -rf "$WORKDIR"' EXIT

parse_labels() {
  local line name="" color="" desc=""
  : > "$WORKDIR/labels.tsv"
  flush_label() {
    [[ -z "$name" ]] && return 0
    [[ -n "$color" && -n "$desc" ]] || die 1 "error: label ${name} needs a color and a description"
    [[ "$color" =~ ^[0-9a-fA-F]{6}$ ]] || die 1 "error: label ${name} color must be 6 hex digits"
    [[ ${#desc} -le 100 ]] || die 1 "error: label ${name} description is longer than 100 characters"
    printf '%s\t%s\t%s\n' "$name" "$color" "$desc" >> "$WORKDIR/labels.tsv"
    name=""
    color=""
    desc=""
  }
  while IFS= read -r line || [[ -n "$line" ]]; do
    line=${line%$'\r'}
    case "$line" in
      ""|"#"*) continue ;;
      "- name:"*)
        flush_label
        name=$(trim "${line#- name: }")
        ;;
      "  color:"*)
        color=$(trim "${line#  color: }")
        color=${color#\"}
        color=${color%\"}
        ;;
      "  description:"*)
        desc=$(trim "${line#  description: }")
        desc=${desc#\"}
        desc=${desc%\"}
        ;;
    esac
  done < "$LABELS_FILE"
  flush_label
  [[ -s "$WORKDIR/labels.tsv" ]] || die 1 "error: no labels in ${LABELS_FILE}"
}

parse_wanted_milestones() {
  local item raw
  : > "$WORKDIR/wanted-milestones.txt"
  IFS=',' read -ra raw <<< "$MILESTONES"
  [[ ${#raw[@]} -gt 0 ]] || die 2 "error: --milestones is empty"
  for item in "${raw[@]}"; do
    item=$(trim "$item")
    [[ -n "$item" ]] || die 2 "error: --milestones contains an empty title"
    reject_bad "milestone ${item}" "$item"
    if grep -Fxq -- "$item" "$WORKDIR/wanted-milestones.txt"; then
      die 2 "error: duplicate milestone ${item}"
    fi
    printf '%s\n' "$item" >> "$WORKDIR/wanted-milestones.txt"
  done
}

want_milestone() {
  local title=$1 line
  while IFS= read -r line; do
    [[ "$line" == "$title" ]] && return 0
  done < "$WORKDIR/wanted-milestones.txt"
  return 1
}

parse_questions() {
  local line n=0 trimmed title ms
  : > "$WORKDIR/questions.tsv"
  : > "$WORKDIR/question-titles.txt"
  [[ -n "$QUESTIONS" ]] || return 0
  while IFS= read -r line || [[ -n "$line" ]]; do
    n=$((n + 1))
    line=${line%$'\r'}
    trimmed=$(trim "$line")
    [[ -z "$trimmed" || "$trimmed" == "#"* ]] && continue
    [[ "$trimmed" == *" | "* ]] || die 2 "error: questions line ${n} must be: title | milestone"
    title=$(trim "${trimmed%%" | "*}")
    ms=$(trim "${trimmed#*" | "}")
    [[ -n "$title" && -n "$ms" ]] || die 2 "error: questions line ${n} needs a title and a milestone"
    [[ "$ms" != *" | "* ]] || die 2 "error: questions line ${n} has more than one |"
    reject_bad "questions line ${n}" "${title}${ms}"
    if grep -Fxq -- "$title" "$WORKDIR/question-titles.txt"; then
      die 2 "error: questions line ${n} repeats a title"
    fi
    if ! want_milestone "$ms"; then
      die 2 "error: questions line ${n} blocks milestone \"${ms}\", which is not in --milestones"
    fi
    printf '%s\n' "$title" >> "$WORKDIR/question-titles.txt"
    printf '%s\t%s\n' "$title" "$ms" >> "$WORKDIR/questions.tsv"
  done < "$QUESTIONS"
}

print_call() {
  printf 'call:'
  local arg
  for arg in "$@"; do
    printf ' %q' "$arg"
  done
  printf '\n'
}

run_write() {
  print_call "$@"
  if [[ "$MODE" == "apply" ]]; then
    "$@" >/dev/null
  fi
}

have_label() {
  local name=$1 line
  while IFS= read -r line; do
    [[ "$line" == "$name" ]] && return 0
  done < "$WORKDIR/labels.out"
  return 1
}

have_milestone() {
  local title=$1 line have
  while IFS= read -r line; do
    [[ -z "$line" ]] && continue
    have=${line#*$'\t'}
    [[ "$have" == "$title" ]] && return 0
  done < "$WORKDIR/remote-milestones.tsv"
  return 1
}

milestone_number() {
  local title=$1 line num have
  while IFS= read -r line; do
    [[ -z "$line" ]] && continue
    num=${line%%$'\t'*}
    have=${line#*$'\t'}
    if [[ "$have" == "$title" ]]; then
      printf '%s' "$num"
      return 0
    fi
  done < "$WORKDIR/remote-milestones.tsv"
  printf '<number:%s>' "$title"
}

issue_field() {
  local title=$1 which=$2 line num id rest have
  while IFS= read -r line; do
    [[ -z "$line" ]] && continue
    case "$line" in
      *$'\t'*$'\t'*) ;;
      *) continue ;;
    esac
    num=${line%%$'\t'*}
    rest=${line#*$'\t'}
    id=${rest%%$'\t'*}
    have=${rest#*$'\t'}
    if [[ "$have" == "$title" ]]; then
      if [[ "$which" == "number" ]]; then
        printf '%s' "$num"
      else
        printf '%s' "$id"
      fi
      return 0
    fi
  done < "$WORKDIR/issues.tsv"
  return 1
}

load_labels() {
  print_call gh api --paginate "repos/${REPO}/labels?per_page=100" --jq '.[].name'
  gh api --paginate "repos/${REPO}/labels?per_page=100" --jq '.[].name' > "$WORKDIR/labels.out"
}

load_milestones() {
  print_call gh api --paginate "repos/${REPO}/milestones?state=all&per_page=100" --jq '.[] | [.number, .title] | @tsv'
  gh api --paginate "repos/${REPO}/milestones?state=all&per_page=100" --jq '.[] | [.number, .title] | @tsv' > "$WORKDIR/remote-milestones.tsv"
}

load_issues() {
  print_call gh api --paginate "repos/${REPO}/issues?state=all&per_page=100" --jq '.[] | select(.pull_request | not) | [.number, .id, .title] | @tsv'
  gh api --paginate "repos/${REPO}/issues?state=all&per_page=100" --jq '.[] | select(.pull_request | not) | [.number, .id, .title] | @tsv' > "$WORKDIR/issues.tsv"
}

create_labels() {
  local lname lcolor ldesc
  while IFS=$'\t' read -r lname lcolor ldesc; do
    [[ -z "$lname" ]] && continue
    if have_label "$lname"; then
      echo "skip: label ${lname}"
    else
      run_write gh api --method POST "repos/${REPO}/labels" \
        -f "name=${lname}" \
        -f "color=${lcolor}" \
        -f "description=${ldesc}"
    fi
  done < "$WORKDIR/labels.tsv"
}

create_milestones() {
  local ms
  while IFS= read -r ms; do
    [[ -z "$ms" ]] && continue
    if have_milestone "$ms"; then
      echo "skip: milestone ${ms}"
    else
      run_write gh api --method POST "repos/${REPO}/milestones" \
        -f "title=${ms}" \
        -f state=open \
        -f "description=Milestone ${ms}."
    fi
  done < "$WORKDIR/wanted-milestones.txt"
}

issue_type_spec() {
  case "$1" in
    Epic) printf '%s\t%s' purple "One milestone. Created proposed; no implementation before an explicit yes." ;;
    Story) printf '%s\t%s' green "A user outcome with acceptance criteria." ;;
    Question) printf '%s\t%s' orange "A decision that blocks a milestone." ;;
    Research) printf '%s\t%s' blue "A written investigation. Not implementation." ;;
    Task) printf '%s\t%s' gray "Small tracked work that is not a story." ;;
    Bug) printf '%s\t%s' red "A defect." ;;
    *) return 1 ;;
  esac
}

sync_issue_types() {
  local org=$1 spec color desc line tname tenabled tid found name
  print_call gh api "orgs/${org}/issue-types" --jq '.[] | [.name, (.is_enabled|tostring), (.id|tostring)] | @tsv'
  if ! gh api "orgs/${org}/issue-types" --jq '.[] | [.name, (.is_enabled|tostring), (.id|tostring)] | @tsv' >"$WORKDIR/types.tsv" 2>"$WORKDIR/types.err"; then
    echo "warning: issue-types API failed for org ${org}. Continuing." >&2
    return 0
  fi
  SEND_TYPE=1
  for name in Epic Story Question Research Task Bug; do
    spec=$(issue_type_spec "$name")
    color=${spec%%$'\t'*}
    desc=${spec#*$'\t'}
    found=0
    tenabled=""
    tid=""
    while IFS= read -r line; do
      [[ -z "$line" ]] && continue
      tname=${line%%$'\t'*}
      tenabled=${line#*$'\t'}
      tid=${tenabled#*$'\t'}
      tenabled=${tenabled%%$'\t'*}
      if [[ "$tname" == "$name" ]]; then
        found=1
        break
      fi
    done < "$WORKDIR/types.tsv"
    if [[ "$found" -eq 1 && "$tenabled" == "true" ]]; then
      echo "skip: issue type ${name}"
    elif [[ "$found" -eq 1 ]]; then
      run_write gh api --method PUT "orgs/${org}/issue-types/${tid}" \
        -f "name=${name}" \
        -f "description=${desc}" \
        -f "color=${color}" \
        -F is_enabled=true
    else
      run_write gh api --method POST "orgs/${org}/issue-types" \
        -f "name=${name}" \
        -f "description=${desc}" \
        -f "color=${color}" \
        -F is_enabled=true
    fi
  done
}

probe_org() {
  local org=${REPO%%/*}
  print_call gh api "orgs/${org}" --jq .login
  if gh api "orgs/${org}" --jq .login >"$WORKDIR/org.out" 2>"$WORKDIR/org.err"; then
    sync_issue_types "$org"
  else
    echo "warning: Issue Types are unavailable for user-owned repos (owner ${org}). Continuing." >&2
  fi
}

epic_body() {
  local ms=$1
  cat <<EOF
**Status:** proposed. Do not implement until the maintainer says yes.

## Acceptance criteria

- The "${ms}" row in docs/ROADMAP.md is true.

## Out of scope

- Work that belongs to a later milestone.

## Blocked by

The question issues on this milestone. The blocked-by link is the issue dependency, not this section.
EOF
}

question_body() {
  local title=$1 ms=$2
  cat <<EOF
**Needs:** ${MAINTAINER} to decide. This blocks milestone ${ms}.

## Background

<What the system does today, and why this decision matters.>

## Questions

1. ${title}
   - Options: <a> / <b>
   - Today the system does: <...>

## What happens with the answer

<What changes when this is decided.>

## References

Milestone: ${ms}
EOF
}

create_issue() {
  local title=$1 issue_type=$2 ms=$3 assignee=$4 body=$5
  shift 5
  local ms_num num id line label
  local cmd=()
  if issue_field "$title" number >/dev/null; then
    echo "skip: issue ${title}"
    return 0
  fi
  ms_num=$(milestone_number "$ms")
  if [[ "$MODE" == "apply" && ! "$ms_num" =~ ^[0-9]+$ ]]; then
    die 1 "error: milestone ${ms} has no number after create"
  fi
  cmd=(
    gh api --method POST "repos/${REPO}/issues"
    --jq '[.number, .id] | @tsv'
    -f "title=${title}"
    -f "body=${body}"
    -F "milestone=${ms_num}"
  )
  if [[ "$SEND_TYPE" -eq 1 ]]; then
    cmd+=(-f "type=${issue_type}")
  fi
  for label in "$@"; do
    cmd+=(-f "labels[]=${label}")
  done
  if [[ -n "$assignee" ]]; then
    cmd+=(-f "assignees[]=${assignee}")
  fi
  print_call "${cmd[@]}"
  if [[ "$MODE" == "apply" ]]; then
    line=$("${cmd[@]}")
    num=${line%%$'\t'*}
    id=${line#*$'\t'}
    if [[ ! "$num" =~ ^[0-9]+$ || ! "$id" =~ ^[0-9]+$ ]]; then
      die 1 "error: issue create for ${title} did not return a number and an id"
    fi
  else
    num="<number:${title}>"
    id="<id:${title}>"
  fi
  printf '%s\t%s\t%s\n' "$num" "$id" "$title" >> "$WORKDIR/issues.tsv"
}

create_epics() {
  local ms body
  while IFS= read -r ms; do
    [[ -z "$ms" ]] && continue
    body=$(epic_body "$ms")
    create_issue "Epic: ${ms}" "Epic" "$ms" "" "$body" type:epic status:proposed
  done < "$WORKDIR/wanted-milestones.txt"
}

create_questions() {
  local title ms body
  while IFS=$'\t' read -r title ms; do
    [[ -z "$title" ]] && continue
    body=$(question_body "$title" "$ms")
    create_issue "$title" "Question" "$ms" "$MAINTAINER" "$body" type:question needs:maintainer
  done < "$WORKDIR/questions.tsv"
}

# Formal links use the issue id (the id field), not the issue number:
#   POST repos/{owner}/{repo}/issues/{epic_number}/sub_issues                 {"sub_issue_id": <question id>}
#   POST repos/{owner}/{repo}/issues/{epic_number}/dependencies/blocked_by    {"issue_id": <question id>}
# If either endpoint is missing, warn and continue.
link_unless() {
  local kind=$1 suffix=$2 field=$3 epic_num=$4 q_id=$5
  local endpoint="repos/${REPO}/issues/${epic_num}/${suffix}"
  local ids="" listed=0 json
  case "$epic_num" in
    "<"*) ;;
    *)
      print_call gh api "$endpoint" --jq '.[].id'
      if ids=$(gh api "$endpoint" --jq '.[].id' 2>"$WORKDIR/link.err"); then
        listed=1
      else
        echo "warning: ${suffix} API unavailable for ${REPO} issue ${epic_num}. Continuing." >&2
        listed=0
      fi
      ;;
  esac
  if [[ "$listed" -eq 1 ]] && grep -Fxq -- "$q_id" <<< "$ids"; then
    echo "skip: ${kind} ${q_id} on ${epic_num}"
    return 0
  fi
  if [[ "$q_id" =~ ^[0-9]+$ ]]; then
    json=$(printf '{"%s": %s}' "$field" "$q_id")
  else
    json=$(printf '{"%s": "%s"}' "$field" "$q_id")
  fi
  print_call gh api --method POST "$endpoint" --input -
  printf 'body: %s\n' "$json"
  if [[ "$MODE" == "apply" ]]; then
    if ! printf '%s' "$json" | gh api --method POST "$endpoint" --input - >/dev/null; then
      echo "warning: POST ${endpoint} failed; ${kind} was not set. Continuing." >&2
    fi
  fi
}

link_questions() {
  local title ms epic_num q_id
  while IFS=$'\t' read -r title ms; do
    [[ -z "$title" ]] && continue
    epic_num=$(issue_field "Epic: ${ms}" number) || die 1 "error: missing epic for milestone ${ms}"
    q_id=$(issue_field "$title" id) || die 1 "error: missing question ${title}"
    link_unless "sub-issue" "sub_issues" "sub_issue_id" "$epic_num" "$q_id"
    link_unless "blocked-by" "dependencies/blocked_by" "issue_id" "$epic_num" "$q_id"
  done < "$WORKDIR/questions.tsv"
}

parse_labels
parse_wanted_milestones
parse_questions

command -v gh >/dev/null 2>&1 || die 1 "error: gh is not on PATH. This script uses the caller's gh authentication and does not take a token."

echo "mode: ${MODE}"
load_labels
create_labels
load_milestones
create_milestones
if [[ "$MODE" == "apply" ]]; then
  load_milestones
fi
probe_org
load_issues
create_epics
create_questions
link_questions
