# Branch protection

`main` rejects a direct push. Apply the rules with `scripts/protect-main.sh`. Dry-run is the default. `--apply` calls the GitHub API. `--linear-history` also requires a linear history; the default leaves that off.

- Require a pull request.
- Require one approving review.
- Require the status check `ci` (the job in `.github/workflows/ci.yml`).
- Do not allow force-pushes.
- Do not allow deletion of `main`.
- Enforce the rules for administrators.

The repository must already exist and `main` must already have a commit. The command uses the caller's `gh` authentication and does not take a token.
