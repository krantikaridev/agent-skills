---
name: estimation
description: "Estimate a milestone, epic, feature or story in agent-hours and in fresh input, output and cached-read tokens, record the actuals against that estimate, and recalibrate the bands. Use when choosing between options or sizing work before it starts."
status: draft
---

# Estimation

Status: draft. The hour buckets below are the repository's `size:*` labels. The token bands are one seed plus unmeasured fractions of that seed. Quote a band as a guess until two actuals for that bucket have landed inside it.

This skill does not add a second scale. `size:S`, `size:M`, `size:L` and `size:XL` stay the buckets. The label text is the agent-hour cap. Fresh input, output and cached reads are estimated here.

## What an estimate contains

For each option, one line:

`estimate: <name> | <bucket> | <agent-hours>h | fresh <n> | output <n> | cached <n> | <one-line assumption>`

- **Agent-hours** are time the agent spends in session, not calendar time waiting on a person.
- **Fresh input** is tokens not served from cache.
- **Output** is generated tokens.
- **Cached reads** are tokens reread from cache. They are large. Do not add them across stories as if each story read new context; a later story rereads earlier context.

If someone says "1M tokens" without a kind, ask which kind. On this seed, a few million is fresh input or output. Cached reads for a feature are on the order of hundreds of millions. Write the assumption on the line.

Give the person the options and wait when they differ by more than one bucket, or by more than a factor of two in fresh input. Do not start the larger option because it looks more thorough.

A milestone or epic is the sum of its stories' agent-hours, fresh input and output, plus the cached-read band of a feature of the same shape (see the seed). Split a piece that lands in `size:XL` before treating it as one estimate.

## Buckets

| Bucket | Agent-hours | Fresh input | Output | Cached reads | Basis |
|---|---|---|---|---|---|
| `size:S` | up to 1 | about 1/8 of L | about 1/8 of L | about 1/8 of L | unmeasured fraction of the seed |
| `size:M` | up to 4 | about half of L | about half of L | about half of L | unmeasured fraction of the seed |
| `size:L` | up to 8 (about one agent-day) | 2-4M | 0.5-1M | 150-300M | seed |
| `size:XL` | more than 8 | above L | above L | above L | split the work |

## Seed

One data point, generic. A 3-story feature (a new module, one API route, one screen panel, about 20 tests) took about one agent-day: roughly 2-4M fresh input tokens, 0.5-1M output tokens and 150-300M cached reads. That is the `size:L` band. `size:S` and `size:M` token bands are that seed scaled by the hour cap, and they are not yet measured.

## Record actuals

When the piece of work finishes, read the harness usage for that work. If the harness does not split cached reads, write `cached unknown`. Do not invent the split.

Comment on the issue, quoting the estimate line under it:

`actual: <bucket> | <agent-hours>h | fresh <n> | output <n> | cached <n or unknown>`

Say whether each figure landed inside the band used for the estimate.

## Recalibrate

After each actual:

- **Inside the band.** Leave the band.
- **Outside once** for that bucket and figure. Leave the band. Note "outside once" on the issue.
- **Outside twice in a row** for the same bucket and figure. Set that figure's band to the minimum and maximum of the two actuals. Keep the old band in the same edit. Use the new band on the next estimate.

Write the adjusted band on the epic and use it for the rest of that project. If the project has its own copy of this skill, edit that copy's table in the same pull request. Do not change this shared seed from one project's actuals. A generic change to the seed is a pull request here with project names removed.

## Check

The person can choose between two options, such as "1M fresh input and 3 agent-hours" and "2M fresh input and 5 agent-hours", and see the bucket and the three token kinds for each. The next estimate in that project uses the band after the rule above, not the band from before the actual.
