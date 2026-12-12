# WhatsApp Desktop Export

Export a single day of WhatsApp Desktop (macOS) messages and media from the local `ChatStorage.sqlite` database, read-only. Prints counts only; writes anonymised `messages.txt` + media per chat.

See `SKILL.md` for usage, privacy rules and troubleshooting.

Contents:
- `SKILL.md` — skill instructions for any agent harness
- `scripts/export.sh` — main export (--date, --chat-regex, --out)
- `scripts/rclone-upload.sh` — optional copy-only upload + INGEST-LEDGER.md
- `templates/install-helper.command` — optional multi-account sudoers helper

