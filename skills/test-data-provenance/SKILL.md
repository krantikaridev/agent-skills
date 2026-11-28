---
name: test-data-provenance
description: "Find, vet and add test data (fixtures, documents, synthetic variants) with recorded source, licence and changes, and with ids that cannot leak the answer. Use when creating or importing fixtures, or when looking for open datasets for development testing."
---

# Test data with provenance

Goal: realistic test inputs whose origin anyone can check, with no real personal data and no licence problems.

## Source priority

1. **Material the project is allowed to use** (for example a sample set a client shared for demos), committed only in the form already approved. Nothing else from the raw-signals folder without the maintainer's approval.
2. **Open synthetic generators** with a permissive licence. Record the generator version and seed.
3. **Synthetic edge variants** written for one test (a missing detail, a contradiction, a negation). Label each synthetic, name the original it derives from and what changed.
4. **Anything else:** check the licence first. Datasets that need a signed data-use agreement are never committed; ask first.

## Layout

One folder per case, named `<source>-<case-id>_<category>_<slug>[_synthetic-<change>]`. Each holds the input as it would arrive, a provenance file (source, licence, date added, derived-from, changes), and the expected answer in a separate file. Generated files are built by a script with a `--check` mode, never edited by hand.

## Rules

- Never commit real personal data. If a source might contain some, stop and ask.
- **Inputs never contain the answer.** Descriptive names live only in folder names, which the system never reads. Ids and titles inside the input are opaque (for example a hash of the folder name). The build script fails on answer words in ids or titles.
- Variants are minimal edits of a sourced original; invent nothing beyond the stated change.
- Every new fixture gets a test that it parses and contains no answer.
- Unclear source or licence becomes a `type:question` issue; the fixture stays test-only until resolved.
- Held-out evaluation cases are written by an independent author (see `agents/heldout-author.md`) and never read by the people tuning the system.
