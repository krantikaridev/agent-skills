---
name: drive-context-ingest
description: "Ingest new source material for one repository from its Google Drive folder, incrementally and without duplicates, using a dated incoming/archive layout and a ledger. Use when a repository keeps its source material, artifacts or research in a Drive folder and you are asked to ingest what is new, to find what was ingested before, or to set up a new repository for this."
---

# Drive context ingest

Goal: give a repository's agent the new context that arrived for it, once, from one Drive folder, with a record of what was ingested.

## Convention

- Each repository has exactly one Drive folder with the same name. Source material, artifacts and research live there, never in git.
- New material sits in `incoming/<YYYY-MM-DD>/`. After it is ingested it moves to `archive/<YYYY-MM-DD>/`. Whoever puts material in the folder owns how it gets there; this skill starts at the folder.
- `INGEST-LEDGER.md` at the folder root is a table: date range, chat or source label, file count, bytes, ingested-on, ingested-by, last ingested message timestamp. The timestamp per label is the baseline for the next incremental run, so nothing is ingested twice. Labels are neutral (`source-1`), never names.
- Optional: set `DRIVE_INGEST_CHANNEL=<name>` when `incoming/` and `archive/` sit under a subfolder.

## Setup (once per machine, once per repository)

1. Use one local copy-only tool, `rclone`, with a remote authorised as the account that has add-children rights on the folder. Keep its token only in rclone's own config, mode 0600; never print it.
2. Add one row per repository to the mapping file, outside git: `<repo><TAB><drive-folder-id><TAB><rclone-remote>`. Default path `~/.config/drive-context-ingest/repos.tsv`; override with `DRIVE_INGEST_REPOS`. The repository itself only names its folder link and this skill.
3. Allow only these scripts for the repository, with its name as the first argument, in the agent's permission settings.

## Steps for an ingest run

1. `scripts/drive-baseline.sh <repo>` prints the last ingested timestamp per label (`none` on a first run).
2. `scripts/drive-list.sh <repo>` shows sizes and paths. Read only names and sizes at this stage.
3. `scripts/drive-pull.sh <repo> <dest-dir>` copies every dated folder in `incoming/` to `<dest-dir>/<date>/`. It never deletes or moves anything on Drive and warns when an archive folder for that date exists already.
4. Ingest from `<dest-dir>`. Skip any message at or before its label's baseline. For one file, `scripts/drive-read.sh <repo> <relative-path>` prints it from Drive.
5. If an artifact cannot be read (type and size only: for example a large presentation), record that in the ledger's notes section; do not guess its content.
6. `scripts/drive-archive.sh <repo> <date> <label> <ingested-by> "<last-message-timestamp>"` moves `incoming/<date>` to `archive/<date>` in the same folder and adds the ledger row. Run it once per label and date, after the ingest is written down.
7. Save every link found in the material to `LINKS.txt` beside the day's files, extracted with a local `grep`; do not paste links into reports or tickets.

Worked correctly when: the baseline moved forward, `incoming/` no longer holds that date, `archive/<date>` does, and a second run of step 3 finds nothing.

## Client-safety rules

- Client content is read only by a local model on the machine that holds the files. No cloud model, no Drive connector or other hosted integration reads or uploads it; the scripts above are the only route.
- List and read commands are pinned to the one folder in the mapping. They reject absolute paths and `..`.
- Reports and tickets carry counts, sizes, dates and labels only: no names, numbers, links or text from the material.
- A client agent (any agent working inside a client repository, including the one that runs ingests on the Drive account) talks only to Omni and reads only that repository and its Drive folder. It gets no internal paths and no names of other agents; anything it needs to know about how its owner works, it asks Omni.
- Client names stay out of shared repositories, including this one, the mapping file and the ledger.
- Do not delete material on Drive. The only move this skill makes is `incoming/<date>` to `archive/<date>`.

## Scripts

All in `skills/drive-context-ingest/scripts/`: `common.sh` (shared, sourced), `drive-list.sh`, `drive-read.sh`, `drive-baseline.sh`, `drive-pull.sh`, `drive-archive.sh`. Tests: `tests/test_drive_context_ingest.py`, with a stub `rclone` and a local folder standing in for Drive.
