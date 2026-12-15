"""An MCP server for the datasets that runs on your own computer, over stdio, with no network access.

Start it with ``backpr-data mcp``. One JSON-RPC message per line in, one per line out.
"""

from __future__ import annotations

import json
import sys
from collections.abc import Callable
from typing import Any, TextIO

from . import queries
from .data import DataError, datasets

PROTOCOL_VERSIONS = ("2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05")

INSTRUCTIONS = (
    "Sourced reference data on US youth programs: state childcare and camp rules, staff-to-child ratios, child care "
    "costs, licensed capacity, youth nonprofits and registration software pricing. Give the source link and the "
    "checked date with each answer. State rules are general information, not legal advice."
)

STATE = {"type": "string", "description": 'US state name or 2-letter code, such as "Texas" or "TX". "DC" works too.'}
AGE_GROUP = {"type": "string", "enum": list(queries.RATIO_FIELDS)}


def _tool(run: Callable[..., Any], title: str, description: str, properties: dict[str, Any],
          required: tuple[str, ...] = ()) -> dict[str, Any]:
    schema = {"type": "object", "properties": properties, "required": list(required), "additionalProperties": False}
    return {"run": run, "title": title, "description": description, "inputSchema": schema}


TOOLS: dict[str, dict[str, Any]] = {
    "get_state_rules": _tool(
        queries.rules_for_topic, "Look up a state's rules",
        "One state's rules on one topic, with the official sources and the date they were checked.",
        {"state": STATE, "topic": {"type": "string", "enum": list(queries.TOPICS)}}, ("state", "topic")),
    "calculate_staff_needed": _tool(
        queries.staff_needed, "Calculate staff needed",
        "The fewest staff a licensed childcare center needs for a number of children, from the state's ratio.",
        {"state": STATE, "age_group": AGE_GROUP, "children": {"type": "integer", "minimum": 1, "maximum": 10000}},
        ("state", "age_group", "children")),
    "compare_ratios": _tool(
        queries.compare_ratios, "Compare staff ratios across states",
        "Staff-to-child ratios side by side, strictest first, with the median. Every state unless you list some.",
        {"age_group": AGE_GROUP, "states": {"type": "array", "items": STATE, "maxItems": 51}}),
    "find_states": _tool(
        queries.states_where, "Find states by rule",
        "States that match every condition given: camp licensing, who must report child abuse, or a ratio limit.",
        {"camp_license": {"type": "string", "enum": list(queries.CAMP_LICENSE)},
         "everyone_must_report": {"type": "boolean"},
         "max_children_per_adult": {"type": "integer", "minimum": 1}, "age_group": AGE_GROUP}),
    "get_child_care_cost": _tool(
        queries.child_care_cost, "Look up child care prices",
        "Weekly full-time child care prices for a state or one of its counties, by age and type of care.",
        {"state": STATE, "county": {"type": "string", "description": 'County name, such as "Travis".'}}, ("state",)),
    "get_child_care_capacity": _tool(
        queries.child_care_capacity, "Look up licensed child care seats",
        "Licensed child care seats in a state, for the states that publish capacity.", {"state": STATE}, ("state",)),
    "count_youth_nonprofits": _tool(
        queries.nonprofits, "Count youth nonprofits",
        "Active youth and community 501(c)(3) organizations in a state, by type, from IRS records.",
        {"state": STATE}, ("state",)),
    "find_registration_software": _tool(
        queries.registration_software, "Search registration software pricing",
        "What registration platforms publish about price, nonprofit offers and contracts. The index is made by "
        "BackPR, which competes with these companies and isn't included.",
        {"name": {"type": "string"}, "category": {"type": "string"}, "free_for_nonprofits": {"type": "boolean"}}),
    "list_datasets": _tool(
        datasets, "List the datasets", "Every dataset, with its version, last checked date and citation.", {}),
}

_TYPES = {"string": str, "integer": int, "boolean": bool, "array": list}


def _check(args: dict[str, Any], schema: dict[str, Any]) -> None:
    """Check arguments against the small part of JSON Schema the tools use."""
    properties = schema["properties"]
    for name in schema["required"]:
        if name not in args:
            raise DataError(f"Missing argument {name!r}.")
    for name, value in args.items():
        if name not in properties:
            raise DataError(f"Unknown argument {name!r}. This tool takes: {', '.join(properties) or 'no arguments'}")
        kind = properties[name]["type"]
        if not isinstance(value, _TYPES[kind]) or (kind == "integer" and isinstance(value, bool)):
            raise DataError(f"{name!r} must be of type {kind}.")
        if kind == "array" and not all(isinstance(item, str) for item in value):
            raise DataError(f"Every item in {name!r} must be a string.")


def _call(params: dict[str, Any]) -> dict[str, Any]:
    tool = TOOLS[params["name"]]
    args = params.get("arguments") or {}
    try:
        if not isinstance(args, dict):
            raise DataError("arguments must be an object.")
        _check(args, tool["inputSchema"])
        result = tool["run"](**args)
    except DataError as error:
        return {"content": [{"type": "text", "text": str(error)}], "isError": True}
    structured = result if isinstance(result, dict) else {"count": len(result), "results": result}
    return {"content": [{"type": "text", "text": json.dumps(structured, ensure_ascii=False)}],
            "structuredContent": structured, "isError": False}


def handle(message: Any) -> dict[str, Any] | None:
    """Answer one JSON-RPC message. Returns None when no reply is due."""
    def error(code: int, text: str, id_: Any = None) -> dict[str, Any]:
        return {"jsonrpc": "2.0", "id": id_, "error": {"code": code, "message": text}}

    if not isinstance(message, dict) or message.get("jsonrpc") != "2.0":
        return error(-32600, "Expected one JSON-RPC 2.0 object.")
    if "method" not in message or "id" not in message:
        return None  # a notification, or a response to a request we never send
    id_, method, params = message["id"], message["method"], message.get("params") or {}
    if not isinstance(params, dict):
        return error(-32602, "params must be an object.", id_)
    if method == "initialize":
        from . import __version__

        asked = params.get("protocolVersion")
        result: dict[str, Any] = {
            "protocolVersion": asked if asked in PROTOCOL_VERSIONS else PROTOCOL_VERSIONS[0],
            "capabilities": {"tools": {"listChanged": False}},
            "serverInfo": {"name": "backpr-open-data", "title": "US youth program data", "version": __version__},
            "instructions": INSTRUCTIONS,
        }
    elif method == "ping":
        result = {}
    elif method == "tools/list":
        result = {"tools": [{"name": name, **{k: v for k, v in tool.items() if k != "run"},
                             "annotations": {"readOnlyHint": True, "openWorldHint": False}}
                            for name, tool in TOOLS.items()]}
    elif method == "tools/call":
        if not isinstance(params.get("name"), str) or params["name"] not in TOOLS:
            return error(-32602, f"Unknown tool: {params.get('name')!r}", id_)
        result = _call(params)
    else:
        return error(-32601, f"Method not found: {method}", id_)
    return {"jsonrpc": "2.0", "id": id_, "result": result}


def serve(stdin: TextIO | None = None, stdout: TextIO | None = None) -> None:
    """Read messages until the client closes the connection."""
    stdin, stdout = stdin or sys.stdin, stdout or sys.stdout
    for line in stdin:
        if not line.strip():
            continue
        try:
            reply = handle(json.loads(line))
        except json.JSONDecodeError:
            reply = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Invalid JSON."}}
        if reply is not None:
            stdout.write(json.dumps(reply) + "\n")
            stdout.flush()
