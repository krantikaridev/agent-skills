---
name: maintainer-review
description: "Distil a maintainer's code-review comments into a project checklist, run that checklist on every pull request before asking for review, and update it from each new review. Use when review comments repeat."
---

# Maintainer review

A maintainer's review time is the scarce resource. Most comments repeat a few themes. Apply those themes before asking for review, so the maintainer's time goes to judgement.

The method in this file is shared. The checklist items belong to one repository. Copy this skill into the project when you add items. Do not add a project's items to the shared copy.

## Build it once

1. Collect the maintainer's review comments: inline comments, review bodies and pull-request conversation. Skip replies the agent posted on the same account. Those replies usually start with "Agreed" or "Done in <sha>".
2. Group the comments into themes. Typical themes are: one source of truth; named constants for domain codes; the same structure in similar code; meaningful names; a design that does not add a second layer; done means seen and documented; writing for both readers. If a theme is already a rule in `AGENTS.md` or another skill, the item points at that rule instead of restating it.
3. Write each theme as checkable items, one line each. Cite the pull request, and quote the maintainer in a few words.
4. Record exceptions the maintainer has accepted (for example a value that stays literal in a test assertion).
5. Store the checklist in the project's copy of this skill. Leave this shared file as the method only.

## Run it every time

Before marking a pull request ready, go through the project's checklist on the diff. Fix what fails, or say why the item does not apply.

In the pull request body, list only the items that changed something. Never paste the whole checklist.

## Learn from every review

After each review, classify every maintainer comment:

- **Already covered but still drawn.** The item was skipped, or it is too vague. Sharpen the wording or add an example.
- **Not covered.** Add an item in the maintainer's words.
- **One-off.** Leave it out.

Commit the checklist change with the next pull request, and say so in the reply.

## Measure

Count the review comments that repeat an earlier one. The count should fall toward zero. If it does not, the checklist is not being run, or its items are vague. Fix that before adding more items.

## Boundaries

The checklist is about how the maintainer thinks, never about confidential content. Share this method. Do not share a repository's items outside that project.
