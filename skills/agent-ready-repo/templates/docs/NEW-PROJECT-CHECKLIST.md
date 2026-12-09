# New project checklist

`scripts/bootstrap-new-project.sh --check` prints these steps in order and writes nothing. Without `--check` it does the scripted rows and stops at a human gate. Running it again does not duplicate a ledger line or a repository.

Windows is not supported yet. The script says so and stops.

| Step | What | Who does it |
|---|---|---|
| 1 | Mac profile. Set `path` in `config/profile-script.conf` to the operator's profile-creation script, then run it | Script on macOS when the path is set and `id -Gn` includes `admin`. Otherwise `su <admin-user>`, then sudo, as in the mac skill (`skills/mac/SKILL.md`). On any other host, do this step on a Mac |
| 2 | A mailbox for that profile. Primary account `<org-google-account>`, fallback `<personal-google-account>`, in `config/gmail-account.conf` | Manual. Phone verification is human-only. The script pauses until `phone_verified=yes` |
| 3 | Sign the profile into Chrome | Manual |
| 4 | One shared Drive folder. The placeholder ID is in `docs/DRIVE.md` | Manual folder. The pointer file is already in the template |
| 5 | Repository from this template: `gh repo create <github-owner>/<repo-name> --template <template-owner/template-repo> --private` | Script once `config/new-repo.conf` has no placeholders and `gh` is on PATH. A second run keeps the repository |
| 6 | Ingestion. `scripts/drops/gmail-drop.sh`, `scripts/drops/whatsapp-drop.sh`, `scripts/drops/drive-drop.sh` write dated drops and ledger lines | Script after the placeholders in `config/gmail-drop.conf`, `config/whatsapp-drop/routes.conf` and `docs/DRIVE.md` are replaced. Until then each hook skips |
| 7 | Draft `VISION.md`, `docs/ROADMAP.md` and the first milestones from the drops | The prompt in `docs/prompts/after-first-ingestion.md`. The maintainer approves. The script does not write those files |

No step takes a password or a token. `su` and `sudo` prompt for it. Do not write it down.
