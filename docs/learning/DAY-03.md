# Day 3: Config, a container image, and a locked-down main (30 min)

Who: both of you, in parallel, then together for the last step.
Time: 10:00-10:30 pm.
Goal: the API reads config from the environment, runs in a Docker container, and `develop` and `main` can only change through a reviewed PR with green CI.

## Where we are (from the repo on 2026-12-23)
- CI works. The last runs on `develop` and `main` are green.
- The API has `/` and `/health`. Our charter says `/healthz`, so Day 3 starts by fixing that name.
- No branch protection yet: anyone can push to `main`. Branches were merged locally and pushed. From today, every change goes through a PR.

## Two lanes

| | Sree (Dev lane) | You (Platform lane) |
|---|---|---|
| Branch | `feat/api-config` | `feat/api-dockerfile` |
| Builds | rename route to `/healthz`, add `/version` that reads an env var, tests | Dockerfile and `.dockerignore`, build and run the image locally |
| Concept | configuration from the environment (12-factor) | image layers and caching, non-root user |

Agree the contract first (2 minutes): the health route is `GET /healthz` returning `{"status": "ok"}`. Your Dockerfile and later Kubernetes probes depend on that name.

## Agenda

| Time | Step |
|---|---|
| 10:00-10:04 | Sync: merge the Day 3 setup PR (squash). Pull `develop`. Create your branches. |
| 10:04-10:09 | Learn: images vs containers, layers, and why config comes from env vars (Claude explains). |
| 10:09-10:22 | Build in parallel from the logic notes. |
| 10:22-10:27 | Together: turn on branch protection (steps below). Skills check starts if time allows, otherwise at the start of Day 4. |
| 10:27-10:30 | Claude writes the Day 3 interview doc and the Day 4 list. |

## Learn: container basics in 5 minutes
- An **image** is a read-only package: OS files, Python, your dependencies and your code. A **container** is a running copy of an image.
- An image is built from **layers**, one per Dockerfile instruction. Docker reuses a layer if nothing above it changed. So put the things that change rarely first (dependency files) and things that change often last (your code). Then a small code edit rebuilds in seconds, not minutes.
- **Config via environment variables:** the same image must run on your Mac, in dev and in prod. Only the environment changes. Never bake settings or secrets into the image. In git we keep a `.env.example` listing the names with fake values.
- **Non-root:** a container running as root makes any exploit worse. We create a normal user and run as it.

## Sree's lane: logic notes
1. Change the route `/health` to `/healthz`. Update the test.
2. Add `GET /version`. It returns `{"version": <value>}` where the value is read from the environment variable `APP_VERSION`, and falls back to `"dev"` if not set.
3. Tests: one for the default, one that sets the env var (look up pytest `monkeypatch.setenv`).
4. Move tests into a `tests/` folder and delete the unused `main()` function and the `print` at the bottom of `main.py`. Run `uv run ruff check .`, `uv run ruff format .` and `uv run pytest` before pushing.
5. Push and open a PR into `develop`. Wait for the CI check and ask your partner to review.

## Your lane: logic notes
1. Put a `Dockerfile` next to `pyproject.toml` in `services/api/enterprise-ai-app/`.
2. Base image: a small Python image whose version matches `requires-python` in `pyproject.toml` (3.13, slim variant).
3. Get `uv` into the image by copying the binary from its official image (look up `COPY --from=ghcr.io/astral-sh/uv`).
4. Copy only `pyproject.toml` and `uv.lock` first, then install dependencies without dev tools (`uv sync --locked --no-dev`). This is the cached layer.
5. Then copy the code.
6. Create a non-root user and switch to it with `USER`.
7. Start the server on port 8000, listening on all interfaces (`0.0.0.0`), otherwise it is unreachable from outside the container. FastAPI's `fastapi run` command or `uvicorn` both work.
8. Add a `.dockerignore`: `.venv`, `.git`, `__pycache__`, `.pytest_cache`, `.env*`. It keeps the image small and keeps secrets out.
9. Build and test locally:
```
docker build -t enterprise-ai-api:dev .
docker run --rm -p 8000:8000 -e APP_VERSION=0.1.0 enterprise-ai-api:dev
curl localhost:8000/healthz
```
10. Push and open a PR into `develop`. If `/healthz` is not merged yet, test with the current route and adjust after Sree's PR.

## Together: branch protection (last 5 minutes)
GitHub -> repo **Settings -> Branches -> Add branch ruleset** (or classic protection rule). Create one rule for `develop` and one for `main`:
- Require a pull request before merging, with 1 approval.
- Require review from Code Owners.
- Require status checks to pass: select **lint-and-test**.
- Require branches to be up to date before merging.
- Block force pushes. Restrict deletion.
- Do not allow bypassing (also applies to you as the repo owner).
- Optional: allow only **Squash merge**, and enable "Automatically delete head branches".

After this, you cannot push to `develop` or `main` from your laptop. That is the point.
If the required check is not listed, it has to run once on a PR first. Open any PR to make it appear.

## Skills check (6 questions)
Answer separately from memory, then compare.
1. What is the difference between a Docker image and a container?
2. Why do we copy `pyproject.toml` and `uv.lock` before the rest of the code in a Dockerfile?
3. Why must the app listen on `0.0.0.0` inside a container, and what does `-p 8000:8000` do?
4. Why does the app read `APP_VERSION` from an environment variable instead of a constant in the code? Where do real secrets go, and what goes in `.env.example`?
5. What does a "required status check" do on a protected branch, and why is "do not allow bypassing" worth turning on for a two-person team?
6. Git: protection is on and you must change `develop`. Write the sequence of steps from a new branch to a merged change.

## Fallback
Unfinished work gets pushed as `wip:` and continues on Day 4. Branch protection is the one item to keep: it takes 3 minutes and prevents mistakes for the rest of the project.

## Afterwards
Claude writes `docs/interview-prep/day-03.md` and the Day 4 list.
