# Vision

`agent-skills` exists so that the working rules one person learned by running AI agents every day can be picked up by any other agent, on any harness, in an afternoon.
It serves people and agent fleets that set up new repositories, new machines or new agents and do not want to relearn the same lessons.
It owns exactly one thing: portable, plain-Markdown skills, agent role prompts and patterns, each born from a real failure and each checkable.

## Every file earns its place

A skill, agent or pattern enters only when it came out of real work: a mistake that was made, fixed and written down.
Each one says when to use it, the steps, and how to tell that it worked.
A skill that points at a script must ship that script and its test in this repository, or describe the steps without it.
A file that describes something we do not do, or a tool we do not ship, is removed rather than kept as aspiration.
Short beats complete: if a line does not change what an agent does, it goes.

## Generic by construction

Nothing here names a client, employer, product, patient, person, account, private path or local port.
Machine- and person-specific values live in the user's local config as `<placeholders>`.
Domain examples are made up and small enough that a reader from any field follows them.
`scripts/check.py` rejects common leaks (email addresses, home paths, local ports) and a user's own private word list kept outside git; a leak found later is a bug.

## Harness-neutral

Every file is plain Markdown with a short YAML header, readable by Claude Code, Cursor, Cline, opencode, Antigravity, Grok Bot, Hermes or a person.
Model choices are tiers (small, medium, large), not product names, except as an example mapping.
Nothing depends on one vendor's private API, settings screen or memory feature.
Durable knowledge belongs in repository files, never only in a tool's memory or chat history.

## Humans decide, agents prove

Skills keep a person in the loop for direction, approval of plans, money, sending, deleting and permissions.
Agents report only checks they ran, with the command and its result.
When a question blocks work and the person is away, the agent records a provisional decision in the open instead of stopping or deciding silently.
Independence is protected where it matters: whoever writes an evaluation never sees the thing evaluated.

## Scope

This is not a framework, a runtime, an agent product or a package manager.
It holds no career, finance or personal-life tooling, even when the same person built it.
It does not vendor third-party skills; it links them with the commit that was reviewed.
Changes land by pull request, reviewed by the maintainer; the repository runs its own checks in CI.

A change aligns when it adds or sharpens a rule that came from a real failure, stays generic, ships its own check, and an agent on another harness can follow it without asking.
A change should be resisted when it names a private party, references a file or tool that is not here, duplicates an existing skill, or describes an intention rather than a practice.
