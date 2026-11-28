---
name: verify-open-source
description: "Pass/fail check that a public repository is a credible v0.1 someone can clone and run. Use before naming a repository on a form, listing it as a project, or announcing it."
---

# Verify open source

A pass means a stranger can clone the repository, run the quickstart, and understand what it does from three lines. A repository that fails is a to-do, not a showcase.

Every check fails closed: a missing file, an unreadable or private repository is FAIL or BLOCKED, never a silent pass (see the verify-pattern skill).

## Check 1: the files exist

`gh api repos/<owner>/<repo>/contents --jq '.[].name'` lists a `LICENSE` and a `README.md`.

## Check 2: the README explains and the quickstart runs

The first three lines of the README say what it does. In a fresh clone in a temporary folder, the quickstart commands run without errors.

## Check 3: at least one test passes

The repository's test command runs and passes in the fresh clone, or CI on the default branch is green (`gh run list --branch main --limit 1`).

## Check 4: a tagged release

`gh release list --repo <owner>/<repo> --limit 1` returns a release.

## Check 5: nothing private

No secrets or personal data: search the tree for email addresses, home paths, tokens and the owner's private word list. (This repository's `scripts/check.py --path <clone>` does that.)

## Check 6: a way in for contributors

A contributing guide, or at least one open issue labelled for newcomers.

## Overall

All checks pass, or the repository is not ready to name. The closest one to a pass is the one that goes on the form; the rest get an issue.
