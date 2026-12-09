---
name: epic
description: "Run a multi-story piece of work end to end: understand, decompose into stories, get explicit approval, delegate to role agents, verify every diff, summarize. Use for any milestone or feature that needs more than one commit. Never starts implementation without the maintainer's yes in this session."
---

# Epic

Run an epic for: $ARGUMENTS

Never start implementation without the maintainer's explicit approval of the story plan in this session.

## 1. Understand

- Read `AGENTS.md`, `VISION.md`, `docs/ROADMAP.md`, the epic issue's acceptance criteria and dependencies, and open `type:question` issues that touch it.
- Read the actual code and tests. Separate what exists from what planning text describes.
- Apply the vision's accept/resist test. If the epic fails it, say so and stop.

## 2. Clarify

State the outcome in one or two sentences and the acceptance criteria you will hold it to. Ask only what the repository and earlier decisions cannot answer; do not make product decisions for the maintainer. If the maintainer is away, use the provisional-decision skill.

## 3. Decompose into stories

For each story: id and title, objective, exact scope and out of scope, files, dependencies, acceptance criteria, tests, and a size from the estimation skill (`skills/estimation/SKILL.md`: bucket, agent-hours, fresh input, output, cached reads). Name the agent:
- `story-worker` (small model): one file, fully specified, no design choices.
- `feature-builder` (medium model): multi-file or non-trivial logic following an approved design.
- main agent: anything needing architectural or product judgment.

Two stories are independent only if they touch disjoint files and neither needs the other's output.

Domain logic is reviewed before it is built: any spec, rule table, answer key or design that encodes domain decisions gets a `domain-advisor` review first, and its findings are applied or recorded as questions. Reviewing after implementation forces rework.

Nobody who builds the system reads held-out evaluation material; results from it are reported as totals.

## 4. Present for approval

Show the plan and stop. Wait for an explicit yes. Apply requested changes and re-present.

After approval, record it in the tracker: one issue per story (`type:story`, the epic's milestone, the story text as body), linked as sub-issues of the epic. Open questions become `type:question` issues. Never create issues for an unapproved plan.

## 5. Delegate

- Pass each agent the full story text, file paths and verification commands; agents start without this conversation.
- Run independent stories in parallel, at most two or three agents at once; run dependent or overlapping ones in sequence.

## 6. Verify

- Read every diff yourself against the story's criteria and scope.
- Run the full test suite and story-specific checks. Screen changes are not done until someone has looked at the screen in the real launch path; screen stories follow the ux-review skill.
- Send back failures or scope creep with specific instructions; do not paper over them.

## 7. Summarize

Per story: status, files, exact tests and outcomes, deviations. Close story issues only with evidence (commit or pull request). Recommend the next step.

## Git

- One branch per epic from up-to-date main: `feat/<milestone>-<slug>`.
- One commit per verified story, story id in the subject, tests in the body, a reference to the story issue.
- One pull request when the acceptance criteria are verified, closing each finished story. Never merge it unless the maintainer says so for that pull request.
- Subagents never commit; the main agent commits after verification.
