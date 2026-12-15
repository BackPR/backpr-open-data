# Contributing

Thanks for helping. Corrections from people who know a state's rules are as useful as code.

## Report a data error

[Open a data correction](https://github.com/BackPR/backpr-open-data/issues/new?template=data-correction.yml) with the state, what's wrong and a link to the official source (a statute, a rule or the agency's page). We check it against that source, fix it on backpr.com, and the fix reaches this repository with the next Monday sync.

Please don't edit `data/` in a pull request. The sync overwrites it.

## Change the code

You need Python 3.10 or newer. The library has no dependencies, and we'd like to keep it that way.

```bash
git clone https://github.com/BackPR/backpr-open-data
cd backpr-open-data
python -m pip install -e .
python -m unittest discover -s tests
python scripts/validate.py
uvx ruff check src tests scripts
```

For anything bigger than a small fix, open an issue first so we can agree on the approach.

A pull request is ready when:

- the tests, data checks and linter pass
- new behavior has a test
- `CHANGELOG.md` says what changed for people who use the library

## Rules for this data

- **Never guess.** If a state doesn't set a value or we couldn't confirm it, the answer is empty and says so.
- **Every answer carries its source** and the date it was checked.
- **It isn't legal advice,** and the tools say that wherever they show a rule.
- **The publisher stays out of the pricing index.** BackPR competes with the companies in it.

## Where things are

| Path | What it is |
|---|---|
| `data/` | The datasets, copied from backpr.com |
| `src/backpr_open_data/queries.py` | The questions the data can answer |
| `src/backpr_open_data/cli.py` | The `backpr-data` command |
| `src/backpr_open_data/mcp_server.py` | The MCP server |
| `scripts/validate.py` | Checks that run before new data is published |
| `scripts/sync.py` | The Monday sync |

Be kind and assume good intent. To report behavior that isn't, email support@backpr.com.
