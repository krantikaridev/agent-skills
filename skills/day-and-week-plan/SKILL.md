---
name: day-and-week-plan
description: "Write a short day or week plan from the tracker: ranked items, a budget, and what is blocked on whom. Use at the start of a day or week, or when the queue is empty or full of blocked items."
---

# Day and week plan

Plan for: $ARGUMENTS

## Day plan

1. Pull open issues that are not `status:blocked` and have no `needs:` for someone else.
2. Rank by `priority:` first, then by what unblocks the most other work.
3. Keep ten ranked items; at least three must be ready to start now. If fewer than three are ready, the plan's first job is to unblock or find work.
4. Next to each item write its size and an estimate (see `skills/estimate-vs-actual/SKILL.md`). Stop adding items when the estimates reach the budget you have today.
5. List blocked items as `<issue> waits on <person> for <one thing>`. Send each person that one thing now, not at the end of the day.
6. When an item blocks, start the next one. Do not wait.

## Week plan

1. Look back: what was planned, what finished, the ratio from `estimate-vs-actual`.
2. Choose the one milestone to move this week and the stories that move it.
3. Scale the estimates by last week's ratio, so the plan fits what really happens.
4. Name the one decision from the maintainer that would most speed things up.

## Output

A message of under 15 lines: ranked items, the blocked list, the one ask. Answer first. Do not repeat status that lives on the issues.
