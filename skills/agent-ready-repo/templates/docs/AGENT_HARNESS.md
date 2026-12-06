# Agent harness guide

This repository is worked on with changing AI harnesses. This file records the current setup and how to reproduce it elsewhere, so quality does not depend on the tool in use.

## Harness-independent sources of truth

| File | Owns |
|---|---|
| `AGENTS.md` | Rules, guardrails, development workflow |
| `VISION.md` | Direction and the accept/resist test |
| `docs/ROADMAP.md` | Milestone sequence |
| <issue tracker> | Status, stories, acceptance criteria, open questions |
| `docs/CODEMAP.md` | Top-level directories and key files (generated; do not hand-edit) |

Durable knowledge never lives only in a tool's memory or chat history.

## Current setup: <harness> (recorded <date>)

| Piece | Location | Model tier | Purpose |
|---|---|---|---|
| Project instructions | `<harness file>` | - | Imports `AGENTS.md`, adds harness notes |
| story-worker | `<agents dir>/story-worker.md` | small | Narrow, fully specified single-file tasks |
| feature-builder | `<agents dir>/feature-builder.md` | medium | Approved multi-file stories |
| domain-advisor | `<agents dir>/domain-advisor.md` | large, read-only | Domain language, intent, cited review |
| heldout-author | `<agents dir>/heldout-author.md` | large | Independent evaluation cases; nobody else reads its folder |
| research-scout | `<agents dir>/research-scout.md` | large | Scheduled adversarial research and buyer's view |
| epic | `<skills dir>/epic/SKILL.md` | - | Plan, approve, delegate, verify |

The main session owns direction, architecture, decomposition and final review.

## Working modes

| Mode | Start with | Output |
|---|---|---|
| Signal triage | "Triage new input" | Proposals only |
| Decision | Read-only planning; the vision process for direction | Decision recorded in `VISION.md`, `docs/ROADMAP.md` or an issue |
| Epic | `/epic <milestone>` | Story issues, code, tests, one pull request |
| Small task | "Do <story id>" | Small diff and test results |
| Review | The harness's review command | Findings to fix |

## Porting to another harness

- Project instructions: point the harness at `AGENTS.md`; do not copy it.
- Agents: role files are Markdown with a YAML header (`name`, `description`, `model`, `tools`). Recreate them as that harness's agents or modes, mapping small/medium/large to its tiers. Without subagents, run the role prompt inline.
- Skills: `SKILL.md` bodies are reusable prompts. `$ARGUMENTS` means the text typed after the command.

When the harness setup changes, update this file in the same pull request.

## Branch protection

`main` is protected so an agent cannot merge its own work:

- Require a pull request before merging.
- Require a review from `<maintainer>`.
- Require the status check named `check` to pass.
- Do not allow force-pushes.
- Do not allow direct pushes.
- Do not allow bypass, including for administrators.

Change this protection in the same pull request as any change to the check below.

## Checks

The required check is `check`. It runs `scripts/generate-codemap.sh` with `--check`, then the repository tests:

```yaml
name: check
on:
  pull_request:
  push:
    branches: [main]
jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: bash scripts/generate-codemap.sh --check
      - run: <test command>
```

Unpinned network installs are not allowed by default. Pin every `npx` call to an exact version, for example `npx -y pkg@1.2.3`.
