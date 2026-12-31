---
name: labels-and-tagging
description: "A small generic label catalog and the rule to alias, not delete. Use when adding labels to an issue tracker, cleaning up a long label list, or proposing a relabel across many issues."
---

# Labels and tagging

## Catalog

Use these families. Add one only when an existing one cannot say it.

| Family | Values | Meaning |
|---|---|---|
| `type:` | `epic`, `story`, `question`, `bug`, `retro` | What the issue is. Exactly one. |
| `size:` | `S`, `M`, `L`, `XL` | See `skills/planning-hierarchy/SKILL.md`. Stories only. |
| `priority:` | `P0`..`P3` | P0 blocks everything else. |
| `status:` | `proposed`, `blocked`, `provisional` | Only when not plainly open. |
| `needs:` | `<person or role>` | Whose action is awaited. Remove it when done. |
| `lane:` | `<agent or team>` | Who may pick it up. |

## Aliasing instead of deleting

Other scripts read labels by name. Deleting or renaming one silently breaks them.

1. Search the repo's scripts and workflows for the old name before touching it.
2. Create the new label. Put both on issues during a transition.
3. Change the readers, then stop applying the old one. Leave it defined, with a description "alias of `<new>`".
4. Remove an old label only when nothing references it and the maintainer says so.

## Relabelling many issues

1. Write a dry-run table: issue, current labels, proposed labels. No writes.
2. The maintainer reviews the table.
3. Apply in batches of 50 and save the list of changes so each batch can be reversed.
