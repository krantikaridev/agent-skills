# prodstead-spec skills

The six core skills of [prodstead-spec](https://github.com/broadvale-public/prodstead-spec), vendored so a repository made from this template can write and check a specification from day one.

| Item | Value |
|---|---|
| Upstream | https://github.com/broadvale-public/prodstead-spec |
| Version | 0.2.0 (tag `v0.2.0`, commit `e833f49bb3f57a4f79b7a4e099f40620d2dff931`) |
| Licence | MIT, Copyright (c) 2026 Broadvale AI Private Limited. See `LICENSE` in this folder |
| Files | `skills/build-story/SKILL.md`, `skills/import-spec/SKILL.md`, `skills/spec-from-app/SKILL.md`, `skills/write-script/SKILL.md`, `skills/write-spec/SKILL.md`, `skills/write-tests/SKILL.md` |

The files under `skills/` are exactly what `npx prodstead-spec@0.2.0 init` writes to `.prodstead-spec/skills/`. They are unmodified. Upstream links inside them point at the `main` branch of the upstream repository.

- Start with `skills/write-spec/SKILL.md` to write a spec, then `skills/build-story/SKILL.md` to build it.
- The tool needs Node 22 or later. Run it as `npx prodstead-spec@0.2.0 <command>`, for example `check`, `tests`, `verify`, `next` and `status`.
- Do not edit the skill files. To update, run `npx prodstead-spec@<version> init --agents claude-code` in a scratch copy, copy the new `.prodstead-spec/skills/` here, and update the version and commit in this file.
- Not included: the editor schema settings in `.vscode/settings.json`, the agent instruction block, and the upstream CLI source, tests and examples. This template ships a minimal starter `spec/` so `npx --yes prodstead-spec@0.2.0 check .` prints `ok` on a fresh copy. Replace that sample when the project writes its own specification.
