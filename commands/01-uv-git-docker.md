# Commands cheat sheet, Days 1-3 (uv, pytest, ruff, git, GitHub CLI, Docker)

Every command here was used in the project or is the direct partner of one that was. For each: what it does and what to say in an interview.
Run Python commands from `services/api/enterprise-ai-app/` unless noted.

---

## 1. uv (Python project and dependencies)

| Command | What it does |
|---|---|
| `uv init` | Creates a project: `pyproject.toml`, `.python-version`, `main.py`. Run inside the folder (or `uv init name`). |
| `uv add "fastapi[standard]"` | Adds FastAPI plus uvicorn and other extras to `pyproject.toml` and `uv.lock`, and installs it. **Quote it**: in zsh, `[ ]` is a wildcard and the unquoted form fails. |
| `uv add "httpx[standard]"` | HTTP client; FastAPI's `TestClient` needs it. |
| `uv add --dev pytest ruff` | Adds tools to the **dev** group only. They are skipped by `--no-dev` (used in Docker). |
| `uv remove <pkg>` | Removes a dependency and updates the lock. |
| `uv lock` | Re-resolves versions and rewrites `uv.lock` without installing. |
| `uv sync` | Creates `.venv` and installs exactly what the lock says (updates the lock if outdated). |
| `uv sync --locked` | Same, but **fails** if `uv.lock` and `pyproject.toml` disagree. Used in CI and Docker. |
| `uv sync --locked --no-dev` | Production install: lock must match, no dev tools. Used in the Dockerfile. |
| `uv run <cmd>` | Runs a command inside the project's `.venv`, no manual activation. |
| `uv run --env-file .env <cmd>` | Loads variables from `.env` into the process first (Python does not read `.env` itself). |

Interview line: "`uv.lock` pins every dependency, including indirect ones. I use `--locked` in CI so the build fails instead of silently changing versions."

## 2. Run, test, lint

| Command | What it does |
|---|---|
| `uv run fastapi dev main.py` | Dev server with auto-reload on code changes. |
| `uv run uvicorn main:app --host 0.0.0.0 --port 8000` | Production-style start. `main:app` = file `main.py`, variable `app`. |
| `uv run pytest` | Runs tests. Finds `test_*.py` or `*_test.py`, functions named `test_*`. |
| `uv run pytest -q` / `-x` / `-k name` | Quiet / stop at first failure / run tests matching a name. |
| `uv run ruff check .` | Lint: finds unused imports, undefined names, and so on. |
| `uv run ruff check . --fix` | Lint and auto-fix what is safe. |
| `uv run ruff format .` | **Rewrites** files into the standard layout. |
| `uv run ruff format --check .` | **Only checks**; exit code 1 if a file would change. CI uses this. |
| `curl localhost:8000/healthz` | Calls the running API. |

The three CI checks, in order: `ruff check .`, `ruff format --check .`, `pytest`. Run them yourself before every push.

---

## 3. Git

### Daily flow
| Command | What it does |
|---|---|
| `git status -sb` | Short status with branch and ahead/behind. |
| `git switch develop` | Change branch. |
| `git pull` | `fetch` + `merge` of the remote branch into the current one. |
| `git switch -c feat/api-settings` | Create a branch from where you are and switch to it. |
| `git add <file>` / `git add -A` | Stage a file / everything. |
| `git commit -m "feat: add settings"` | Commit. Use Conventional Commits: `feat:`, `fix:`, `docs:`, `chore:`, `style:`, `test:`. |
| `git push -u origin feat/api-settings` | First push; `-u` links local to remote so later `git push` works alone. |

### Look around
| Command | What it does |
|---|---|
| `git log --oneline --graph --all -15` | Compact history with branches drawn. |
| `git branch -a -vv` | All branches, their upstream, and ahead/behind. |
| `git diff` / `git diff --cached` | Unstaged changes / staged changes. |
| `git diff develop origin/develop` | Local vs remote branch. |
| `git merge-base A B` | The commit where two branches split. If it equals one tip, there can be no conflict. |
| `git remote -v` | Where `origin` points. |

### fetch vs pull
- `git fetch` downloads new commits and updates `origin/develop` only. Your local `develop` does not move. Look with `git log origin/develop`.
- `git pull` = `git fetch` + `git merge origin/develop`. It moves your branch.

### Stay in sync
| Command | What it does |
|---|---|
| `git fetch --prune` | Fetch and drop references to branches deleted on the remote. |
| `git merge origin/develop` | Bring `develop` into your branch (adds a merge commit). |
| `git rebase origin/develop` | Replay your commits on top of the latest `develop` (straight history). Never on a branch others already pulled. |
| `git rebase --continue` / `--abort` | After fixing a conflict / cancel the rebase. |
| `git merge --abort` | Cancel a merge that hit conflicts. |

### Squash
| Command | What it does |
|---|---|
| `git merge --squash feat/x` then `git commit -m "..."` | Combine a branch into one commit on the current branch. It does not commit by itself. |
| `git reset --soft HEAD~3` then `git commit` | Squash your last 3 local commits into one. |
| `git branch -D feat/x` | Force-delete (needed after a squash, because git does not see the branch as merged). |

### Undo: reset, revert, stash
Start from this history, where C holds a mistake (say a secret): `A - B - C (HEAD)`

| Command | HEAD moves to | The changes from C |
|---|---|---|
| `git reset --soft HEAD~1` | B | stay **staged**. Fix the file, commit again. Nothing lost. |
| `git reset --mixed HEAD~1` (default) | B | stay in your files, **unstaged**. |
| `git reset --hard HEAD~1` | B | **deleted** from your files. Also wipes any uncommitted work. Dangerous. |
| `git revert HEAD` | D (new commit) | undone by a **new commit** on top: `A - B - C - D`. History keeps C. |

- `reset` rewrites history: only for commits you have **not pushed**.
- `revert` is for commits already pushed or shared: it adds an "undo" commit and rewrites nothing.
- **Secret pushed:** revoke/rotate the key first. Revert or reset does not remove it from history, and anyone could have copied it.
- Lost something after a `--hard`? `git reflog` shows where HEAD used to be, and `git reset --hard <old-sha>` goes back.

| Command | What it does |
|---|---|
| `git stash` / `git stash -u` | Save uncommitted work (`-u` includes untracked files) and clean the tree. |
| `git stash list` / `git stash pop` | See saved stashes / restore the latest one. |
| `git restore <file>` | Discard changes in a file. |
| `git checkout <branch> -- <file>` | Copy one file from another branch. |

### Conflict markers
```
<<<<<<< HEAD
current branch's version (what you are on)
=======
incoming version (the branch being merged in)
>>>>>>> feat/x
```
Edit to the final text, delete the 3 marker lines, `git add <file>`, then `git commit` (or `git rebase --continue`). During a **rebase** the sides flip: HEAD is the branch you rebase onto, "incoming" is your own commit.

### Delete branches
| Command | What it does |
|---|---|
| `git branch -d feat/x` | Delete a merged local branch (safe). |
| `git push origin --delete feat/x` | Delete the branch on GitHub. |
| `git push --force-with-lease` | Force push that refuses if someone else pushed meanwhile. Only for your own branch. |

---

## 4. GitHub CLI

| Command | What it does |
|---|---|
| `gh auth status` | Who you are logged in as. |
| `gh pr list --state all` | List pull requests. |
| `gh pr create --base develop --fill` | Open a PR into `develop` from the current branch. |
| `gh run list --limit 5` | Recent CI runs with pass/fail. |
| `gh run view <id> --log-failed` | Only the failed steps' log. Fastest way to read a red build. |

---

## 5. Docker

### Build and run
| Command | What it does |
|---|---|
| `docker build -t enterprise-ai-api:dev .` | Build an image from the Dockerfile in `.`; `-t` names and tags it. |
| `docker run --rm -p 8000:8000 --env-file .env enterprise-ai-api:dev` | Run it. `--rm` deletes the container on exit; `-p host:container` publishes the port; `--env-file` injects variables at run time. |
| `docker run -d --name api ...` | `-d` runs in the background; `--name` names the container. |
| `docker run --rm enterprise-ai-api:dev whoami` | Run a one-off command. Should print `appuser`. |
| `docker run --rm enterprise-ai-api:dev ls -a /app` | Check what is inside. `.env` must not be there. |

### Inspect and clean
| Command | What it does |
|---|---|
| `docker ps` / `docker ps -a` | Running containers / all, including stopped. |
| `docker logs -f api` | Follow a container's output. |
| `docker exec -it api sh` | Open a shell inside a running container. |
| `docker stop api` / `docker rm api` | Stop / remove a container. |
| `docker images` | List local images. |
| `docker rmi <image>` | Delete an image. |
| `docker inspect <image>` | Full metadata (layers, env, user, platform). |
| `docker system df` | How much disk Docker uses. |
| `docker system prune` | Remove stopped containers and unused data. Read the prompt first. |

### Registry
| Command | What it does |
|---|---|
| `docker login` | Authenticate to Docker Hub. |
| `docker tag enterprise-ai-api:dev user/repo:api-dev` | Add a second name. A reference is `repo:tag`, **one colon only**. |
| `docker push user/repo:api-dev` | Upload. |
| `docker pull user/repo:api-dev` | Download by tag. |
| `docker pull user/repo@sha256:...` | Download by digest (exact, immutable). |
| `docker buildx build --platform linux/amd64,linux/arm64 -t user/repo:api-dev --push .` | Multi-architecture build. Needed to run an Apple Silicon image on x86 servers. |

### Tag vs digest, with an example
```
user/repo:api-dev                  <- tag: a label, movable
user/repo@sha256:34c2150fb955...   <- digest: hash of the exact bytes, never changes
```
Today `api-dev` points to build 1. Push a new build with the same tag, and `api-dev` now points to build 2, while build 1's digest still names build 1. So: **deploy by digest or commit-SHA tag**, never by `latest` or a movable tag, otherwise "the same tag" can mean different code on two servers.

### Dockerfile instructions (know each in one line)
| Instruction | Meaning |
|---|---|
| `FROM python:3.13-slim` | Base image. |
| `WORKDIR /app` | Directory for all following commands. |
| `COPY --from=ghcr.io/astral-sh/uv:<ver> /uv /uvx /bin/` | Take the uv binary from another image. |
| `COPY pyproject.toml uv.lock ./` | Dependency files first, so the install layer stays cached. |
| `RUN uv sync --locked --no-dev` | Install production dependencies. |
| `COPY . .` | Then the code (guarded by `.dockerignore`). |
| `RUN groupadd -g 1001 appgroup && useradd -m -u 1001 -g appgroup appuser` | Fixed numeric non-root user. |
| `USER appuser` | Everything after runs as that user. |
| `ENV PATH="/app/.venv/bin:$PATH"` | So `uvicorn` is found. |
| `CMD ["uvicorn","main:app","--host","0.0.0.0","--port","8000"]` | Default start command. Bind `0.0.0.0` or the port is unreachable. |

`.dockerignore` must list `.venv`, `.git`, `.env`, caches and `tests`. Without it, `COPY . .` copies your Mac `.venv` over the Linux one (broken shebang: "no such file or directory") and bakes `.env` into the image.

---

## 6. Coming on Day 4 (Compose, preview)
| Command | What it does |
|---|---|
| `docker compose up --build` | Build and start all services in `compose.yaml`. |
| `docker compose up -d` / `docker compose ps` | Start in background / list services. |
| `docker compose logs -f api` | Follow one service's logs. |
| `docker compose down` | Stop and remove containers (volumes kept). |
| `docker compose down -v` | Also deletes named volumes, so **database data is lost**. |

---

## Questions to practise from this sheet
1. `reset --soft` vs `--mixed` vs `--hard`, and when is `revert` the right tool?
2. What does `uv sync --locked --no-dev` do, and where do we use it?
3. Why quote `"fastapi[standard]"` in zsh?
4. `docker run` flags: what do `--rm`, `-p`, `--env-file` and `-d` do?
5. Why is deploying by digest safer than by tag?
6. How do you check that a built image does not contain `.env`?
