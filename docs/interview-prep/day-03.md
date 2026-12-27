# Interview prep, Day 3: Config, Docker image, registry

Covered in session: environment-variable config and `.env`, building a Docker image for the API, layer caching, non-root user, networking (`0.0.0.0`, `-p`), `.dockerignore`, image tags and digests, pushing to Docker Hub, and the ruff format gate in CI.
Not covered yet (moved to Day 4): branch protection. Answers for it are at the end for reading only.

## Questions with model answers

**1. Docker image vs container?**
An image is a read-only package (OS files, Python, dependencies, code). A container is a running instance of an image, with its own process and a thin writable layer. One image can run many containers. Like a class and its objects.

**2. Why copy `pyproject.toml` and `uv.lock` before the rest of the code?**
Docker caches each layer and reuses it if nothing above changed. Dependencies change rarely, code constantly. Installing dependencies in an earlier layer means a code edit only rebuilds the layers after `COPY . .`, and the slow install stays cached.

**3. What does `--locked` mean in `uv sync --locked`?**
Install exactly what `uv.lock` says, and fail if the lock file does not match `pyproject.toml`. It never edits the lock file. `--frozen` skips the match check. We use `--locked` in CI and Docker for reproducible builds; on a laptop we use plain `uv sync` and commit the updated lock.

**4. Why must the server listen on `0.0.0.0` in a container, and what does `-p 8000:8000` do?**
`127.0.0.1` is the container's own loopback, so only processes inside the container could connect. `0.0.0.0` listens on all interfaces, including the one Docker uses for outside traffic. `-p host:container` publishes the container port on the host.

**5. Why read `APP_VERSION` from an environment variable? Where do secrets go?**
The same image must run on a laptop, in dev and in prod; only the settings change, and they come from the environment at run time. Constants in code would need a rebuild and would sit in git and in the image. Secrets: a git-ignored `.env` locally, GitHub Actions secrets in CI, Kubernetes Secrets or AWS Secrets Manager in the cloud. `.env.example` is committed and lists names with fake values only.

**6. `os.getenv` returned `None` although the value is in `.env`. Why?**
`os.getenv` reads the process environment. Python does not read `.env` by itself. Load it with `uv run --env-file .env ...`, `python-dotenv`, or `pydantic-settings`. In Docker use `--env-file`, and never `COPY` the `.env` into the image. Passing a default, `os.getenv("X", "dev")`, avoids `None`.

**7. Why run as a non-root user? What do `useradd -m -u 1001 -g appgroup appuser` flags mean?**
Least privilege: if the app is exploited, the attacker gets the user's permissions, and root inside a container makes a breakout easier. `-m` creates a home directory, `-u` sets a numeric UID, `-g` sets the main group. A fixed numeric UID lets Kubernetes enforce `runAsNonRoot` and `runAsUser`.

**8. What does `if __name__ == "__main__":` do?**
Runs the block only when the file is executed directly, not when it is imported. FastAPI servers import the module and use `app`, so a `main()` function there is unused boilerplate.

## Debugging stories (use these in interviews)

**"exec /app/.venv/bin/uvicorn: no such file or directory" although the file exists.**
No `.dockerignore`, so `COPY . .` copied the Mac `.venv` over the Linux one built by `uv sync`. Its scripts start with `#!/Users/.../python`, a path that does not exist in the container. Linux reports the missing interpreter as "no such file". Fix: `.dockerignore` with `.venv`, `.env`, `.git`, caches. It also stops secrets being baked into the image. Lesson: when a file you can see is "not found", read its first line (shebang) and check the CPU architecture.

**"invalid reference format" on `docker push`.**
A reference is `repo:tag`, one colon only. We wrote `repo:enterprise-ai-api:dev`. Fix: `docker tag local:dev user/repo:api-dev`, then push that name.

**"COPY requires at least two arguments."**
`COPY --from=<image> /bin/` had a destination but no source path. Fix: `COPY --from=ghcr.io/astral-sh/uv:<version> /uv /uvx /bin/`. Pin the version instead of `latest`.

**CI failed on `ruff format --check`.**
Missing blank lines between functions. `ruff format .` rewrites, `--check` only reports, and CI should only report. Fix locally and push; later add pre-commit so it happens automatically.

## Registry concepts
- Why does one pushed image show 3 rows? A tag points to an **image index** (manifest list). It references one image per platform (here `linux/arm64`) and a small **attestation** (build provenance), all by digest.
- **Tag vs digest:** a tag is a movable label; a digest (`sha256:...`) is the immutable content hash. Deploy by digest or commit-SHA tag, not `latest`.
- **Architecture:** an image built on Apple Silicon is arm64. It runs on Mac and AWS Graviton, but fails with `exec format error` on x86 nodes unless built with `docker buildx build --platform linux/amd64,linux/arm64`.
- Public registry means everyone can pull: never push an image that contains secrets.

## Branch protection (read only, practise on Day 4)
- **Required status check:** a named CI job that must pass before GitHub allows the merge button. It turns CI from advice into a gate.
- **Do not allow bypassing:** the rules also apply to admins and owners, so even the repo owner cannot push straight to `main`. In a two-person team it is the only thing that stops "just this once" pushes.
- **Flow under protection:** `git switch develop && git pull` -> `git switch -c feat/x` -> commit -> `git push -u origin feat/x` -> open PR -> CI green -> partner approves (code owner) -> squash merge -> delete branch.

## STAR story prompt
A time you made a build reproducible or found why something worked on your machine but not in another environment (wrong paths, a different OS or CPU, a missing lock file). Situation, Task, Action (how you narrowed it down), Result (what you changed so it cannot happen again, for example `.dockerignore`, a lock file, a CI check).

## Day 3 self-check
Score yourself without notes: ___ / 8.
