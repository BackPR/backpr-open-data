"""Find and load the dataset files, and turn what people type into a state code."""

from __future__ import annotations

import difflib
import json
import os
from functools import cache, lru_cache
from pathlib import Path
from typing import Any

DATA_DIR_ENV = "BACKPR_DATA_DIR"


class DataError(ValueError):
    """A bad argument or a missing dataset, with a message written for the person who made the call."""


def data_dir() -> Path:
    """The folder with the JSON files: BACKPR_DATA_DIR, the installed copy, or data/ in a checkout."""
    override = os.environ.get(DATA_DIR_ENV)
    here = Path(__file__).resolve().parent
    candidates = [Path(override)] if override else [here / "_data", here.parents[1] / "data"]
    for path in candidates:
        if (path / "datapackage.json").is_file():
            return path
    raise DataError(f"Can't find the data files. Looked in: {', '.join(map(str, candidates))}")


@cache
def _load(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def datasets() -> list[dict[str, Any]]:
    """Every dataset, with its version, the date it was last checked and how to cite it."""
    found: dict[str, dict[str, Any]] = {}
    for resource in _load(data_dir() / "datapackage.json")["resources"]:
        name = resource["name"].rsplit("-", 1)[0]
        found.setdefault(name, {
            "name": name,
            "title": resource["title"],
            "version": resource["version"],
            "last_checked": resource["last_checked"],
            "records": resource.get("records"),
            "page": resource["page"],
            "cite_as": resource["cite_as"],
        })
    return list(found.values())


def dataset(name: str) -> dict[str, Any]:
    """One whole dataset, such as ``dataset("state-rules")["records"]``. Treat the result as read-only."""
    names = [item["name"] for item in datasets()]
    if name not in names:
        raise DataError(f"Unknown dataset {name!r}. Choose one of: {', '.join(names)}")
    return _load(data_dir() / f"{name}.json")


def _key(text: str) -> str:
    return "".join(ch for ch in text.lower() if ch.isalnum())


@lru_cache(maxsize=1)
def _states() -> dict[str, str]:
    lookup = {}
    for record in dataset("state-rules")["records"]:
        lookup[_key(record["state_code"])] = lookup[_key(record["state"])] = record["state_code"]
    lookup["washingtondc"] = "DC"
    return lookup


def resolve_state(value: str) -> str:
    """The 2-letter code for a state name or code, in any case: "texas", "TX" and "D.C." all work."""
    lookup = _states()
    code = lookup.get(_key(str(value)))
    if code:
        return code
    close = difflib.get_close_matches(_key(str(value)), [key for key in lookup if len(key) > 2], n=1, cutoff=0.7)
    names = {r["state_code"]: r["state"] for r in dataset("state-rules")["records"]}
    hint = f" Did you mean {names[lookup[close[0]]]}?" if close else ""
    raise DataError(f"Unknown state {value!r}.{hint} Use a US state name or 2-letter code; DC works too.")
