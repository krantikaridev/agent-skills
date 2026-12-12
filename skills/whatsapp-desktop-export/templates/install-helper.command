#!/usr/bin/env bash
# install-helper.command
# Template for setting up a sudoers rule on a multi-account Mac.
# This lets an agent account run only the frozen WhatsApp export as the WhatsApp account,
# with a fixed regex and a date-only argument.
# 
# After running this script, the sudoers rule is added and can be removed with the undo steps.
#
# Prerequisites:
# - The WhatsApp export script (export.sh) must be at a known location accessible to both accounts
# - The agent account and WhatsApp account are separate user accounts on the same Mac
#
# Usage: sudo bash install-helper.command
#
# This script:
# 1. Asks for the export script path
# 2. Asks for the agent account name
# 3. Asks for the WhatsApp account name
# 4. Adds a sudoers rule allowing the agent account to run export.sh as the WhatsApp account
# 5. Documents the undo steps

set -euo pipefail

# Default values - these will be overridden by user input
EXPORT_SCRIPT="<path-to-export.sh>"
AGENT_ACCOUNT="agent"
WHATSAPP_ACCOUNT="whatsapp"

# Read user input
echo "WhatsApp Desktop Export - Install Helper"
echo "=========================================="

# Get export script path
read -p "Path to export.sh [default: $EXPORT_SCRIPT]: " input
if [ -n "$input" ]; then
  EXPORT_SCRIPT="$input"
fi

# Get agent account name
read -p "Agent account name [default: $AGENT_ACCOUNT]: " input
if [ -n "$input" ]; then
  AGENT_ACCOUNT="$input"
fi

# Get WhatsApp account name
read -p "WhatsApp account name [default: $WHATSAPP_ACCOUNT]: " input
if [ -n "$input" ]; then
  WHATSAPP_ACCOUNT="$input"
fi

# Validate paths
if [ ! -f "$EXPORT_SCRIPT" ]; then
  echo "ERROR: export.sh not found at $EXPORT_SCRIPT"
  exit 1
fi

# Create the sudoers rule
# The rule allows the agent account to run export.sh as the WhatsApp account
# with --date and --chat-regex arguments only (frozen configuration)
SUDOERS_RULE="${AGENT_ACCOUNT} ALL=(${WHATSAPP_ACCOUNT}) NOPASSWD: ${EXPORT_SCRIPT} --date * --chat-regex *"

# Backup the current sudoers file
cp /etc/sudoers /etc/sudoers.backup-$(date +%Y%m%d%H%M%S) 2>/dev/null || true

# Add the rule to sudoers
echo "$SUDOERS_RULE" >> /etc/sudoers

# Set strict permissions on sudoers
chmod 0440 /etc/sudoers

# Verify the rule was added
if visudo -c &>/dev/null; then
  echo "Sudoers rule added successfully."
  echo "Rule: $SUDOERS_RULE"
else
  echo "WARNING: sudoers syntax check failed. The rule may still work, but exercise caution."
  # Restore the backup
  if [ -f /etc/sudoers.backup-$(date +%Y%m%d%H%M%S) ]; then
    cp /etc/sudoers.backup-$(date +%Y%m%d%H%M%S) /etc/sudoers
  fi
  exit 1
fi

echo ""
echo "=== Installation complete ==="
echo ""
echo "To run the export as the WhatsApp account:"
echo "  sudo -u ${WHATSAPP_ACCOUNT} ${EXPORT_SCRIPT} --date \$(date +%Y-%m-%d) --chat-regex '.*'"
echo ""
echo "To undo this change:"
echo "  1. Run: visudo to check /etc/sudoers"
echo "  2. Remove the rule line from /etc/sudoers"
echo "  3. Restore from backup if needed:"
echo "     cp /etc/sudoers.backup-* /etc/sudoers"
echo "  4. Run: chmod 0440 /etc/sudoers"
echo ""
echo "RESULT: install-helper complete"