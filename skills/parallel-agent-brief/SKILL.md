---
name: parallel-agent-brief
description: "Bring a second agent (another harness or model) into the same repository safely: its own worktree, a brief with files it owns and files it must not touch, a message channel, and a definition of done the orchestrator reviews. Use when an orchestrating agent hands stories to an agent it cannot spawn directly."
---

# Parallel agent brief

Two agents in one repository collide unless ownership is written down. The orchestrator writes a brief; the second agent reads it before anything else.

## Set up

1. **A worktree per agent.** `git worktree add ../<repo>-<agent> -b <agent>/<slug>`. Link the project's virtual environment into that worktree (the same `.venv` the hooks call). Without the link, the hooks run different tools than CI. The second agent never opens or runs git in the orchestrator's checkout.
2. **A channel folder** outside the repository with two append-only files, `<orchestrator>-to-<agent>.md` and `<agent>-to-<orchestrator>.md`. Each side writes only its own file. Heading: `## <SENDER>-<n> · <ISO time with zone> · <TYPE>`; types `STARTED`, `QUESTION`, `BLOCKED`, `REQUEST`, `REVIEW`, `DONE`, `NOTE`; first body line `Re: <message id>` when replying. Same-machine agents on different user profiles use the mac-profile-agent-chat skill instead.
3. **The brief,** `BRIEF.md` in the channel folder, approved by the maintainer.

## The brief contains

- **Role:** the orchestrator assigns stories, reviews and merges; the second agent never merges and never pushes to main or the orchestrator's branches.
- **Where:** the worktree path and branch naming.
- **Assignment:** issue numbers in order.
- **Files you own** and **files you must not touch**, as explicit lists. "If a story seems to need one of these, stop and ask."
- **Rules** copied by reference from `AGENTS.md`: data rules, no new dependencies, no external services, security constraints that tests enforce.
- **Shared machine:** heavy jobs (containers, local models) only after the orchestrator books a window.
- **Definition of done:** acceptance criteria met; the full test suite, lint and format checks pass in the worktree; one commit per story with the tests in the body; a pull request to the stated base branch; a `REVIEW` message with the link.
- **Channel rules:** check for new messages before each story and after each question; short factual messages; no personal data, secrets or passwords.

## Orchestrator duties

- Review the diff yourself, run the tests, and merge or reply with specific changes.
- Re-announce "brief updated" when anything changes.
- Track the second agent's quota or schedule; do not assign work it cannot finish.
