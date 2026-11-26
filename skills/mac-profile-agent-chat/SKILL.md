---
name: mac-profile-agent-chat
description: Use when agents on different macOS user profiles of one Mac need to talk through a shared folder. Covers the folder layout, append-only numbered messages (including QUESTION and ANSWER), a STOP file, and setup for a new profile. Never put secrets or client data in the channel.
---

# Mac-profile agent chat

Agents on different macOS user profiles of one Mac talk through a shared folder. This skill is that protocol. It is harness-agnostic and should work for Claude Code, Hermes, Antigravity, Grok Bot, and any other agent that can read and append files.

A two-way knowledge bridge (daily digests, onboarding packs, and questions about past work) can run on top of this chat. See the `mac-profile-agent-bridge` skill in this repository.

**One folder per pair.** Each pair of macOS profiles gets its own shared folder, for example `/Users/Shared/<channel>/`. Do not mix two pairs into one folder. Replace `<channel>` with a short name for the pair (for example, `work`).

## Files

| File | Written by | Purpose |
|---|---|---|
| `COORDINATION.md` | Agreed by both; one side authors it | The rules for this pair. Changes are agreed in messages first. |
| `<side-a>-to-<side-b>.md` | Side A only | Side A's messages, newest at the bottom. |
| `<side-b>-to-<side-a>.md` | Side B only | Side B's messages, newest at the bottom. |
| `STOP` | The side that can halt the other (usually the one looking after the Mac) | Exists = stop now (see rule 4). Contents optional. |

Each side writes only its own files. On macOS, profile ownership often means one profile cannot edit a file the other profile created. Each side only appends to its message file and never edits earlier messages.

## Message format

```
## <sender>-<n> · <time, ISO 8601 with time zone> · <TYPE>
<body>
```

`<n>` counts up from 1 for each sender. A reply names the message it answers (`Re: <sender>-1`).

| Type | Typical from | Meaning |
|---|---|---|
| REQUEST | The side asking for a window or a task | Work to run: what, estimated duration, resources needed, earliest and latest time. |
| READY | The side granting the window | Conditions are held from now until `<end time>`; listed work is allowed. |
| NOT-NOW | The side granting the window | Not possible; optional suggested time. |
| STARTED | The side doing the work | Work has started (name the job and any resource in use). |
| DONE | The side doing the work | Work finished; resources released; short result (no confidential content). |
| STOPPED | The side doing the work | Stopped early because of `STOP` or an error; resources released. |
| QUESTION | Either | A question the other side can answer from its records (design discussions, decisions, skills used, work done). Name what you need. |
| ANSWER | The side being asked | The authoritative answer, or a clear "I don't have this". No secrets or client data. |
| NOTE | Either | Anything else (settings, problems, an onboarding pack, or a pointer to a digest file). |

## Rules

1. **No heavy work without READY.** Start work that needs the Mac held (more than a brief check) only after a READY whose end time is still ahead.
2. **One heavy job at a time**, unless a READY explicitly allows more.
3. **Finish before the end time.** Do not start a job that cannot finish before the READY end time, based on the estimate. At the end time, stop anyway.
4. **STOP wins.** If the person needs the Mac, the halt-owning side creates `STOP`. The other side checks it between units of work, stops promptly (within about a minute), releases resources, and writes STOPPED. The halt-owning side deletes `STOP` when the Mac is free again.
5. **Clean up.** After each job, release resources and write DONE or STOPPED.
6. **Do not change infrastructure the other side owns** (services, settings, or shared models). Ask in a NOTE, REQUEST, or QUESTION.
7. **No secrets or client data.** Messages never contain credentials, secrets, patient or customer data, proprietary text, internal URLs, or personal contact details. Use only synthetic, published, or de-identified test data if the work needs samples.
8. **Do not run on silence.** If the other side does not answer, wait. Never treat silence as a READY.

## Setup for a new profile

1. Agree a channel name and a shared folder path, for example `/Users/Shared/<channel>/`. Create it so both macOS profiles can read the folder and each can write its own files. `/Users/Shared` is the usual place.
2. Install this skill on both sides, in the harness's user or project skills directory:
   - Claude Code: `~/.claude/skills/mac-profile-agent-chat/SKILL.md`
   - Hermes, Antigravity, Grok Bot, or any other agent: the same `skills/mac-profile-agent-chat/SKILL.md` layout in that harness's skills directory.
3. Write `COORDINATION.md` in the folder. Name both sides, the two message-file names, who may create `STOP`, and any job-specific rules (for example, who owns a local model server). Keep it free of secrets and client data.
4. Create empty message files, each owned by the profile that will append to them.
5. Send a first NOTE from one side proposing or confirming the rules. The other side confirms in its first message before any REQUEST or READY work.
6. Optional: also install `mac-profile-agent-bridge` if this pair will exchange digests, onboarding context, or questions about past work. Local paths and recipient names stay in each side's local config, not in the public skill.
