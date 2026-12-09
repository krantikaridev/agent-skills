#!/usr/bin/env bash
# Ingest the project Drive folder into today's dated drop.
# The folder ID and read profile are the lines in docs/DRIVE.md. Override with DRIVE_DOC.
# No secrets.
set -euo pipefail

ROOT=$(git rev-parse --show-toplevel)
cd "$ROOT"
doc=${DRIVE_DOC:-$ROOT/docs/DRIVE.md}
CHECK=()
if [[ "${1:-}" == "--check" ]]; then
  CHECK=(--check)
fi

trim() {
  local s=$1
  s=${s#"${s%%[![:space:]]*}"}
  s=${s%"${s##*[![:space:]]}"}
  s=${s#\`}
  s=${s%\`}
  s=${s#"${s%%[![:space:]]*}"}
  s=${s%"${s##*[![:space:]]}"}
  printf '%s' "$s"
}

if [[ ! -f "$doc" ]]; then
  printf '%s\n' "skip drive drop: missing ${doc}"
  exit 0
fi

folder_id=
profile=
while IFS= read -r line || [[ -n "$line" ]]; do
  if [[ "$line" == "Folder ID:"* ]]; then
    folder_id=$(trim "${line#Folder ID:}")
  elif [[ "$line" == "Read profile:"* ]]; then
    profile=$(trim "${line#Read profile:}")
  fi
done < "$doc"

if [[ -z "$folder_id" || -z "$profile" ]]; then
  printf '%s\n' "skip drive drop: docs pointer is incomplete"
  exit 0
fi
exec bash "$ROOT/scripts/drops/write-drop.sh" --channel drive --profile "$profile" --source "drive/${folder_id}" ${CHECK[@]+"${CHECK[@]}"}
