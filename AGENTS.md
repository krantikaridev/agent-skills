# Guidance for contributors and agents

Read [VISION.md](VISION.md) first: its closing test decides what is accepted.

## Rules

- Every skill is `skills/<name>/SKILL.md`; every role agent is `agents/<name>.md`. Front matter has `name` (equal to the folder or file name) and a `description` that says when to use it.
- A skill that refers to a script ships the script and a hermetic test here, or describes the steps without it.
- Nothing names a client, employer, product, patient, person, account, private path or local port. Use `<placeholders>`; the user fills them from local config.
- Model choices are tiers: `small`, `medium`, `large`.
- Every line should change what an agent does. Cut the rest.
- Do not vendor third-party skills; link them with the reviewed commit.

## Before a pull request

```bash
python3 scripts/check.py --write-manifest
python3 -m unittest discover -s tests -v
```

Keep a private word list (names that must never appear) in `.private-words` at the root or in the file named by `$AGENT_SKILLS_PRIVATE_WORDS`; it is gitignored and the check reads it.

Pull requests go from a branch to `main`; the maintainer reviews and merges. Report the exact commands you ran and their results.
