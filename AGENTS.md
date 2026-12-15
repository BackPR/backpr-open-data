# Notes for coding agents

Read [CONTRIBUTING.md](CONTRIBUTING.md) first. In short:

- Don't edit `data/`, or the part of `README.md` between the `datasets:start` and `datasets:end` markers. `scripts/sync.py` writes both.
- Standard library only in `src/`. Support Python 3.10.
- A missing value stays missing. Never fill in a ratio, price or rule that isn't in the data.
- Keep the source link, checked date and "not legal advice" note on every answer about a rule.
- A new query goes in `queries.py`, with a test. Add it to `cli.py` or `mcp_server.py` only if people would ask for it there.

Before you finish, all three must pass:

```bash
PYTHONPATH=src python -m unittest discover -s tests
python scripts/validate.py
uvx ruff check src tests scripts
```
