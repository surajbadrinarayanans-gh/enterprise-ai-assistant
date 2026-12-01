# 06 · Testing (pytest) and linting (ruff)

## pytest: how it finds tests
pytest **discovers** tests by naming convention. Nothing gets registered by hand.

| What | Rule |
|---|---|
| Files | `test_*.py` (prefix) **or** `*_test.py` (suffix) |
| Functions | start with `test_` |
| Classes | start with `Test` (and have no `__init__`) |

- A test inside `main.py` is **never collected**, because the filename doesn't match. Result: `collected 0 items`.
- The same test in two matching files runs **twice** (`2 passed`). pytest doesn't de-duplicate.
- `uv run pytest -v` shows every test by name: `tests/test_main.py::test_health_check PASSED`.

## Our first test
```python
from fastapi.testclient import TestClient   # fake HTTP client, no real server or port needed
from eka.main import app                     # works because uv installed the `eka` package into .venv

client = TestClient(app)

def test_health_check():
    response = client.get("/healthz")              # Arrange + Act
    assert response.status_code == 200             # Assert
    assert response.json() == {"status": "healthy"}
```
- **Pattern:** Arrange → Act → Assert (AAA).
- **`assert`** is plain Python. pytest rewrites it to show *both sides* when it fails.
- **Tests live in `tests/`, never in app code.** Test tools are dev dependencies (`uv add --dev pytest`), so they
  must not be needed at runtime.

## Why an unused import is a real problem (not just "space")
1. **Imports execute code** at startup: slower startup and more memory. That matters for K8s scale-up and serverless cold starts.
2. **Hidden dependency:** if a production image leaves out dev packages, an unused test import crashes the app
   with `ModuleNotFoundError`, a production outage caused by a line that did nothing.
3. **Misleads readers** ("where is TestClient used?").
4. **Noise** in reviews; can create circular imports.

## ruff: what it is
A Python **linter + formatter** written in Rust (very fast). Replaces flake8, isort, black, pyupgrade.

**How it works (static analysis):** it reads code **without running it**.
1. Parse each file into an **AST** (abstract syntax tree): the code's structure as a tree (imports, functions, calls…).
2. Walk the tree and check **rules**. Example F401: record every imported name; if it's never referenced, report it.
3. Report `file:line:col  CODE  message`.

**Rule families (prefix = original tool):**
| Prefix | From | Catches |
|---|---|---|
| `F` | Pyflakes | real bugs: unused imports (F401), undefined names (F821) |
| `E` / `W` | pycodestyle | style errors / warnings |
| `I` | isort | import order |
| `UP`, `B`, `S`… | pyupgrade, bugbear, bandit | old syntax, likely bugs, security smells (opt-in) |

Configure in `pyproject.toml` under `[tool.ruff]` / `[tool.ruff.lint]` (e.g. `select = ["E", "F", "I"]`).

| Command | Job |
|---|---|
| `uv run ruff check .` | find problems (lint) |
| `uv run ruff check . --fix` | auto-fix the safe ones |
| `uv run ruff format .` | rewrite layout (spacing, quotes, blank lines). Behaviour unchanged |
| `uv run ruff format --check .` | **CI mode:** fail if anything *would* be reformatted, change nothing |

What `ruff format` did to our code: added **2 blank lines** before top-level functions (PEP 8) and a
**newline at end of file** (POSIX convention; git shows `\ No newline at end of file` otherwise).

## Linter vs formatter vs tests vs type checker
| Tool | Question it answers | Runs code? |
|---|---|---|
| Formatter (ruff format) | Does it *look* consistent? | No |
| Linter (ruff check) | Are there suspicious patterns / likely bugs? | No |
| Type checker (mypy/pyright, later) | Do types line up? | No |
| Tests (pytest) | Does it *behave* correctly? | **Yes** |

Static tools are cheap and run first. Tests are slower and run after. In CI (later): `ruff format --check` → `ruff check` → `pytest`.
This is "shift left": catch problems as early and cheaply as possible.

## Interview questions
1. How does pytest decide which files and functions are tests?
2. Why did `uv run pytest` say `collected 0 items` when a test existed in `main.py`?
3. What is static analysis? How can ruff find an unused import without running the code?
4. Give two *production* reasons an unused import is harmful.
5. Linter vs formatter: what's the difference? Which one can change program behaviour?
6. Why use `ruff format --check` in CI instead of `ruff format`?
7. What does "shift left" mean, and where do linting and unit tests sit in a CI pipeline?
