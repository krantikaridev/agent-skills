# <project>

## Start here

1. Read `AGENTS.md`, then `VISION.md`. `VISION.md` stays a draft until `<maintainer>` approves it.
2. Read `docs/ROADMAP.md`. Status, stories and open questions are in the issue tracker.
3. On a new harness, read `docs/AGENT_HARNESS.md` and `CLAUDE.md`.

## What's here

| Path | What it holds |
|---|---|
| `AGENTS.md` | Rules for every contributor and agent |
| `VISION.md` | Why `<project>` exists, and the accept/resist test |
| `docs/` | Roadmap, glossary, code map, harness guide, design notes |
| `scripts/bootstrap-tracker.sh` | Labels, milestones, epics, questions and the links between them |
| `scripts/generate-codemap.sh` | Regenerates `docs/CODEMAP.md` |
| `input/` | Raw signals, gitignored |
| `.github/` | Issue templates, the label catalog, issue types |

## Milestones

The sequence and what "done" means are in `docs/ROADMAP.md`. Each milestone has one epic labelled `status:proposed` until `<maintainer>` says yes. Questions that block a milestone are issues on that milestone.

## Continue the plan

Paste this to a fresh agent:

```
Read AGENTS.md, VISION.md, docs/ROADMAP.md, and the open milestone in the tracker. Report the next increment and its acceptance criteria.
```
