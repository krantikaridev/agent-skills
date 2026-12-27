#!/usr/bin/env bash
# Prepare the local parts of a new project. --check prints the plan and writes nothing.
# Order is Mac profile, mailbox, browser sign-in, Drive pointer, repository, ingestion, then a prompt for the maintainer.
# Windows is not supported yet. No secrets. Profile creation is sudo -n and never asks for a password.
set -euo pipefail

usage() {
  printf '%s\n' "usage: bootstrap-new-project.sh [--check]"
}

CHECK=0
while [[ $# -gt 0 ]]; do
  case "$1" in
    -h|--help) usage; exit 0 ;;
    --check) CHECK=1; shift ;;
    *) printf '%s\n' "unknown argument: $1" >&2; usage >&2; exit 2 ;;
  esac
done

ROOT=$(git rev-parse --show-toplevel)
cd "$ROOT"

note() {
  printf '%s\n' "$*"
}

trim() {
  local s=$1
  s=${s#"${s%%[![:space:]]*}"}
  s=${s%"${s##*[![:space:]]}"}
  printf '%s' "$s"
}

read_value() {
  local file=$1 want=$2 line key value
  [[ -f "$file" ]] || return 0
  while IFS= read -r line || [[ -n "$line" ]]; do
    line=${line%%#*}
    line=$(trim "$line")
    [[ -z "$line" || "$line" != *"="* ]] && continue
    key=$(trim "${line%%=*}")
    value=$(trim "${line#*=}")
    if [[ "$key" == "$want" ]]; then
      printf '%s' "$value"
      return 0
    fi
  done < "$file"
}

placeholder() {
  [[ -z "$1" || "$1" == *"<"* ]]
}

if [[ -n "${OS_FAMILY:-}" ]]; then
  os_family=$OS_FAMILY
else
  case "$(uname -s)" in
    Darwin) os_family=mac ;;
    MINGW*|MSYS*|CYGWIN*) os_family=windows ;;
    *) os_family=other ;;
  esac
fi

if [[ "$os_family" == "windows" ]]; then
  note "step 1: windows: not yet supported"
  exit 2
fi

note "step 1: mac profile"
note "shared software is installed once for the Mac: Chrome, Docker, one Python, one Homebrew. A new profile does not get its own copy."
heavy=$(read_value config/profile.conf heavy_agents)
if [[ "$heavy" == "yes" ]]; then
  note "heavy agents: opt-in. This profile may run one. The bootstrap does not install Harness or Hermes."
else
  note "heavy agents: off. Harness and Hermes stay off for this profile."
fi
profile_name=$(read_value config/profile.conf name)
profile_script=${PROFILE_CREATE_SCRIPT:-/usr/local/libexec/kaf/kaf-new-profiles.sh}
if placeholder "$profile_name"; then
  shown_name="<profile-name>"
else
  shown_name=$profile_name
fi
note "profile: sudo -n ${profile_script} --apply ${shown_name}"
note "baseline: scripts/checks/profile-budget.sh records CPU, RAM, login items and LaunchAgents, then fails if one is over config/profile-budget.conf."

valid_profile_name() {
  local name=$1
  if [[ "$name" == -* ]]; then
    note "stopped: profile name must not start with a dash."
    return 1
  fi
  if [[ ! "$name" =~ ^[a-z][a-z0-9-]{1,30}$ ]]; then
    note "stopped: profile name must match ^[a-z][a-z0-9-]{1,30}$."
    return 1
  fi
}

if [[ "$os_family" != "mac" ]]; then
  note "run step 1 on macOS. This host is ${os_family}."
elif placeholder "$profile_name"; then
  if [[ "$CHECK" -eq 1 ]]; then
    note "would check Mac-wide software, run the profile command, then record the baseline."
  else
    note "stopped: set name in config/profile.conf"
    exit 1
  fi
elif ! valid_profile_name "$profile_name"; then
  exit 1
elif [[ "$CHECK" -eq 1 ]]; then
  note "would check Mac-wide software, run the profile command, then record the baseline."
else
  if ! bash scripts/checks/mac-shared-software.sh; then
    note "stopped: Mac-wide software is missing. Do not install it inside the profile."
    exit 1
  fi
  if [[ ! -e "$profile_script" ]]; then
    note "stopped: ${profile_script} is missing."
    exit 1
  fi
  if ! sudo -n "$profile_script" --apply "$profile_name"; then
    note "stopped: sudo -n failed. The sudoers rule for profile creation is not installed yet. This script does not ask for a password."
    exit 1
  fi
  note "ran profile command"
  bash scripts/checks/profile-budget.sh --record
  if ! bash scripts/checks/profile-budget.sh; then
    note "stopped: the new profile is over its resource budget."
    exit 1
  fi
fi

note "step 2: gmail account for the profile"
primary=$(read_value config/gmail-account.conf primary)
fallback=$(read_value config/gmail-account.conf fallback)
phone=$(read_value config/gmail-account.conf phone_verified)
if placeholder "$primary"; then
  primary="<org-google-account>"
fi
if placeholder "$fallback"; then
  fallback="<personal-google-account>"
fi
note "primary: ${primary}"
note "fallback: ${fallback}"
note "human-only: phone verification. A person finishes it, then sets phone_verified=yes in config/gmail-account.conf."
if [[ "$CHECK" -eq 0 && "$phone" != "yes" ]]; then
  note "paused: phone verification. Steps 3 to 7 were not run."
  exit 0
fi

note "step 3: Chrome is the Mac-wide install from step 1. Testing uses the shared chrome-testing skill. This script does not install Chrome again."

note "step 4: Drive folder. Create the folder by hand. The placeholder ID lives in docs/DRIVE.md."
if [[ "$CHECK" -eq 0 && ! -f docs/DRIVE.md ]]; then
  mkdir -p docs
  printf '%s\n' "# Documents" "" "Project documents live in one shared Drive folder, not in this repository." "" "Folder ID: \`<drive-folder-id>\`" "" "Read profile: \`<profile-that-may-read>\`" "" > docs/DRIVE.md
  note "created docs/DRIVE.md"
else
  note "keep docs/DRIVE.md"
fi

owner=$(read_value config/new-repo.conf owner)
repo_name=$(read_value config/new-repo.conf name)
template=$(read_value config/new-repo.conf template)
note "step 5: gh repo create ${owner:-<github-owner>}/${repo_name:-<repo-name>} --template ${template:-<template-owner/template-repo>} --private"
if placeholder "$owner" || placeholder "$repo_name" || placeholder "$template"; then
  note "not run: repo owner, name or template is still a placeholder"
elif [[ "$CHECK" -eq 1 ]]; then
  note "would run: gh repo create ${owner}/${repo_name} --template ${template} --private"
elif ! command -v gh >/dev/null 2>&1; then
  note "not run: gh is not on PATH"
elif gh repo view "${owner}/${repo_name}" >/dev/null 2>&1; then
  note "keep repo ${owner}/${repo_name}"
else
  gh repo create "${owner}/${repo_name}" --template "${template}" --private
  note "created repo ${owner}/${repo_name}"
fi

note "step 6: ingestion from the Drive folder in docs/DRIVE.md"
drop_args=()
if [[ "$CHECK" -eq 1 ]]; then
  drop_args=(--check)
else
  mkdir -p input/processed
  ledger=input/processed/LEDGER.md
  if [[ ! -f "$ledger" ]]; then
    printf '%s\n' "# Ledger. One line: date, source, what it implied, where it went." > "$ledger"
    note "created ${ledger}"
  else
    note "keep ${ledger}"
  fi
fi
bash scripts/drops/drive-drop.sh ${drop_args[@]+"${drop_args[@]}"}

note "step 7: after the first drop, run the prompt in docs/prompts/after-first-ingestion.md. It drafts VISION.md, docs/ROADMAP.md and the first milestones for the maintainer to approve."
found_drop=0
if [[ -d input ]]; then
  while IFS= read -r -d '' _drop || [[ -n "${_drop:-}" ]]; do
    [[ -z "${_drop:-}" ]] && continue
    found_drop=1
    break
  done < <(find input -name '* - *.md' -print0)
fi
if [[ "$found_drop" -eq 1 ]]; then
  note "a drop is present. Stop for the maintainer."
else
  note "no drop yet."
fi

if [[ "$CHECK" -eq 1 ]]; then
  note "check: no files written"
fi
note "done"
