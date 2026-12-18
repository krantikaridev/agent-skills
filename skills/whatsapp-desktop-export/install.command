#!/bin/bash
# WhatsApp Desktop -> Google Drive sync for macOS. Double-click to install (or: bash install.command).
# Needs: macOS, WhatsApp Desktop signed in, Google Drive for desktop signed in, Command Line Tools.
# Installs into ~/Library/Application Support/WhatsAppDriveSync and a LaunchAgent that runs every 30 minutes.
# Nothing needs sudo. Undo: uninstall.command.
set -euo pipefail
cd "$(dirname "$0")"
APP="$HOME/Library/Application Support/WhatsAppDriveSync"
LABEL="com.agentskills.wa-drive-sync"
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
INTERVAL="${WA_SYNC_INTERVAL:-1800}"
echo "== WhatsApp -> Google Drive sync: install =="

[ "$(uname)" = "Darwin" ] || { echo "macOS only."; exit 1; }
if ! xcode-select -p >/dev/null 2>&1; then
  echo "Apple Command Line Tools are needed (free). Starting their installer now; run this file again when it finishes."
  xcode-select --install || true; exit 1
fi
[ -d "/Applications/WhatsApp.app" ] || echo "Warning: WhatsApp Desktop not found in /Applications. Install it from the App Store and sign in."

# Find Google Drive for desktop's "My Drive".
DRIVES=()
for d in "$HOME"/Library/CloudStorage/GoogleDrive-*/"My Drive"; do [ -d "$d" ] && DRIVES+=("$d"); done
if [ ${#DRIVES[@]} -eq 0 ]; then
  echo "Google Drive for desktop isn't set up. Install it (google.com/drive/download), sign in, then run this again."; exit 1
fi
MYDRIVE="${DRIVES[0]}"
if [ ${#DRIVES[@]} -gt 1 ]; then
  echo "More than one Google account found:"; i=1; for d in "${DRIVES[@]}"; do echo "  $i) $d"; i=$((i+1)); done
  read -r -p "Which one? [1]: " n; n="${n:-1}"
  case "$n" in ''|*[!0-9]*) echo "Please run again and type a number from the list."; exit 1;; esac
  [ "$n" -ge 1 ] && [ "$n" -le ${#DRIVES[@]} ] || { echo "Please run again and type a number from the list."; exit 1; }
  MYDRIVE="${DRIVES[$((n - 1))]}"
fi
read -r -p "Folder name in My Drive [WhatsApp Export]: " FOLDER
FOLDER="${FOLDER:-WhatsApp Export}"
case "$FOLDER" in */*|.*) echo "Folder name can't contain / or start with a dot."; exit 1;; esac
DEST="$MYDRIVE/$FOLDER"
# All chats by default. Optional limits: WA_ONLY="Family|Project X" or WA_SKIP="..." before running.
ONLY="${WA_ONLY:-}"; SKIP="${WA_SKIP:-}"
FILTER=""
[ -n "$ONLY" ] && FILTER="$FILTER --only $(printf %q "$ONLY")"
[ -n "$SKIP" ] && FILTER="$FILTER --skip $(printf %q "$SKIP")"
mkdir -p "$DEST"

mkdir -p "$APP"
cp scripts/wa_export.py "$APP/wa_export.py"
{ echo '#!/bin/bash'
  printf 'exec /usr/bin/python3 %q --dest %q%s >> %q 2>&1\n' "$APP/wa_export.py" "$DEST" "$FILTER" "$APP/sync.log"
} > "$APP/run.sh"
chmod 700 "$APP/run.sh"
clang -O2 -o "$APP/wa-drive-sync" -DRUN_SH="\"$APP/run.sh\"" scripts/launcher.c

mkdir -p "$HOME/Library/LaunchAgents"
cat > "$PLIST" <<P
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>$LABEL</string>
  <key>ProgramArguments</key><array><string>$APP/wa-drive-sync</string></array>
  <key>StartInterval</key><integer>$INTERVAL</integer>
  <key>RunAtLoad</key><true/>
</dict></plist>
P

echo
echo "One permission step (macOS asks for it once):"
echo "  System Settings > Privacy & Security > Full Disk Access > '+' > add the file 'wa-drive-sync'"
echo "  (Finder is opening its folder now; drag it into the list), and switch it on."
open "$APP"
open "x-apple.systempreferences:com.apple.preference.security?Privacy_AllFiles" || true
read -r -p "Press Return once 'wa-drive-sync' is switched on... " _

STAMP="$APP/.install-stamp"; touch "$STAMP"; sleep 1
launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null || true
launchctl bootstrap "gui/$(id -u)" "$PLIST"
ok=""
for _ in 1 2 3 4 5 6 7 8 9 10 11 12; do
  sleep 5
  if [ "$DEST/_status/last-run.txt" -nt "$STAMP" ]; then ok=1; break; fi
done
if [ -n "$ok" ]; then
  echo "Working. First run: $(cat "$DEST/_status/last-run.txt")"
  echo "Your chats are in: $DEST (Drive syncs it). It updates every $((INTERVAL/60)) minutes while you're logged in."
else
  echo "Not yet. Check $APP/sync.log. Usually Full Disk Access isn't switched on for 'wa-drive-sync'."
fi
