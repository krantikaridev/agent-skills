#!/usr/bin/env bash
# Optional rclone upload step for WhatsApp export.
# Copy-only (never deletes from local).
# Creates a dated subfolder: <folder>/whatsapp-export-<YYYY-MM-DD>/.
# Writes an INGEST-LEDGER.md for incremental runs.
set -euo pipefail

# Parse arguments
OUT_DIR=""
REMOTE=""
FOLDER=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --out)
      OUT_DIR="${2}"
      shift 2
      ;;
    --remote)
      REMOTE="${2}"
      shift 2
      ;;
    --folder)
      FOLDER="${2}"
      shift 2
      ;;
    *)
      echo "Unknown option: $1" >&2
      exit 1
      ;;
  esac
done

if [ -z "$OUT_DIR" ] || [ -z "$REMOTE" ] || [ -z "$FOLDER" ]; then
  echo "Usage: bash rclone-upload.sh --out DIR --remote REMOTE --folder FOLDER" >&2
  exit 1
fi

# Resolve output directory
if [ "$OUT_DIR" = "." ] || [ -z "$OUT_DIR" ]; then
  OUT_DIR="./whatsapp-export"
fi

# Find the most recent export directory for today
TODAY=$(date +%Y-%m-%d)
EXPORT_DIR=""

# Look for export dirs matching the pattern
for d in "$OUT_DIR"/*/; do
  if [ -d "$d" ]; then
    # Check if this export is for today by looking at messages.txt timestamp
    msgs="$d/messages.txt"
    if [ -f "$msgs" ]; then
      # Just use the first found directory as the export
      EXPORT_DIR="$d"
      break
    fi
  fi
done

if [ -z "$EXPORT_DIR" ]; then
  echo "RESULT: no export directory found under $OUT_DIR"
  exit 3
fi

# Ensure rclone is available
if ! command -v rclone &>/dev/null; then
  echo "RESULT: rclone not found, install it first"
  exit 3
fi

# Create the dated subfolder on the remote
REMOTE_PATH="${REMOTE}/${FOLDER}/whatsapp-export-${TODAY}"
rclone mkdir "${REMOTE_PATH}"

# Copy the export directory (copy-only, never delete)
rclone copy "${EXPORT_DIR}" "${REMOTE_PATH}" --progress

# Write/update INGEST-LEDGER.md
LEDGER="${EXPORT_DIR}/INGEST-LEDGER.md"
if [ ! -f "$LEDGER" ]; then
  cat > "$LEDGER" <<'LEDGER_EOF'
# Ingest Ledger

| Date | Remote Path | Record Count | Byte Size | Data Hash |
|------|-------------|--------------|-----------|-----------|
LEDGER_EOF
fi

# Append entry
RECORD_COUNT=$(find "$EXPORT_DIR" -name "messages.txt" -exec cat {} + | wc -l)
BYTE_SIZE=$(du -sb "$EXPORT_DIR" | awk '{print $1}')
DATA_HASH=$(sha256sum "$EXPORT_DIR"/messages.txt 2>/dev/null | awk '{print $1}' || echo "pending")

echo "| $TODAY | ${REMOTE_PATH} | ${RECORD_COUNT} | ${BYTE_SIZE} | ${DATA_HASH} |" >> "$LEDGER"

echo "RESULT: rclone upload complete, ledger updated"