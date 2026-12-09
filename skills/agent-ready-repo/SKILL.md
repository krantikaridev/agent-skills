---
name: agent-ready-repo
description: "Set up or audit a repository so any agent, on any harness, can pick up the next piece of work without chat history. Use when starting a repository, onboarding an agent or harness, or when keeping the template repository in sync. Materialize the templates, protect main, bootstrap the tracker, then generate the code map."
---

# Agent-ready repository

A fresh agent should be able to open the repository, find the next not-started piece of work, state its acceptance criteria and propose a small slice, without anyone repeating an earlier chat.

## The layout

| File or place | Owns | Changed how |
|---|---|---|
| `AGENTS.md` | Rules for every contributor and agent: start-here order, guardrails, development loop, code conventions | Pull request; most harnesses read it natively |
| `CLAUDE.md` | One line `@AGENTS.md`, plus notes that apply only to that harness | Never a second copy of the rules |
| `VISION.md` | Why the project exists, its principles, non-goals, and the closing accept/resist test | Only through the vision process below, and the maintainer's approval |
| `docs/ROADMAP.md` | Milestone order and what each one proves. Dates and status stay on the tracker | Pull request |
| Issue tracker | Status, dates, sub-issues, acceptance criteria, open questions | Day to day; not copied into the repository |
| `docs/AGENT_HARNESS.md` | Agents, skills, models, branch protection, and the required check | Same pull request as any harness change |
| `docs/CODEMAP.md` | One line per top-level directory and key file | Only `scripts/generate-codemap.sh`; do not hand-edit |
| `docs/GLOSSARY.md` | Terms the code uses, one line each | Pull request |
| `docs/review/` | Dated design notes (`YYYY-MM-DD-topic.md`). Status stays in the tracker | Pull request |
| `input/` (gitignored) | This project's raw signals only. One dated drop per channel per day | Read, then one ledger line in `input/processed/LEDGER.md` |
| `.github/labels.yml` | The label catalog | Pull request, then re-run `scripts/bootstrap-tracker.sh` |
| `.github/ISSUE_TEMPLATE/` | Question, epic, sub-issue and retro bodies | Pull request |
| `.github/ISSUE_TYPES.md` | Organization issue types and the labels they use | Pull request |
| Agent role files | Role prompts with model tier and tools | Pull request |
| Skill files | Repeatable procedures | Pull request |

The template tree is `templates/`. It mirrors the repository root. `templates/docs/AGENT_HARNESS.md` is the harness guide and the list of shared skills. Role prompts to copy are in this repository's `agents/` folder. Copy a skill into a project only when it needs project-specific items. The maintainer-review checklist is the usual case. The method stays here; the items stay in the project.

## Input channels

`input/` is gitignored and holds only this project's raw signals. Separate projects never share an input folder, a channel or an agent context.

Each channel (a messaging thread, a mailbox, a shared drive) gets:

- a dated drop, one file per day: `input/YYYY-MM-DD - <channel>.md`, written by the relay;
- a ledger line in `input/processed/LEDGER.md`: date, source, what it implied, and where it went (issue, decision, or nothing);
- a profile rule in `AGENTS.md`: which agent profile may read that channel. A restricted channel is never sent to an external service or to an agent without clearance.

Anything in `input/` that would change the vision, roadmap or architecture is raised with the maintainer before acting. If the relay is down, say so once and continue. Do not keep asking.

Email, WhatsApp and Drive ingestion are `templates/scripts/drops/gmail-drop.sh`, `templates/scripts/drops/whatsapp-drop.sh` and `templates/scripts/drops/drive-drop.sh`. Placeholder config is `templates/config/gmail-drop.conf`, `templates/config/whatsapp-drop/routes.conf` and `templates/docs/DRIVE.md`. They write a dated drop and one ledger line, and they record which profile may read the channel. Documents live in one Drive folder; `templates/docs/DRIVE.md` holds `<drive-folder-id>`. The tester profile (`templates/docs/TESTER.md`) reads the hosted demo, files usability issues, and does not write code. `templates/scripts/bootstrap-new-project.sh --check` walks the setup in order and writes nothing: Mac profile, mailbox, browser sign-in, Drive pointer, a private repository from this template, ingestion, then `templates/docs/prompts/after-first-ingestion.md` for the maintainer to approve. The manual steps are `templates/docs/NEW-PROJECT-CHECKLIST.md`. Windows is not supported yet. Which shared skills a project uses, and which it copies, is `templates/docs/SKILL-MAP.md`. `templates/VISION.md` is the acceptance test. Profile creation is `sudo -n` and does not ask for a password. Chrome testing is the shared `skills/chrome-testing/SKILL.md`, not a copy in the project. Admin steps otherwise follow the mac skill.

## Guardrails as hooks

Expensive rules are hooks, not prompt lines. Follow `agent-patterns/hooks.md`. The template ships:

- `templates/scripts/checks/pre-tool.sh` blocks fragments in `templates/scripts/checks/protected-paths.txt`. It also blocks commands in `templates/scripts/checks/heavy-commands.txt` unless `templates/scripts/checks/window.txt` has a non-comment line `open`.
- `templates/scripts/checks/check.sh` runs lint, format and generated-file checks. It puts `.venv/bin` first on `PATH` when that directory exists, so the binaries match CI rather than a system install.

Wire the check script as a pre-commit hook. The pre-push hook runs the full test suite with the same `PATH` rule.

## Milestones and retros

A milestone is one to two weeks. `docs/ROADMAP.md` holds the order and what each milestone proves. Start date, target date, status, stories and questions live on the tracker. Split a longer milestone.

Every one to two weeks, open a retro from `templates/.github/ISSUE_TEMPLATE/retro.md` with the label `type:retro`. Each proposal is one the maintainer accepts or rejects.

## Git, CI and hosting

Open the pull request as a draft while work is in progress and mark it ready once. Push when there is something new to check. Extra pushes spend CI minutes.

Parallel branches use separate worktrees. Link the project's virtual environment into each worktree, or the hooks run different tools than CI. The parallel-agent-brief skill is the worktree procedure.

A hosted deploy runs only from the main branch. The deploy script refuses any other branch. After every deploy, run a smoke check against the hosted server itself. Local tests miss hosting failures such as permissions and registrations.

## Carry forward

- Screen checks that unit tests miss (a disabled control that looks clickable, a scroll area inside a scroll area) live in the ux-review skill and in the project's shared browser-test helpers.
- Run the maintainer-review skill before asking for review. If the project has no checklist yet, build it from the maintainer's past comments first. A repeated comment belongs in that checklist.
- If a harness keeps a memory, it is one fact per file (a preference, a decision with its reason, or a pointer) and it never records what the repository or the tracker already records. Status stays on the tracker, because a long session is compacted.

## Template repository

`skills/agent-ready-repo/scripts/materialize-template.sh` writes the template tree: it copies `templates/` (dotfiles included) to the output root, writes `TEMPLATE-SOURCE.md` with the source repo, path and commit, and regenerates `docs/CODEMAP.md`. Pass `--source-sha <sha>` to record a commit other than the current HEAD, such as the merge commit after this change lands. The GitHub template repository that stays in sync with this skill is `krantikaridev/agent-repo-template`. After a change here, materialize into a checkout of that repository and open a pull request. `--check` fails when the checkout differs, except the source commit line in `TEMPLATE-SOURCE.md`.

```bash
bash skills/agent-ready-repo/scripts/materialize-template.sh <out-dir>
bash skills/agent-ready-repo/scripts/materialize-template.sh --source-sha <sha> <out-dir>
bash skills/agent-ready-repo/scripts/materialize-template.sh --check <out-dir>
```

## Bootstrap

In a project created from that template, follow the "Start a new project" section of its `README.md`. Replace `<project>`, `<maintainer>`, `<Milestone name>` and the other placeholders. If `VISION.md` already exists, do not overwrite it.

Dry-run is the default. Read every printed call, then apply. A tracker dry-run still reads through `gh`, so it needs authentication and network, and it does not write. The questions file is optional: one title per line, then ` | `, then the milestone that question blocks.

```bash
bash scripts/protect-main.sh --repo <owner/name>
bash scripts/protect-main.sh --apply --repo <owner/name>
bash scripts/bootstrap-tracker.sh --repo <owner/name> --milestones "M0 Foundation,M1 <Milestone name>" --maintainer <login>
bash scripts/bootstrap-tracker.sh --apply --repo <owner/name> --milestones "M0 Foundation,M1 <Milestone name>" --maintainer <login> --questions <questions>
```

`scripts/bootstrap-tracker.sh` reads `.github/labels.yml` next to its parent. It creates labels, milestones, organization issue types when that API exists, one `status:proposed` epic per milestone, and the questions assigned to `<login>` on the milestone they block. Each question is a sub-issue of its epic, and the epic is blocked by those questions. Both links are tracker API calls. A `#n` in the body is not the link. Re-running skips what already exists. User-owned repositories have no issue-type API; the script warns and continues.

## Who approves

`scripts/protect-main.sh` defaults to `--reviews 0`. It requires a pull request and the `ci` status check, and it blocks force-pushes, deletion, and administrator bypass. Read `templates/.github/BRANCH_PROTECTION.md` before passing `--reviews 1`: that count is only useful once a second account with write access will review. `.github/workflows/ci.yml` is the `ci` check: pinned shellcheck on every script under `scripts/`, `scripts/generate-codemap.sh` with `--check`, `scripts/check-client-terms.sh`, `scripts/checks/no-large-files.sh`, `scripts/checks/mac-shared-software.sh` and `scripts/checks/profile-budget.sh`. Off macOS the last two skip. Client names live only as commented placeholders in `.github/client-terms.txt` until a project lists its own.

## Steps

1. **Write `AGENTS.md` first.** Start from `templates/AGENTS.md`. Fill the guardrails with the project's real non-negotiables. Keep it under about 100 lines.
2. **Point every harness at it.** `templates/CLAUDE.md` is `@AGENTS.md` plus harness notes. Do not copy the rules.
3. **Leave `VISION.md` draft until the maintainer approves it.** One or two pages ending in an accept/resist test. Draft it with the MIT-licensed vision skill at https://github.com/kunchenguid/vision; vendor that process only after reading it, and record the reviewed commit.
4. **Questions first, then one epic per milestone.** Questions are `type:question` with a `needs:*` label, assigned to the maintainer, on the milestone they block. The epic is `type:epic` and `status:proposed`. Do not implement a proposed epic before an explicit yes. Sub-issues come after that yes, one unit of work each, created with the sub-issues API (`templates/.github/ISSUE_TEMPLATE/question.md`, `templates/.github/ISSUE_TEMPLATE/epic.md`, `templates/.github/ISSUE_TEMPLATE/sub-issue.md`). The label `type:story` is only the alias for that issue type. Keep each milestone to one or two weeks, with start and target dates on the tracker.
5. **Make a signals folder.** Follow the input-channel rules above. Mark files in `AGENTS.md` that agents must never open. `AGENTS.md`, `README.md` and `VISION.md` change only with the maintainer's approval.
6. **Add role agents.** Copy the ones you need from `agents/` and map model tiers. The main session keeps product direction, architecture, decomposition and final review.
7. **Record the harness.** Fill `templates/docs/AGENT_HARNESS.md`: what is installed, which model each role uses, branch protection, the required check, and how to port.
8. **Generate the code map.** `scripts/generate-codemap.sh` writes `docs/CODEMAP.md` from `git ls-files`, one line per top-level directory or key file. The description is the README first line, otherwise the first leading comment. CI runs `scripts/generate-codemap.sh` with `--check`.

## Label catalog

`templates/.github/labels.yml` is the portable set:

- `type:epic`, `type:story` (alias for a sub-issue), `type:question`, `type:research`, `type:retro`
- `status:proposed`, `status:blocked`
- `needs:maintainer`, `needs:product`, `needs:client`, `needs:domain`. Projects add further `needs:*` labels the same way.
- `size:S`, `size:M`, `size:L`, `size:XL` are agent-hour buckets. Token bands are in the estimation skill (`skills/estimation/SKILL.md`), which is a draft.
- `decision:provisional`

`templates/.github/ISSUE_TYPES.md` maps Epic, Story, Question, Research, Task and Bug to those labels. Task and Bug have no `type:*` label in this catalog.

## Rules that keep it working

- **One source per fact.** If a session needs it next week, it lives in one of the files above. Tool memory is a cache of a preference or a pointer, not a second copy of the tracker.
- **Docs in done.** Each sub-issue updates the docs its change affects, in the same pull request.
- **Never start proposed work.** An issue labelled `status:proposed` needs the maintainer's explicit yes.
- **Formal links at creation.** Issue type, milestone, assignee, labels, and blocked-by, sub-issue or relates-to links are set when the issue is created. Follow `skills/two-reader-writing/SKILL.md`.
- **Report only what ran.** Every summary names the exact commands and their results.

## Check

- Ask a new agent, in a fresh session: "What is the next piece of work and how will we know it is done?" It must answer from the repository and the tracker, citing files and issue numbers.
- Every harness file imports `AGENTS.md` instead of copying it: a distinctive rule line appears only in `AGENTS.md`.
- `skills/agent-ready-repo/scripts/materialize-template.sh` with `--check` exits 0 for a tree this commit would write, ignoring the source commit line.
- The generated repository's `ci` workflow runs shellcheck on every script under `scripts/`, `scripts/generate-codemap.sh` with `--check`, `scripts/check-client-terms.sh`, `scripts/checks/no-large-files.sh`, `scripts/checks/mac-shared-software.sh` and `scripts/checks/profile-budget.sh`. Off macOS the last two skip.
- `scripts/checks/check.sh` with `--print-path` prints a `PATH` that starts with `.venv/bin` when that directory exists.
- `scripts/checks/pre-tool.sh` exits 2 for a protected path and for a listed heavy command while the window is not `open`, and exits 0 otherwise.
- A second tracker run prints `skip:` for labels, milestones and issues that already exist, and does not repeat a relationship that is already linked.

If the agent has to ask for something that is written down, the file is in the wrong place or the start-here order does not reach it; fix that, not the agent.
