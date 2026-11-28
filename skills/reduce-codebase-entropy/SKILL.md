---
name: reduce-codebase-entropy
description: "Run a bounded, approved refactoring epic that moves a codebase toward one source of truth, one standard implementation per job, deep modules and enforced rules: map, plan, migrate every caller, delete the old way, add a guard. Use when duplicated logic, parallel implementations or review comments about copies keep coming back."
---

# Reduce codebase entropy

Adapted from a long-running "architecture entropy reduction" goal prompt (https://x.com/Khazix0918/status/2126324185626734795), bounded so it fits a team that approves work and watches a budget.

## Before starting

- Get the maintainer's yes for this as an epic, with a **scope** (named packages or folders), a **budget** (tokens or hours) and a stop date. Never run it open-ended.
- Work in its own worktree and branch; one commit per completed batch.
- Product decisions, breaking migrations and big architecture changes are recorded as pending (provisional-decision skill) and skipped, not made.

## Target properties

1. **One source of truth** for each rule, data definition, setting, message and design token.
2. **One standard implementation** per meaning; parallel and legacy versions go, unless a real caller or contract needs them.
3. **Deep modules**: complexity inside, a small stable interface outside; no pass-through layers.
4. **High cohesion, low coupling**: clear ownership and dependency direction; no cycles or shared mutable state.
5. **Locality of change**: changing one concept touches one place.
6. **Deletion over accumulation**: a new standard way counts only when every old caller is moved and the old code is deleted in the same change.
7. **Enforced rules**: each agreed rule becomes a check (types, lint, a structural test, CI) so the mess cannot come back.

## Loop (one batch at a time)

1. Map: modules, dependencies, duplicated implementations, and literals repeated across files.
2. Pick the batch with the most duplication removed per line changed.
3. Write or confirm a behaviour baseline (tests that pass before and after).
4. Move every caller to the standard implementation.
5. Delete what it replaces.
6. Add the guard that stops it returning.
7. Run the full checks; a reviewer reads the diff.
8. Record the result in the epic issue and pick the next batch.

**Deletion test** for any abstraction: if this layer were deleted, would complexity disappear or spread to callers? Keep only layers that hide real complexity.

## Never

- New abstractions, folders or interfaces without migrating the old callers.
- Moving files for tidiness alone, or merging concepts that only look alike.
- Changing behaviour, data formats or external contracts.
- Shortening code at the cost of readability.

## Done when

Each core concept has one implementation, each module one job and a clear interface, no cycles, every agreed rule has an automated check, and all tests and contracts are unchanged. Report per batch: what was removed, the guard added, and the exact checks run.
