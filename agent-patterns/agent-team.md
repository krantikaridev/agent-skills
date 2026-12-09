# Pattern: a small team of agents on one repository

One orchestrating session, a few role agents, sometimes a second harness. These rules came from retros where something went wrong; each line names the failure it prevents.

## Roles and tiers

- The main session owns direction, architecture, decomposition and final review. It never delegates judgment it would have to re-derive to check.
- Medium-tier agents implement approved multi-file stories; small-tier agents do fully specified single-file work; a large-tier read-only advisor reviews domain logic **before** it is built. (Reviewing after implementation forced a rework.)
- Whoever writes evaluation cases never sees the system, and the team never reads those cases. (A measurement you tuned against is not a measurement.)

## Budget

- Estimate every story with the estimation skill (`skills/estimation/SKILL.md`: size bucket, agent-hours, fresh input, output, cached reads), so a plan can be checked against the remaining allowance.
- At most two or three agents at once. Each spawn starts cold and re-reads context the orchestrator already has.
- Past about 80% of the allowance, defer nice-to-haves and finish what is open.

## Done means

- **Seen, not just tested.** A screen change is done when someone looked at it through the real launch path, not when unit tests pass. (Layout bugs passed every unit test.) A browser regression suite turns each found bug into a test. Procedure: the ux-review skill.
- **Docs in the same change.** Each story updates the docs it affects. Bulk documentation audits arrive late and miss things.
- **No copied literals.** User-facing messages live in one module; repeated test set-up becomes a helper. (Review comments otherwise repeat on every pull request.)
- **Only checks that ran** appear in a report, with the command and result.
- **Delete in the same change.** A new standard way counts only when every old caller is moved and the old code is gone. Two ways of doing one thing is worse than either.
- **Enforce what was agreed.** When review settles a rule (one module for messages, one place for an address), add a check that fails when it is broken: a type checker, a lint rule, a structural test, or a hook (see `agent-patterns/hooks.md`).

## Shared machine

- Heavy jobs (containers, local models) run only inside a window the other user granted, one at a time, never together.
- Window ends are hard: stop five minutes early and write DONE. Take timestamps from the machine clock, not from memory. (An overrun broke the other user's work.)
- A STOP file or a memory warning means stop now, release resources, write STOPPED.

## Shell and scratch

- Scripted batches run in a POSIX shell script, not pasted into an interactive shell with different word-splitting rules.
- Temporary files go in a session scratch folder; scripts worth keeping go in the repository.

## Outside services

- External model APIs receive only synthetic or published material, never client material.
- Asking before any new external service, permission change, access to sensitive data or destructive operation is a rule, not a courtesy.
