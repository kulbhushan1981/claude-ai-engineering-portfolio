# Claude AI Engineering Portfolio

Python projects built while learning to engineer with Claude and the Anthropic platform. Each project has tests, an eval set, and cost notes.

## Projects

| Project | What it shows | Status |
|---|---|---|
| (none yet) | | |

## Conventions

- Python 3.11+, `pytest` for tests, `ruff` for linting.
- Every project includes: README, tests, evals, and cost notes.
- Secrets live in `.env` (never committed). See `.env.example`.
- Only synthetic or public data. No employer or customer data.

## Using a project

```bash
cd projects/<project-name>
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
cp ../../.env.example .env   # then add your own key
pytest
```

## Learning log

Course and certificate evidence is tracked outside this repo. Verified links are added to project READMEs only when they exist.

## License

MIT. See [LICENSE](LICENSE).
