# Contributing to agent-skills

This repository holds reusable, tool-agnostic agent skills. Anyone can propose
a skill. Changes land only through a pull request; a maintainer on the
`krantikaridev` account reviews and merges.

## How to add or change a skill

1. Fork or use a collaborator clone, and work on a branch. Do not push
   straight to `main`.
2. Put each skill in `skills/<name>/SKILL.md` and each role agent in
   `agents/<name>.md`, with YAML front matter that includes `name` and
   `description`. Read VISION.md for what is accepted.
3. Open a pull request against `main`. The `krantikaridev` maintainer reviews
   and merges.

Local or profile-specific settings (shared-folder paths, recipient names, and
so on) stay in your own copy or config, not in this repo.

## Checklist

Before you open a pull request, confirm all of the following:

- [ ] **Generic.** No client names, company names, proprietary details, personal
      names, account handles, private paths, or local ports.
- [ ] **Tool-agnostic.** The skill is useful to any agent harness (Claude Code,
      Cursor, Cline, opencode, or similar), not written for one product's
      private APIs or UI.
- [ ] **No secrets or data.** No credentials, keys, tokens, patient or customer
      data, internal URLs, or confidential excerpts.
- [ ] **When to use.** The front-matter `description` (and the body) say when
      the agent should load this skill.
- [ ] **Steps.** The body has a clear sequence the agent can follow, including
      what to write, where to write it, and what never to include.
- [ ] **Earned.** It came from real work, and it says how to tell it worked.
- [ ] **Self-contained.** Every script or file it names is in this repository.
- [ ] **Checks pass.** `python3 scripts/check.py --write-manifest` and
      `python3 -m unittest discover -s tests -v` (see AGENTS.md).

If a pattern is useful in more than one profile or harness, abstract it and
propose it here. Keep the concrete, machine-specific version in your local
skills directory.
