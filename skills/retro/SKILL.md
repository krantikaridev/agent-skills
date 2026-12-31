---
name: retro
description: "Run a one-to-two-week retro that ends in numbered proposals the maintainer accepts or rejects. Use every one or two weeks, or after a run of repeated review failures."
---

# Retro

Retro for: $ARGUMENTS

## Steps

1. Cover the last one to two weeks only. Read closed pull requests, review comments and failed checks. Do not copy status that already lives on issues.
2. Find repeats: a review comment or failure that appeared more than once. Each repeat becomes a checklist line in a rule, skill or check, so the next review does not need to say it.
3. Open one issue from the template below, `type:retro`, titled `Retro: <YYYY-MM-DD>`, with `needs:<maintainer>`.
4. One proposal per numbered item. Each says what accept means (what the agent does next); reject means leave it.
5. Do not change any rule until the maintainer accepts that item.

## Template

```markdown
**Needs:** `<maintainer>` to accept or reject each proposal.

## What happened
<Two or three sentences a new reader can follow.>

## Proposals
1. <Change to a rule, a skill or a check.>
   - Accept means: <what the agent does next>
   - Reject means: leave it

## Repeats
<Repeated review comments or failures and the checklist item that now covers them, or "none".>
```

Also record the weekly ratio from `skills/estimate-vs-actual/SKILL.md` under "What happened".
