---
name: Question
about: A decision that blocks a milestone. Assign the maintainer and set the milestone it blocks.
title: "Q<n>: "
labels:
  - type:question
  - needs:maintainer
assignees:
  - "<maintainer>"
---

**Needs:** `<maintainer>` to decide <what>. <Why it matters, one sentence.>

Milestone this blocks: `<Milestone name>`

When you create this issue, set the issue type to Question, the milestone it blocks, the assignee `<maintainer>`, labels `type:question` and one `needs:*` (`needs:maintainer`, `needs:product`, `needs:client`, `needs:domain`, or a `needs:*` label this project adds). Make it a sub-issue of that milestone's epic, and set the epic blocked-by this issue, both through the tracker API. A `#n` in the body does not create those links.

## Background

<What the system does at this point, what it does today, and why the question matters.>

## Questions

1. <Question>
   - Options: <a> / <b>
   - Today the system does: <...>

## What happens with the answer

<What changes with each option.>

## References

<details><summary>Technical reference</summary>

<File links. A one-line made-up example if it makes the question concrete.>

</details>
