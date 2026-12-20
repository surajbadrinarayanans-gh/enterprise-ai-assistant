# Contributing

## Branches and pull requests
- `main` is protected: no direct pushes. Work on short-lived branches: `feat/<topic>`, `fix/<topic>`, `docs/<topic>`, `chore/<topic>`.
- Every pull request needs **one review from the other person** (developer reviews platform, platform reviews developer). Reviewing is how you learn the other lane.
- Keep PRs small (one logical change). Describe *what* and *why*, and how you tested it.

## Commits
[Conventional Commits](https://www.conventionalcommits.org/): `feat:`, `fix:`, `docs:`, `test:`, `refactor:`, `chore:`, `ci:`. One commit = one logical change.

## Definition of done
Code + tests pass · lint and format clean · docs updated · observable (logs/metrics where relevant) · reviewed by the other person.

## Rules
- Never commit secrets, API keys or `.env` files. Use `.env.example` with fake values.
- Python: `uv`, `ruff`, `pytest`. Type hints on all public functions.
- Learn by writing the code yourself. AI tools may explain and review; read and understand every line you commit.
- Notes on what you learned go in `concepts/` with interview questions.
