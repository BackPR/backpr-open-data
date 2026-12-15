"""The ``backpr-data`` command."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any

from . import __version__, queries
from .data import DataError, datasets


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="backpr-data",
        description="Open data on US youth programs, offline. State rules are general information, not legal advice.")
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("--json", action="store_true", help="print JSON instead of text")
    sub = parser.add_subparsers(dest="command", required=True, metavar="command")

    rules = sub.add_parser("rules", help="a state's rules on one topic")
    rules.add_argument("state")
    rules.add_argument("topic", choices=queries.TOPICS)

    staff = sub.add_parser("staff", help="staff needed for a number of children")
    staff.add_argument("state")
    staff.add_argument("age_group", choices=list(queries.RATIO_FIELDS))
    staff.add_argument("children", type=int)

    compare = sub.add_parser("compare", help="staff ratios side by side, strictest first")
    compare.add_argument("age_group", choices=list(queries.RATIO_FIELDS))
    compare.add_argument("states", nargs="*", help="leave out for every state")

    cost = sub.add_parser("cost", help="weekly child care prices")
    cost.add_argument("state")
    cost.add_argument("county", nargs="?")

    sub.add_parser("datasets", help="list the datasets with versions and citations")
    sub.add_parser("mcp", help="run the MCP server over stdio")
    return parser


def _run(args: argparse.Namespace) -> Any:
    if args.command == "rules":
        return queries.rules_for_topic(args.state, args.topic)
    if args.command == "staff":
        return queries.staff_needed(args.state, args.age_group, args.children)
    if args.command == "compare":
        return queries.compare_ratios(args.age_group, args.states or None)
    if args.command == "cost":
        return queries.child_care_cost(args.state, args.county)
    return datasets()


def _text(command: str, result: Any) -> str:
    if command == "staff":
        head = f"{result['state']}, {result['children']} children ({result['age_group']}): "
        if result["staff_needed"] is None:
            head += "no confirmed ratio"
        else:
            head += f"{result['staff_needed']} staff, at 1 adult per {result['children_per_adult']} children"
        return (f"{head}\nRule: {result['rule']}\nSource: {result['url']} (checked {result['checked']})\n"
                f"{result['note']}")
    if command == "compare":
        lines = [f"1:{row['children_per_adult']:<4}{row['state']}" for row in result["states"]]
        if result["not_confirmed"]:
            lines.append(f"Not confirmed: {', '.join(result['not_confirmed'])}")
        if result["states"]:
            lines.append(f"Median: 1:{result['median_children_per_adult']:g}")
        return "\n".join([*lines, result["note"]])
    if command == "cost":
        place = f"{result['county']}, {result['state']}" if "county" in result else result["state"]
        prices = [(p["group"], p.get("weekly", p.get("typical"))) for p in result["weekly_prices"]]
        rows = [f"  {group:<30}" + ("no data" if price is None else f"${price:,.2f}") for group, price in prices]
        return "\n".join([f"{place}, weekly full-time prices, {result['year']}", *rows, result["cite_as"]])
    if command == "datasets":
        return "\n".join(f"{d['name']} (checked {d['last_checked']})\n  {d['title']}" for d in result)
    lines = [f"{result['state']}: {result['topic'].replace('_', ' ')} (checked {result['checked']})"]
    for key, value in result["rules"].items():
        if key == "ratios":
            lines += [f"  {r['ages']}: 1:{r['children_per_adult'] or '?'}, group of up to {r['max_group'] or '?'}"
                      for r in value]
        elif value is not None:
            lines.append(f"  {key.replace('_', ' ')}: {value}")
    lines += [f"  source: {s['label']} {s['url']}" for s in result["sources"]]
    return "\n".join([*lines, result["note"]])


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    if args.command == "mcp":
        from .mcp_server import serve

        serve()
        return 0
    try:
        result = _run(args)
    except DataError as error:
        print(f"backpr-data: {error}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, ensure_ascii=False) if args.json else _text(args.command, result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
