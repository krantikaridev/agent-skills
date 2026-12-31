---
name: handover
description: "Save a handover file yourself when your context grows long, then ask the human to clear and resume. Use when a session has run for hours, replies slow down, or before any planned clear or switch of agent."
---

# Handover

Every turn a long session re-reads all its context, so cost grows with length. Each agent owns its own handover: save it when the context is long, and ask to clear. Do not wait to be told.

## When

- The session is several hours or many tool calls long, or the harness shows context use above about 60%.
- You are about to switch harness, agent or machine.
- The human says they will be away.

## Save (`/handover save`)

Write one file at `<project memory dir>/handover-<agent>.md`, under 60 lines, replacing the old one:

1. The plan in two lines.
2. In flight: branches, pull requests, background jobs, with their ids.
3. Waiting on others: who, for what, since when.
4. Decisions the human made, each with the date and where it was said.
5. Next: the first item is what to do right after the clear.

No secrets, tokens, patient or client data, or personal details. Facts that are only true now (a count, a status) carry the date.

Then tell the human in one line: handover saved, please clear and run `/handover`.

## Resume (`/handover`)

1. Read the file and the memory index.
2. Check only what changed since it was written: new messages, open pull requests, running jobs.
3. Restart any background listener the file lists.
4. Say where things stand in two lines, then start the first "Next" item.

## Clearing, per harness

The agent cannot run the human's slash commands, so in every row the human performs the clear; you save the file first and ask.

| Harness | Start a fresh session | Keep a summary instead | Install the skill |
|---|---|---|---|
| Claude Code | `/clear` | `/compact` | folder under `.claude/skills/handover/` or the user skills folder |
| Codex CLI | `/new` | `/compact` | UNVERIFIED: check the CLI's current docs for its skills or prompts folder |
| Gemini CLI | `/clear` | `/compress` | UNVERIFIED: check the docs; a context file such as `GEMINI.md` can hold the same steps |
| Antigravity | UNVERIFIED | UNVERIFIED | UNVERIFIED |
| Grok-based agents | UNVERIFIED | UNVERIFIED | UNVERIFIED |

Commands in the table come from memory of the tools and were not re-checked against current docs; rows marked UNVERIFIED are unknown. Verify a row on the real tool before relying on it, then replace the word with the date and the version you tested.

If a harness has no skills folder, paste the "Save" and "Resume" sections into its standing instructions file instead.
