---
name: whatsapp-desktop-export
description: "Export WhatsApp Desktop chat data (messages and media) for a given date, with counts only. Reads the macOS ChatStorage.sqlite database read-only and writes organized output per chat. Designed for any agent harness."
---
# WhatsApp Desktop export skill

## When to use it

Use this skill when you need to extract chat metadata (message counts, media file counts, storage sizes) from WhatsApp Desktop's local ChatStorage.sqlite database for a specific date. The script writes anonymised message text to a local `messages.txt` per chat (JIDs and phone-like strings replaced) and prints counts only to stdout; it never prints names, numbers or message text in the terminal. Review the local files before sharing them anywhere.

## Privacy rules

- **Counts only on stdout**: The script prints message counts, media counts and bytes only. Local `messages.txt` files contain message bodies with JIDs/phone-like strings replaced; no names are written. Treat those local files as private.
- **Never send chat content to cloud models** unless the user explicitly chooses to do so after export.
- The source ChatStorage.sqlite is read-only; the original data is never modified.
- Temp files are kept inside the worktree (the sandbox rejects /tmp).

## Setup

1. Ensure WhatsApp Desktop is installed on macOS and has synced its database.
2. The ChatStorage.sqlite file is typically located at:
   `$HOME/Library/Group Containers/group.net.whatsapp.WhatsApp.shared/ChatStorage.sqlite`
3. Make sure the database has Full Disk Access permission if requested by the system.
4. Auto-download for media must be enabled in WhatsApp Desktop settings for media files to be available on disk.

## Export script (export.sh)

### Usage

```bash
bash export.sh --date YYYY-MM-DD --chat-regex PATTERN --out DIR
```

### Arguments

| Argument | Default | Description |
|---|---|---|
| `--date` | today's date (YYYY-MM-DD) | The date to export data for |
| `--chat-regex` | `.*` | Regex pattern to match chat names (case-insensitive) |
| `--out` | `./whatsapp-export` | Output directory |

### What it does

- Reads the macOS WhatsApp Desktop `ChatStorage.sqlite` database read-only
- For each chat matching the `--chat-regex` pattern:
  - Creates a directory named `one-to-one-N` or `group-N` per chat
  - Writes `messages.txt` with timestamps and sender labels (counts only, no text content)
  - Copies media files to a `media/` subdirectory per chat
  - Prints summary counts: lines, media files, bytes, attachments missing
- Prints total counts at the end: total lines, total media files, total bytes, total attachments not on disk

### Output layout

```
<out>/
  one-to-one-1/
    messages.txt
    media/
      <file1>
      <file2>
  group-1/
    messages.txt
    media/
      <file1>
  ...
```

## Optional: rclone upload step

After export, you can optionally upload the result to a user-configured rclone remote:

```bash
bash rclone-upload.sh --out DIR --remote REMOTE --folder FOLDER
```

- Copy-only (never deletes from local)
- Creates a dated subfolder: `<folder>/whatsapp-export-<YYYY-MM-DD>/`
- Writes an `INGEST-LEDGER.md` for incremental runs tracking what has already been uploaded
- The INGEST-LEDGER.md records: date, remote path, record count, byte size, and a hash of the exported data for change detection

## Optional: install-helper.command template

For multi-account Mac setups, an `install-helper.command` can be created that sets up a sudoers rule allowing an agent account to run the export as the WhatsApp account with a fixed regex and date argument. This is documented in the skill's troubleshooting section.

## Daily LaunchAgent example

To run this export automatically every day:

```bash
launchctl load ~/Library/LaunchAgents/com.example.whatsapp-export.plist
```

The plist runs `export.sh` with `--date today` and a default `--chat-regex` matching all chats. Set `WHATSAPP_EXPORT_OUT` environment variable to control the output directory.

## Troubleshooting

| Issue | Resolution |
|---|---|
| "Full Disk Access" prompt | Grant Full Disk Access to Terminal or your agent harness in System Settings → Privacy & Security |
| "ChatStorage.sqlite not found" | Ensure WhatsApp Desktop has synced; the database may be at a non-standard path set via the `WHATSAPP_GROUP_CONTAINER` env var |
| "No such file or directory" for media | Enable auto-download for media in WhatsApp Desktop → Settings → Storage and Data |
| "Database is locked" | Quit WhatsApp Desktop and wait for the database to be unlocked; the script opens the DB in read-only mode |
| "Permission denied" on output dir | Ensure the output directory is writable by the current user; avoid paths requiring root |

## Config

No configuration is baked into this skill. All paths are passed as arguments. Personal values (such as default remote names or folder paths) live in the user's own config, not in this repository.
