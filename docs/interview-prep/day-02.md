# Interview prep, Day 2: First API endpoint and first CI pipeline

Covered in session: FastAPI health endpoint with a test, GitHub Actions workflow anatomy, `uv` and the lock file, pytest discovery, ruff, and debugging a broken workflow file.

## Questions with model answers

**1. Your branch is old and `develop` has moved. How do you update it?**
```
git fetch
git switch my-branch
git rebase origin/develop      # or: git merge origin/develop
```
Rebase gives a straight history and is fine on a branch only you use. Merge is safer if others share the branch. Both can stop with conflicts: fix the file, `git add`, then `git rebase --continue` or `git commit`.

**2. Job vs step? Which key starts a workflow?**
A job is a group of work that runs on its own fresh runner (virtual machine). Jobs run in parallel unless `needs:` orders them, and they do not share files. A step is one command (`run:`) or one ready-made action (`uses:`) inside a job, and steps of the same job share the machine. The `on:` key says when the workflow starts (for example `pull_request`, `push`, `schedule`, `workflow_dispatch`).

**3. Why commit `uv.lock`?**
It pins the exact version of every dependency, including indirect ones. With the lock file, CI and every laptop install the same versions, and `uv sync --locked` fails if the lock is out of date. Without it, CI could install a newer version than you tested, and a build that passed yesterday can fail today without any code change.

**4. pytest prints "collected 0 items". Why?**
- The file or function name does not match: files must be `test_*.py` or `*_test.py`, functions must start with `test`.
- pytest ran in the wrong folder or was pointed at a folder that has no tests (for example `pytest tests` when the tests are in the project root).
- The test lives in the app file instead of a test file.

**5. A teammate wants an AWS key in `ci.yml`. What do you say?**
No. The workflow file is in git history and, in a public repo, visible to everyone. Put the value in GitHub **Settings -> Secrets and variables -> Actions** and read it as `${{ secrets.NAME }}`. For AWS specifically, prefer OIDC so there is no long-lived key at all. If a key was already committed, revoke it first.

**6. Run the workflow only when `services/api/` changes?**
Add a `paths:` filter under the trigger, for example `on: pull_request: paths: ["services/api/**"]`. It saves CI minutes and avoids slow checks on docs-only changes. Caution: if a check is required by branch protection, a skipped workflow can leave the PR waiting, so use it with care.

## Real bugs we found in our own `ci.yml` (good interview story)
1. `jobs:` was indented under `on:`, so the workflow was invalid. YAML indentation is structure.
2. `uses: actions/checkout` had no `@version`. Actions must be pinned to a version.
3. Python commands ran at the repo root while the project lives in `services/api/enterprise-ai-app`. Fix: `defaults.run.working-directory`.
4. A separate ruff action was used although ruff was already a dev dependency. Simpler: `uv run ruff check .`.
5. `pytest tests` pointed at a folder that did not exist.
Lesson: read the failed run's log, fix the first error, push again. Each failure was 15-20 seconds.

## Also practice saying
- "CI is the machine check before a human review. It does lint, format and tests on every PR."
- "Every job starts on an empty machine, so the first steps always check out the code and install the tools."
- "I use `--locked` in CI so the build fails if the lock file and `pyproject.toml` disagree."

## STAR story prompt
Describe a time a pipeline or build failed and you had to debug it. Situation: which pipeline and why it mattered. Task: you had to get it green. Action: how you read the logs, what you tried first, what the root cause was. Result: time to fix and what you changed so it would not repeat (a local check, a pinned version, a required status check).

## Day 2 self-check
Score yourself without notes: ___ / 6.
