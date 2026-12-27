# Day 4: Lock the branches, then Compose and typed settings (30 min)

Who: both of you.
Time: 10:00-10:30 pm.
Goal: nobody can push to `develop` or `main` directly any more, and the API plus a Postgres database start together with one command.

## Where we are (from the repo on 2026-12-27)
- CI is green on `develop`. The API has `/healthz` and `/version`, tests in `tests/`, and a working Dockerfile.
- **Branch protection is not on yet.** It was planned for Day 3 and did not fit. It is the first item today, because everything after it should go through PRs.
- `main` is behind `develop`. It gets updated by a PR, as the first real use of the protected flow.

## Agenda

| Time | Step |
|---|---|
| 10:00-10:10 | **Together:** turn on branch protection (steps below). |
| 10:10-10:14 | **Together:** open a PR `develop` -> `main` and merge it with a merge commit (our rule for `main`). Sree reviews. This proves the protection works. |
| 10:14-10:25 | **In parallel:** the two lanes below. |
| 10:25-10:29 | Skills check (6 questions). |
| 10:29-10:30 | Claude writes the Day 4 interview doc and the Day 5 list. |

## 1. Branch protection (10 minutes, together)

GitHub: repo **Settings -> Rules -> Rulesets -> New branch ruleset** (or **Branches -> Add classic branch protection rule**). Make two rules, one for `develop` and one for `main`:

- Require a pull request before merging, with **1 approval**.
- **Require review from Code Owners** (our CODEOWNERS file picks the reviewer).
- **Require status checks to pass**, and add **lint-and-test**. If it is not in the list, it has to have run once; it has (on pushes to `develop`), so search for it.
- **Require branches to be up to date** before merging.
- Block force pushes and block deletion.
- **No bypass** for anyone, including you as owner.
- In **Settings -> General -> Pull Requests**: allow squash merging and merge commits, turn off rebase merging, and turn on **Automatically delete head branches**.

The repo is public, so these rules are available on the free plan.

Test it right away: try `git push origin develop` with a trivial local commit. It must be rejected. Then reset (`git reset --hard origin/develop`).

Note: because there are only two of you, a PR you open needs the other person's approval. If one of you is not online, the PR waits. That is the intended learning.

## 2. Parallel lanes

| | Sree (Dev lane) | You (Platform lane) |
|---|---|---|
| Branch | `feat/api-settings` | `feat/compose-local` |
| Builds | A typed `Settings` class using `pydantic-settings` | `compose.yaml` that runs `api` and `db` together |

### Sree: logic notes
1. Add the dependency: `uv add pydantic-settings`.
2. Create a `Settings` class (a `BaseSettings` subclass) with fields `app_version` (default `"dev"`) and `database_url` (a string, default pointing to a local Postgres).
3. Configure it to read the `.env` file (look up `model_config = SettingsConfigDict(env_file=".env")`).
4. Create one settings object and use it in `/version` instead of `os.getenv`.
5. Tests: one for the default, one that sets `APP_VERSION` with `monkeypatch.setenv`. Think about how the object is created, so the test sees the new value.
6. Update `.env.example` with both names. Run ruff check, ruff format and pytest, then open the PR into `develop`.

### Your lane: logic notes
1. In the repo, create `compose.yaml` (for example at `services/api/enterprise-ai-app/` or at the repo root, and note your choice in the PR).
2. Service `db`: image `pgvector/pgvector:pg16` (you used it before), environment for the database name, user and password taken from variables, a **named volume** for the data, and a **healthcheck** using `pg_isready`.
3. Service `api`: `build` from the folder with the Dockerfile, port `8000:8000`, `env_file: .env`, and a `DATABASE_URL` whose host is the **service name** `db`, not `localhost`.
4. `depends_on` the database with `condition: service_healthy`, so the API starts only after Postgres accepts connections.
5. Do not write a real password into `compose.yaml`. Read it from `.env`, and add placeholders to `.env.example`.
6. Test: `docker compose up --build`, then `curl localhost:8000/healthz`. Stop with `docker compose down`. Know what `docker compose down -v` does extra.
7. Open the PR into `develop`.

If time is short, push as `wip:` and finish on Day 5.

## Skills check (6 questions)
Answer separately from memory, then compare.
1. What does a **required status check** do on a protected branch, and why turn on "no bypass" in a two-person team?
2. Protection is on and you must change `develop`. Write the steps from a new branch to a merged change.
3. In Compose, why does `depends_on` need `condition: service_healthy`? What goes wrong with plain `depends_on`?
4. Named volume vs bind mount: what is the difference, and what does `docker compose down -v` delete?
5. Why use `pydantic-settings` instead of `os.getenv` for configuration?
6. Inside Compose, the API connects to the database at host `db`, not `localhost`. Why?

Scoring: 1 point per question. Under 4 comes back as the first 5 minutes of Day 5.

## Afterwards
Claude writes `docs/interview-prep/day-04.md` (which also holds the model answers to the questions above) and the Day 5 list.
