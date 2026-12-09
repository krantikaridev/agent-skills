#!/usr/bin/env bash
# Prepare the local parts of a new project. --check prints the plan and writes nothing.
# Order is Mac profile, mailbox, browser sign-in, Drive pointer, repository, ingestion, then a prompt for the maintainer.
# Windows is not supported yet. No secrets. Admin work is su <admin-user>, then sudo.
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
profile_path=$(read_value config/profile-script.conf path)
if [[ -n "${PROFILE_SCRIPT:-}" ]]; then
  profile_path=$PROFILE_SCRIPT
fi
admin=0
groups=" $(id -Gn) "
if [[ "$groups" == *" admin "* ]]; then
  admin=1
fi
if [[ "$os_family" != "mac" ]]; then
  note "manual: run step 1 on macOS. This host is ${os_family}."
  note "admin: on that Mac, if the profile is not an admin, su <admin-user>, then sudo."
elif placeholder "$profile_path"; then
  note "manual: set path in config/profile-script.conf to the operator's profile-creation script. It is unset."
elif [[ "$admin" -eq 0 ]]; then
  note "admin: this profile is not an admin. su <admin-user>, then sudo ${profile_path}"
elif [[ "$CHECK" -eq 1 ]]; then
  note "would run: ${profile_path}"
else
  if [[ ! -x "$profile_path" ]]; then
    printf '%s\n' "profile script is not executable: ${profile_path}" >&2
    exit 1
  fi
  "$profile_path"
  note "ran profile script"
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

note "step 3: manual: sign the profile into Chrome. The script does not sign in."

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

note "step 6: ingestion hooks for email, WhatsApp and Drive"
note "template: config/whatsapp-drop/routes.conf"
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
bash scripts/drops/gmail-drop.sh ${drop_args[@]+"${drop_args[@]}"}
bash scripts/drops/whatsapp-drop.sh ${drop_args[@]+"${drop_args[@]}"}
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
