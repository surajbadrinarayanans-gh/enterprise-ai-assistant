# Day 2: First API endpoint and first CI check, built in parallel (30 min)

Who: both of you, at the same time, on two branches.
Time: 10:00-10:30 pm.
Goal: Sree has a tested `/healthz` endpoint on her branch. You have a GitHub Actions workflow that runs ruff and pytest. Both are pushed and have PRs open.

## Two lanes

| | Sree (Dev lane) | You (Platform lane) |
|---|---|---|
| Branch | `feat/api-healthz` | `ci/lint-and-test` |
| Folder | `services/api/` | `.github/workflows/` |
| Builds | FastAPI app, `/healthz`, one test | `ci.yml` that checks any PR |
| Owner file | CODEOWNERS gives you `services/`: Sree. `.github/`: you. | same |

Different folders means no merge conflicts between you today. The one meeting point is the end: your workflow should run on Sree's PR.

## Agenda

| Time | Step |
|---|---|
| 10:00-10:04 | Sync: merge the Day 1 interview notes PR (squash). Both run `git switch develop && git pull`, then create your branch. |
| 10:04-10:09 | Learn: what CI is and how a workflow file is built (Claude explains, below is the summary). |
| 10:09-10:24 | Build in parallel, using the logic notes below. Claude answers questions only. Write the code yourselves. |
| 10:24-10:28 | Skills check: 6 questions, answered separately from memory. |
| 10:28-10:30 | Claude writes the interview doc for Day 2 and the Day 3 list. |

## Learn: CI in 5 minutes

- **CI** (continuous integration) means a machine checks every change before it is merged. A human reviews the idea, the machine checks the boring parts: style, tests, build.
- A **workflow** is a YAML file in `.github/workflows/`. GitHub reads it and runs it for you.
- Its parts, from outside in:
  - `on:` the event that starts it (for us: a pull request into `develop` or `main`).
  - `jobs:` independent groups of work. Each job gets a fresh virtual machine.
  - `runs-on:` which machine type (`ubuntu-latest`).
  - `steps:` the ordered list inside a job. A step either `uses:` a ready-made action or `run:`s a shell command.
- A failing step turns the PR check red. Later, branch protection will refuse to merge a red PR. That is the gate.
- Because each job starts on an empty machine, the first steps must always get the code and set up the tools.

## Sree's lane: logic notes

1. Inside `services/api/`, create a uv project and add `fastapi` and `httpx` (httpx is needed by the test client). Dev tools `pytest` and `ruff` go in the dev group.
2. App file: create the FastAPI app and one route, `GET /healthz`, that returns `{"status": "ok"}`.
3. Test file: use `TestClient`, call `/healthz`, assert status code 200 and the JSON body. Name the file `test_*.py` so pytest finds it.
4. Run locally before pushing: `uv run ruff check .` and `uv run pytest`. Both must pass.
5. Commit `pyproject.toml` and `uv.lock` (the lock file pins exact versions so CI installs the same thing). Do not commit `.venv`.
6. Push the branch and open a PR into `develop`.

## Your lane: logic notes

Write `.github/workflows/ci.yml` with these parts, in this order:
1. Name it, trigger on `pull_request` for branches `develop` and `main`.
2. One job, `lint-and-test`, on `ubuntu-latest`.
3. Steps: check out the code (`actions/checkout`), install uv (`astral-sh/setup-uv`), install dependencies from the lock file, run ruff (lint, then format check), run pytest.
4. All Python commands run inside `services/api`. Look up `working-directory` (or `defaults.run.working-directory`).
5. Keep it small. No secrets, no deploy, no matrix. Those come later.
6. Push and open a PR into `develop`. Your PR will show a check only after the API exists, so the check may be red or skipped until Sree's PR is merged. That is fine, and it is the lesson.

If you finish early: add a `concurrency` setting so a new push cancels the older run.

## Meeting point (last 3 minutes of building)

Once Sree's PR is merged, update your branch with the new `develop` (merge or rebase, you choose and explain why) and watch your workflow run on a real project.

## Skills check (6 questions)

Rules as before: no googling, answer separately, then compare. Question 1 revisits Day 1.

1. You created your branch yesterday, and `develop` has moved since (Sree's PR merged). Write the commands to bring your branch up to date, and say whether you chose merge or rebase and why.
2. In a GitHub Actions file, what is the difference between a job and a step? Which key says when a workflow starts?
3. Why do we commit `uv.lock`, and what could go wrong in CI without it?
4. `pytest` finds no tests and prints "collected 0 items". Give two likely causes.
5. A teammate wants to put an AWS access key into `ci.yml` "just for now". What do you say, and where do secrets go instead?
6. Your workflow must run only when files under `services/api/` change. Which key do you add, and why is it useful?

Scoring: 1 point per question. Under 4 comes back as the first 5 minutes of Day 3.

## Afterwards

Claude creates `docs/interview-prep/day-02.md` and the Day 3 list, then both of you commit your own work and push.

## Fallback

If your branches are not finished at 10:30, push them as they are, with `wip:` in the commit message, and finish Day 3 first. Never stay late for this project.
