#!/bin/bash
# Stops the sync and removes the installed files. Your Drive folder and its contents are kept.
LABEL="com.agentskills.wa-drive-sync"
launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null || true
rm -f "$HOME/Library/LaunchAgents/$LABEL.plist"
rm -rf "$HOME/Library/Application Support/WhatsAppDriveSync"
echo "Removed. Also remove 'wa-drive-sync' from System Settings > Privacy & Security > Full Disk Access."
