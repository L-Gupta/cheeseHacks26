# Handling threats

A threat is anything that harms production or could. Log every one in `THREATS.md` when you notice
it, without waiting to be asked, and tell the user.

| Level | Examples | When to fix | Where |
|---|---|---|---|
| **HIGH** | leaked secret, auth bypass, data loss, injection | now: stop current work | its own branch |
| **MEDIUM** | unhandled edge case, stale data, missing retry | after the feature works, before its PR | the feature branch |
| **LOW** | cosmetic glitch, noisy log, small inefficiency | when convenient | whichever branch is convenient |

Between two levels, pick the higher one. A feature branch is not pushed as a PR while a HIGH or
MEDIUM is open. LOW never blocks a PR.

## Fixing a HIGH

1. Commit the current work on the feature branch, and note in `PROGRESS.md` that it is paused.
2. Branch, named by kind, with the ID:
   - `threat/t-08-<name>`: security or data loss
   - `issue/t-08-<name>`: something is broken
   - `fix/t-08-<name>`: anything else
3. Branch from the current feature branch. Exception: if the problem is already on `main`, branch
   from `main`, so the fix can ship without waiting for the feature.
4. Write a test that fails because of the problem, fix it, and run `bash scripts/verify.sh`.
5. Merge the branch back into the feature branch and carry on. If it came from `main`, also open
   its own PR.

For a leaked secret, tell the user to revoke and replace it first. Removing it from the code is not
enough, because it stays in git history.

## Closing any threat

Give each fix its own commit with the ID, such as `fix: retry failed uploads (T-08)`. In the same
commit, reduce the entry to `- T-08: <title>` under Fixed. List every ID fixed on the branch in the
PR description, LOW ones included: "Fixes T-08: retry failed uploads".
