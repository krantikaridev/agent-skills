# Repository guidance for contributors and coding agents

## Start here

1. Read `README.md` for setup, current status and links.
2. Read `VISION.md`. It is the acceptance test for every change. Change it only through <vision process> and the maintainer's approval.
3. Read `docs/ROADMAP.md` for the milestone order and what each milestone proves. Status, stories, questions and dates are in <issue tracker>; read them with <command, for example `gh issue list`>.
4. If you are a new or different harness, read `docs/AGENT_HARNESS.md`. Which shared skills this project uses, and which are copied locally, is `docs/SKILL-MAP.md`.

A fresh agent can take the next not-started increment and propose a small, testable slice without prior chat context. First report the increment and its acceptance criteria. If blocked by a missing decision, state the smallest blocking question; do not ask for decisions already written down.

## Guardrails

- <What must keep working, for example a demo or a baseline command.>
- <Data rules: test data only, what never goes into commits, logs, prompts or external services.>
- <Approval rules: new dependencies, external services, destructive operations, outward-facing actions.>
- Do not edit `AGENTS.md`, `README.md` or `VISION.md` without the maintainer's approval.
- `input/` is gitignored and holds only this project's raw signals. Separate projects never share an input folder, a channel or an agent context. Each channel (a messaging thread, a mailbox, a shared drive) is a dated drop, `input/YYYY-MM-DD - <channel>.md`, one file per day. After reading an item, move it to `input/processed/` and add one line to `input/processed/LEDGER.md`: date, source, what it implied, and where it went (issue, decision, or nothing). Which agent profile may read a channel is named in this file. A restricted channel is never sent to an external service or to an agent without clearance. Anything that would change the vision, roadmap or architecture is raised with the maintainer before acting. If the relay is down, say so once and continue. Never open <files agents must not read>.
- Shared skills live in https://github.com/krantikaridev/agent-skills and are not copied into this repository. Copy a skill only when it needs project-specific items. The maintainer-review checklist is the usual case. The list is in `docs/AGENT_HARNESS.md`. Issues, pull requests and documents follow `skills/two-reader-writing/SKILL.md` (https://github.com/krantikaridev/agent-skills/blob/main/skills/two-reader-writing/SKILL.md).
- Before asking for review, run the project's maintainer-review checklist. If the project has no checklist yet, build it from the maintainer's past comments first. In the pull request body, name only the items that changed something.
- Size work with the estimation skill: a `size:*` bucket, agent-hours, and fresh input, output and cached-read tokens (https://github.com/krantikaridev/agent-skills/blob/main/skills/estimation/SKILL.md).
- Email, WhatsApp and Drive drops are `scripts/drops/gmail-drop.sh`, `scripts/drops/whatsapp-drop.sh` and `scripts/drops/drive-drop.sh`. Placeholders live in `config/` and `docs/DRIVE.md`. When `CURRENT_PROFILE` is set, only the profile named on that route may read the channel.
- Documents live in one Drive folder. The folder ID placeholder is in `docs/DRIVE.md`. Do not commit documents or large binaries. `scripts/checks/no-large-files.sh` rejects a tracked file over 1 MiB.
- The tester profile in `docs/TESTER.md` reads the hosted demo and files usability issues. It never writes code. How it tests is the shared chrome-testing skill (`skills/chrome-testing/SKILL.md` in the agent-skills repository). Do not copy that skill into this project.
- Chrome, Docker, one Python and Homebrew are installed once for the Mac. The bootstrap checks them and does not install a per-profile copy. Heavy agents such as Harness or Hermes stay off unless `heavy_agents=yes` in `config/profile.conf`.
- After a profile is created, `scripts/checks/profile-budget.sh` records CPU, RAM, login items and LaunchAgents and exits non-zero when one is over `config/profile-budget.conf`.
- A new project runs `bash scripts/bootstrap-new-project.sh --check` (writes nothing), then the manual steps in `docs/NEW-PROJECT-CHECKLIST.md`.
- Keep changes small. Update the docs a change affects in the same pull request. Report exactly which checks ran; never state a check passed unless it was executed.

## Development workflow

1. Read the open milestone's questions first. Pick the smallest useful not-started slice. Never start an issue labelled `status:proposed` without explicit approval. Milestones are one to two weeks, with start and target dates on the tracker.
2. Read the code and tests involved before changing them; do not assume planned architecture exists.
3. Add or update focused tests with the change.
4. Run <full test command> and `scripts/checks/check.sh`. That script puts `.venv/bin` first on `PATH` when the virtual environment exists, so lint and format match CI.
5. Wire `scripts/checks/check.sh` as the pre-commit hook and the full test command as the pre-push hook, with the same `PATH` rule. `scripts/checks/pre-tool.sh` is the pre-tool hook. It blocks paths in `scripts/checks/protected-paths.txt`, and it blocks commands in `scripts/checks/heavy-commands.txt` unless `scripts/checks/window.txt` has a non-comment line `open`.
6. Parallel branches use separate worktrees. Link this project's virtual environment into each worktree, or the hooks run different tools than CI.
7. Open the pull request as a draft while the work is in progress and mark it ready once. Push when there is something new to check. Extra pushes spend CI minutes.
8. A hosted deploy runs only from `main`. The deploy script refuses any other branch. After every deploy, run a smoke check on the hosted server itself. Local tests miss permissions and registrations.
9. Every one to two weeks, open a retro from `.github/ISSUE_TEMPLATE/retro.md`. The maintainer accepts or rejects each proposal.

## Code conventions

- <Language, version and environment.>
- One module per cohesive concept; split a module when it passes about 400 lines or gains a second concern.
- Names use terms from `docs/GLOSSARY.md`.
- No duplicated user-facing literals: messages live in one module; repeated test set-up becomes a helper.
- No new dependency without maintainer approval. New dependencies are pinned, licence-checked and at least two weeks old.
