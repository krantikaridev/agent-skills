# Skill map

Shared skills stay in the agent-skills repository. Paths are listed in `docs/AGENT_HARNESS.md`. This file records which ones this project uses, and which are copied locally.

| Skill | Used how | Copied locally | Why |
|---|---|---|---|
| agent-ready-repo | From the shared repository | No | The template already came from it |
| epic | From the shared repository | No | Nothing in it is project-specific |
| two-reader-writing | From the shared repository | No | Nothing in it is project-specific |
| estimation | From the shared repository | No | The draft scale is shared. A project's adjusted bands stay on its issues |
| ux-review | From the shared repository | No | Nothing in it is project-specific |
| maintainer-review | From the shared repository until the checklist has items | Copy when items exist | The items belong to this project |
| mac | From the shared repository | No | `sudo -n` for a command covered by sudoers. If it fails, the sudoers rule is not installed yet |
| chrome-testing | From the shared repository | No | One skill for every profile. This template does not carry a copy |
| prodstead-spec (specification) | `.prodstead-spec/skills/<skill>/SKILL.md`, vendored from broadvale-public/prodstead-spec v0.2.0 (MIT) | Yes | A third-party skill, not from agent-skills. Vendored at a pinned version so every repository made from this template has it. See `.prodstead-spec/README.md` |
| Every other shared skill | From the shared repository when the task matches | No | Copy one only when it needs project-specific items, and add the row here with the reason |
