# Pattern: hooks - move expensive rules from prompts into checks

A rule in `AGENTS.md` is a request: the model weighs it against everything else in context, and at step 40 it may decide this case is the exception.
A hook is a script the harness runs on every matching event, whether or not the model remembers the rule, and it can block the action.
(Idea and framing from "Hooks: how to turn your CLAUDE.md rules into checks the agent can't skip", https://x.com/martynov014/status/2124424561278247060.)

## Sorting rule

If breaking a rule is annoying, keep it in the rules file.
If breaking it is expensive (lost data, leaked data, a broken shared machine, a red main branch), make it a hook.
Judgment stays in prose; hooks check facts a script can decide.

## Events that carry most setups

| Event | Use it for |
|---|---|
| Before a tool runs | Block forbidden paths and commands; require a booked window for heavy jobs |
| After a tool runs | Format or lint the file just edited; record what happened |
| End of turn | Refuse "done" while the fast checks fail |
| Prompt submitted | Add context the agent must see (current window, today's date) |
| Session start | Load the rules digest and open loops |

The hook receives the event as JSON on standard input (tool name, input, working directory) and answers with an exit code.
In Claude Code: exit 0 allows, exit 2 blocks and sends standard error back to the model as the reason, any other code is a non-blocking error.
Hooks live in the project's `.claude/settings.json` (shared) or the user's settings (personal). Other harnesses: use their hook or plugin mechanism, and git hooks plus CI as the fallback that every harness shares.

## Hooks worth writing first

1. **Forbidden paths.** Block reads, searches and shell commands that touch folders agents must never open (held-out evaluation data, personal files). The block message names the rule.
2. **Shared-machine window guard.** Block container, local-model and other heavy commands unless the window file shows an active grant that has not ended. This turns "ask first" into a fact.
3. **Lint after edit.** Run the formatter and linter on the file just changed and feed failures back at once, instead of at commit time.
4. **Checks before commit.** Lint, format check and generated-file checks before `git commit`; a failure blocks the commit.
5. **Dependency adds ask.** Stop on package-manager add or install commands and ask the person.
6. **Done means checked.** At the end of a turn, if product code changed since the last passing run, run the fast tests and block "done" while they fail. Keep it under about 30 seconds; leave the full suite to CI.

## Rules for the hooks themselves

- Each hook is a small script in the repository with a hermetic test: one allowed case, one blocked case (see the verify-pattern skill).
- Fast and quiet: a hook that takes seconds on every tool call gets disabled.
- Decide fail-closed or fail-open per hook and write it down. Safety guards fail closed; convenience hooks fail open.
- The block message says what rule fired and the one next step, so the agent can recover without guessing.
- Hooks change the harness configuration, so adding or changing one goes through review like code.
