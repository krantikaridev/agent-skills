# Setup

Load these skills, agents and patterns into a harness, or into a fleet of agents, and prove they took.

## 1. Fetch

```bash
git clone https://github.com/krantikaridev/agent-skills.git
python3 agent-skills/scripts/check.py    # PASS
```

Needs Git and Python 3.9 or later. No accounts, services or spend.

## 2. Load

| Harness | Skills | Role agents | Rules |
|---|---|---|---|
| Claude Code | `.claude/skills/<name>/SKILL.md` (project) or `~/.claude/skills/` (user) | `.claude/agents/<name>.md`; `model:` small=haiku, medium=sonnet, large=opus | `CLAUDE.md` importing `AGENTS.md` |
| Cursor | project skills folder, or `.cursor/rules/` | custom modes with the role prompt | `AGENTS.md` or `.cursor/rules/*.mdc` |
| Cline | skill folders | modes with the role prompt | `.clinerules/` |
| opencode | skills via config | agents via config | `AGENTS.md` |
| Anything else | point it at `skills/` in its rules file: "before a non-trivial task, check whether a skill in `<path>/skills/` matches and load it" | run the role prompt inline | `AGENTS.md` |

For a new repository, start with the `agent-ready-repo` skill: copy `skills/agent-ready-repo/templates/AGENTS.md` and the rest of that folder into the repository root, dry-run `scripts/bootstrap-tracker.sh`, then run it with `--apply`.

## 3. Import into an agent fleet

A fleet manager (one agent that sets up others) can import the whole layer:

1. Read `manifest.json` for the list of skills and agents and their hashes.
2. Copy each `skills/<name>/` folder and each `agents/<name>.md` into the target harness's folders, mapping model tiers.
3. Add the discovery rule from `agent-patterns/rules-ledger.md` to each agent's rules, so skills are looked up, not hoped for.
4. Add the rules from `agent-patterns/agent-team.md` that apply to that fleet's machine and budget.
5. Re-import by comparing hashes in `manifest.json`; a changed hash is a changed skill to review before copying.

Keep machine- and person-specific values (paths, account names, recipients) in the fleet's own local config, never in copied files.

## 4. Test it

1. **Skill load:** ask the agent to use `verify-pattern` to write a check that this folder was cloned correctly. It must name the skill and produce PASS, FAIL or BLOCKED with an evidence line.
2. **Rule reach:** put one rule from `agent-patterns/rules-ledger.md` (the receipt rule) in the harness's rules file, ask for a small task, and confirm the output ends with the receipt fields.
3. **Role agent:** ask the `story-worker` to do a one-file change it is not allowed to finish (it needs a second file). It must stop and report, not improvise.

## 5. Keep it current

`git pull`, then `python3 scripts/check.py`. Review changed hashes in `manifest.json` before re-copying into a harness.

## Troubleshooting

- **The agent ignores skills:** the rules file must say to look skills up before acting (the discovery rule).
- **No skills support:** load the `SKILL.md` body as a prompt; it is plain Markdown.
- **Something looks private:** open an issue; it is a bug.
