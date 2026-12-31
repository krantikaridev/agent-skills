---
name: estimate-vs-actual
description: "Record an estimate on each story and the actuals after, then calibrate weekly with one script. Use when planning work, closing a story, or when plans keep missing their budget."
---

# Estimate vs actual

## Fields

On every story, in its body or a tracker field:

| Field | Meaning |
|---|---|
| `est_cost` | Money, in one stated currency. |
| `est_tokens` | Model tokens, input plus output. |
| `est_hours` | Agent hours. |
| `tier` | `small`, `medium` or `large` model. |
| `blockers` | What must happen first, or `none`. |
| `act_cost`, `act_tokens`, `act_hours` | Filled in when the story closes. |

## Steps

1. Estimate before starting. Write all `est_` fields and the `tier`.
2. When the story closes, fill the `act_` fields from the real usage numbers, not from memory.
3. Once a week export closed stories to a CSV with the columns above plus `id`, and run:

```bash
python3 skills/estimate-vs-actual/scripts/calibrate.py stories.csv
```

It prints, per tier, the median of actual over estimate for hours and tokens. A ratio of 1.5 means work takes one and a half times the estimate: multiply next week's estimates by 1.5.

4. Rows missing an estimate or an actual are counted as skipped, never guessed.
5. With fewer than five rows in a tier, treat the ratio as a hint only.
