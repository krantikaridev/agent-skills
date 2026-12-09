# <project>

## Start here

1. Read `AGENTS.md`, then `VISION.md`. `VISION.md` stays a draft until `<maintainer>` approves it.
2. Read `docs/ROADMAP.md`. Status, sub-issues and open questions are in the issue tracker.
3. On a new harness, read `docs/AGENT_HARNESS.md` and `CLAUDE.md`.

## What's here

| Path | What it holds |
|---|---|
| `AGENTS.md` | Rules for every contributor and agent |
| `VISION.md` | Why `<project>` exists, and the accept/resist test |
| `docs/` | Roadmap, glossary, code map, harness guide, design notes |
| `scripts/bootstrap-tracker.sh` | Labels, milestones, epics, questions and the links between them |
| `scripts/generate-codemap.sh` | Regenerates `docs/CODEMAP.md` |
| `scripts/protect-main.sh` | Branch protection for `main` |
| `scripts/check-client-terms.sh` | Fails if a listed client name appears in another tracked file |
| `input/` | Raw signals, gitignored |
| `.github/` | Issue templates, the label catalog, issue types, CI, branch protection |

## Milestones

The order and what each milestone proves are in `docs/ROADMAP.md`. Dates, status and stories are in the issue tracker. Each milestone is one to two weeks and has one epic labelled `status:proposed` until `<maintainer>` says yes. Questions that block a milestone are issues on that milestone.

## Start a new project

Use this repository as the GitHub template. Then:

1. Protect `main`. The default is `--reviews 0`. Read `.github/BRANCH_PROTECTION.md` before choosing another count. Run `bash scripts/protect-main.sh --repo <owner/name>`, read the printed call, then run it again with `--apply`.
2. Dry-run the tracker, then apply. The dry-run reads through `gh` (authentication and network) and does not write. `bash scripts/bootstrap-tracker.sh --repo <owner/name> --milestones "M0 Foundation,M1 <Milestone name>" --maintainer <login>`, then the same command with `--apply`.
3. Run `bash scripts/bootstrap-new-project.sh --check`, then follow `docs/NEW-PROJECT-CHECKLIST.md` in order. The script pauses for phone verification. It does not support Windows yet.
4. Fill `VISION.md`. It is the acceptance test. It stays a draft until `<maintainer>` approves it.
5. Open the first questions on the milestone they block.
6. Paste the continue-the-plan prompt below to a fresh agent.

## Continue the plan

Paste this to a fresh agent:

```
Read AGENTS.md, VISION.md, docs/ROADMAP.md, and the open milestone in the tracker. Report the next increment and its acceptance criteria.
```
