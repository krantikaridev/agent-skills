# Branch protection

`main` rejects a direct push. Apply the rules with `scripts/protect-main.sh`. Dry-run is the default. `--apply` calls the GitHub API. `--reviews 0` is the default. `--linear-history` also requires a linear history; the default leaves that off.

- Require a pull request.
- Require the status check `ci` (the job in `.github/workflows/ci.yml`).
- Do not allow a force-push.
- Do not allow deletion of `main`.
- Enforce the rules for administrators.
- Require `--reviews 0` approving reviews unless you pass another count.

The repository must already exist and `main` must already have a commit. The command uses the caller's `gh` authentication and does not take a token.

## Who approves

When one account authors every change, keep `--reviews 0`. GitHub does not count that account's own review, and a review from an account without write access does not count either. The person who merges checks two things for that exact commit: the verifier accepted it, and the `ci` check is green. That person enforces the gate. It is not a GitHub review count. Use `--reviews 1` only after a second account with write access will review.
