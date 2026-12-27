# New project checklist

`scripts/bootstrap-new-project.sh --check` prints these steps in order and writes nothing. Without `--check` it does the scripted rows. Running it again does not duplicate a ledger line, a baseline or a repository.

Windows is not supported yet. The script says so and stops.

The person's manual step is creating the Gmail account. Profile creation does not ask for a password.

| Step | What | Who does it |
|---|---|---|
| 1 | Mac-wide software. Chrome, Docker, one Python and Homebrew must already exist. A new profile does not get its own copy. Heavy agents such as Harness or Hermes stay off unless `heavy_agents=yes` in `config/profile.conf` | Script checks on macOS (`scripts/checks/mac-shared-software.sh`). It does not install |
| 1b | Create the profile: `sudo -n /usr/local/libexec/kaf/kaf-new-profiles.sh --apply <profile-name>` | Script, after the name matches `^[a-z][a-z0-9-]{1,30}$` and does not start with a dash. If that script file is missing, stop and say it is missing. If `sudo -n` fails, the sudoers rule is not installed yet. The script never asks for a password |
| 1c | Record CPU, RAM, login items and LaunchAgents, then compare with `config/profile-budget.conf` | Script, immediately after the profile command. `scripts/checks/profile-budget.sh` exits non-zero and names each field that is over budget |
| 2 | A mailbox for that profile. Primary `<org-google-account>`, fallback `<personal-google-account>` | Manual. This is the person's step. Phone verification is human-only. The script pauses until `phone_verified=yes` |
| 3 | Chrome testing | The shared chrome-testing skill. Not a copy in this repository, and not a second Chrome install |
| 4 | One shared Drive folder, named exactly like the repository. Pointer in `docs/DRIVE.md` | Create it, then replace `<drive-folder-id>` in `docs/DRIVE.md` |
| 5 | Repository from this template: `gh repo create <github-owner>/<repo-name> --template <template-owner/template-repo> --private` | Script once `config/new-repo.conf` has no placeholders and `gh` is on PATH. A second run keeps the repository |
| 6 | Ingestion from the Drive folder. `scripts/drops/drive-drop.sh` writes a dated pointer and a ledger line. Messages and email reach the folder through the relay agent | Script after the placeholders are replaced. Until then it skips |
| 7 | Draft `VISION.md`, `docs/ROADMAP.md` and the first milestones from the drops | The prompt in `docs/prompts/after-first-ingestion.md`. The maintainer approves. The script does not write those files |

No step takes a password or a token.
