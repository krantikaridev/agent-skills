# Agent harness guide

This repository is worked on with changing AI harnesses. This file records the current setup and how to reproduce it elsewhere, so quality does not depend on the tool in use.

## Harness-independent sources of truth

| File | Owns |
|---|---|
| `AGENTS.md` | Rules, guardrails, development workflow |
| `VISION.md` | Direction and the accept/resist test |
| `docs/ROADMAP.md` | Milestone order. Dates stay on the tracker |
| <issue tracker> | Status, stories, acceptance criteria, open questions |
| `docs/CODEMAP.md` | Top-level directories and key files (generated; do not hand-edit) |

Durable knowledge never lives only in a tool's memory or chat history.

## Current setup: <harness> (recorded <date>)

| Piece | Location | Model tier | Purpose |
|---|---|---|---|
| Project instructions | `<harness file>` | - | Imports `AGENTS.md`, adds harness notes |
| story-worker | `.claude/agents/story-worker.md` | small | Narrow, fully specified single-file tasks |
| feature-builder | `.claude/agents/feature-builder.md` | medium | Approved multi-file stories |
| domain-advisor | `.claude/agents/domain-advisor.md` | large, read-only | Domain language, intent, cited review |
| heldout-author | `.claude/agents/heldout-author.md` | large | Independent evaluation cases; nobody else reads its folder |
| research-scout | `.claude/agents/research-scout.md` | large | Scheduled adversarial research and buyer's view |
| epic | `<skills dir>/epic/SKILL.md` | - | Plan, approve, delegate, verify |

The main session owns direction, architecture, decomposition and final review.

## Shared skills

These skills stay in [krantikaridev/agent-skills](https://github.com/krantikaridev/agent-skills). This repository does not copy them. Copy one into the project only when it needs project-specific items. The maintainer-review checklist is the usual case: the method is shared, the items are not.

| Skill | Path |
|---|---|
| agent-ready-repo | `skills/agent-ready-repo/SKILL.md` |
| epic | `skills/epic/SKILL.md` |
| parallel-agent-brief | `skills/parallel-agent-brief/SKILL.md` |
| provisional-decision | `skills/provisional-decision/SKILL.md` |
| reduce-codebase-entropy | `skills/reduce-codebase-entropy/SKILL.md` |
| estimation | `skills/estimation/SKILL.md` |
| two-reader-writing | `skills/two-reader-writing/SKILL.md` |
| test-data-provenance | `skills/test-data-provenance/SKILL.md` |
| in-your-own-words | `skills/in-your-own-words/SKILL.md` |
| verify-pattern | `skills/verify-pattern/SKILL.md` |
| ux-review | `skills/ux-review/SKILL.md` |
| verify-open-source | `skills/verify-open-source/SKILL.md` |
| maintainer-review | `skills/maintainer-review/SKILL.md` |
| agent-signin | `skills/agent-signin/SKILL.md` |
| mac | `skills/mac/SKILL.md` |
| chrome-testing | `skills/chrome-testing/SKILL.md` |
| mac-profile-agent-chat | `skills/mac-profile-agent-chat/SKILL.md` |
| mac-profile-agent-bridge | `skills/mac-profile-agent-bridge/SKILL.md` |
| stay-in-free-tier-storage-manager | `skills/stay-in-free-tier-storage-manager/SKILL.md` |

Each path is under https://github.com/krantikaridev/agent-skills/blob/main/. Before asking for review, run the project's copy of maintainer-review. Size work with estimation. Screen changes follow ux-review, including a disabled control that looks clickable and a scroll area inside a scroll area.

## Working modes

| Mode | Start with | Output |
|---|---|---|
| Signal triage | "Triage new input" | Proposals only |
| Decision | Read-only planning; the vision process for direction | Decision recorded in `VISION.md`, `docs/ROADMAP.md` or an issue |
| Epic | `/epic <milestone>` | Sub-issues, code, tests, one pull request |
| Small task | "Do <sub-issue id>" | Small diff and test results |
| Review | The harness's review command | Findings to fix |

## Porting to another harness

- Project instructions: point the harness at `AGENTS.md`; do not copy it.
- Agents: role files are Markdown with a YAML header (`name`, `description`, `model`, `tools`). Recreate them as that harness's agents or modes, mapping small/medium/large to its tiers. Without subagents, run the role prompt inline.
- Skills: `SKILL.md` bodies are reusable prompts. `$ARGUMENTS` means the text typed after the command.

When the harness setup changes, update this file in the same pull request.

## Branch protection

`main` is protected so an agent cannot merge its own work. The default is `--reviews 0`. Who approves, and when to require a review, is in `.github/BRANCH_PROTECTION.md`. Dry-run, then apply:

```bash
bash scripts/protect-main.sh --repo <owner/name>
bash scripts/protect-main.sh --apply --repo <owner/name>
```

## Checks

The required status check is `ci`, from `.github/workflows/ci.yml`. It runs shellcheck on every script under `scripts/`, `scripts/generate-codemap.sh` with `--check`, `scripts/check-client-terms.sh`, `scripts/checks/no-large-files.sh`, `scripts/checks/mac-shared-software.sh` and `scripts/checks/profile-budget.sh`. Off macOS the last two skip.

`scripts/checks/check.sh` is the fast local check. It uses `.venv/bin` ahead of the system path. `scripts/checks/pre-tool.sh` is the pre-tool hook, wired for Claude Code in `.claude/settings.json`.

A hosted deploy runs only from `main`. After it finishes, run a smoke check on the hosted server itself.

Unpinned network installs are not allowed by default. Pin every `npx` call to an exact version, for example `npx -y pkg@1.2.3`. Pin every GitHub Action to a commit sha.
