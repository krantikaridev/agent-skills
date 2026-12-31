---
name: planning-hierarchy
description: "Organise work as milestone, epic, story and question so the big picture is visible. Use when starting a repo's backlog, grooming a long issue list, or deciding where a new issue belongs."
---

# Planning hierarchy

Plan for: $ARGUMENTS

## Levels

| Level | Tracker form | Rule |
|---|---|---|
| Milestone | milestone `M<n>` | Proves one thing. Its title says what you can do when it closes. |
| Epic | issue `type:epic` | One per milestone. Starts as `status:proposed`; the maintainer's yes moves it on. |
| Story | issue `type:story`, sub-issue of an epic | One reviewable pull request. Has a size. |
| Question | issue `type:question`, `needs:<who>` | A decision only a person can make. Sub-issue of the milestone it blocks. |

## Sizes

`size:S` under an hour of agent work, one file or one small change. `size:M` a few hours, several files, follows a given design. `size:L` a day, needs design judgement. `size:XL` split it before starting.

## Steps

1. List the open issues. Group them by what each would let someone do; each group is a candidate milestone.
2. Keep to five to eight epics. More means the groups are too fine.
3. Give every story an epic parent and a size. A story with no parent is either not work or belongs to a new epic.
4. Turn every "we need to decide" into a question issue with a named owner. Never bury it in a story body.
5. Pin one issue that lists the open questions, the one blocking most work first. Refresh it when a question closes.

## Do not

- Delete or rename labels or milestones other automation reads. Add the new scheme beside the old and alias (see `skills/labels-and-tagging/SKILL.md`).
- Edit more than 50 issues in one batch, and write the list of what changed first so it can be rolled back.
