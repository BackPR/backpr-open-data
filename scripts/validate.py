"""Check the files in data/ before they're published. Exits 1 and lists every problem it finds.

Checks that each listed file exists in both formats, that the CSV and JSON agree on the number of records, that
state datasets have no missing or repeated states, and that rules, ratios and prices hold sensible values with a
source behind them.

Usage: python3 scripts/validate.py [data folder]
"""

from __future__ import annotations

import csv
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

STATES = set("AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY "
             "NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY".split())
ALL_STATES = {"state-rules", "youth-nonprofits-by-state", "child-care-cost-by-state"}
SOME_STATES = {"child-care-capacity-by-state", "finder-directory-stats"}


def check_states(name: str, records: list[dict[str, Any]]) -> list[str]:
    codes = Counter(r["state_code"] for r in records)
    problems = [f"{name}: {code} appears {n} times" for code, n in codes.items() if n > 1]
    problems += [f"{name}: unknown state code {code}" for code in sorted(set(codes) - STATES)]
    if name in ALL_STATES and (missing := STATES - set(codes)):
        problems.append(f"{name}: missing {', '.join(sorted(missing))}")
    return problems


def check_rules(records: list[dict[str, Any]]) -> list[str]:
    problems = []
    for r in records:
        where, care = f"state-rules {r['state_code']}", r["child_care"]
        for field in ("ratio_3_year_olds", "ratio_4_year_olds", "ratio_school_age"):
            if care[field] is not None and not 1 <= care[field] <= 50:
                problems.append(f"{where}: {field} is {care[field]}")
        ages = [care["ratio_3_year_olds"], care["ratio_4_year_olds"], care["ratio_school_age"]]
        known = [n for n in ages if n is not None]
        if known != sorted(known):
            problems.append(f"{where}: ratios get stricter for older children {ages}")
        if known and not care["ratio_rule"]:
            problems.append(f"{where}: ratios with no rule citation")
        if r["camps"]["camp_license"] not in ("yes", "partly", "no"):
            problems.append(f"{where}: camp_license is {r['camps']['camp_license']!r}")
        if not r["sources"]:
            problems.append(f"{where}: no sources")
        problems += [f"{where}: source isn't a web link: {s['url']}" for s in r["sources"] or []
                     if not s["url"].startswith(("https://", "http://"))]
    return problems


def check_counties(records: list[dict[str, Any]]) -> list[str]:
    problems = [f"counties: FIPS {code} appears {n} times" for code, n in Counter(r["fips"] for r in records).items()
                if n > 1]
    for r in records:
        if len(r["prices"]) != 8 or len(r["share"]) != 8:
            problems.append(f"counties {r['fips']}: expected 8 prices and 8 shares")
        if any(p is not None and not 0 < p < 2000 for p in r["prices"]):
            problems.append(f"counties {r['fips']}: weekly price out of range {r['prices']}")
    return problems


def validate(folder: Path) -> list[str]:
    problems: list[str] = []
    package = json.loads((folder / "datapackage.json").read_text(encoding="utf-8"))
    for name in dict.fromkeys(r["name"].rsplit("-", 1)[0] for r in package["resources"]):
        paths = [folder / f"{name}.json", folder / f"{name}.csv"]
        if missing := [p.name for p in paths if not p.is_file()]:
            problems.append(f"missing file: {', '.join(missing)}")
            continue
        data = json.loads(paths[0].read_text(encoding="utf-8"))
        records = data.get("records") or []
        with paths[1].open(encoding="utf-8", newline="") as fh:
            rows = list(csv.DictReader(fh))
        if not records or not rows:
            problems.append(f"{name}: no records")
            continue
        if name in ALL_STATES | SOME_STATES:
            problems += check_states(name, records)
            if {r["state_code"] for r in rows} != {r["state_code"] for r in records}:
                problems.append(f"{name}: the CSV and JSON cover different states")
        elif len(rows) != len(records):
            problems.append(f"{name}: {len(rows)} CSV rows but {len(records)} JSON records")
        if not data.get("cite_as") or not data.get("license"):
            problems.append(f"{name}: no citation or license")
        if name == "state-rules":
            problems += check_rules(records)
        if name == "child-care-cost-by-county":
            problems += check_counties(records)
    return problems


if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "data"
    found = validate(target)
    print("\n".join(found) if found else "All checks passed.")
    raise SystemExit(1 if found else 0)
