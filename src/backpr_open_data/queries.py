"""Questions the datasets can answer. Every function returns plain dicts and lists."""

from __future__ import annotations

from statistics import median
from typing import Any

from .data import DataError, dataset, resolve_state

#: Age group -> the field with its staff-to-child ratio in a licensed center.
RATIO_FIELDS = {
    "3_year_olds": "ratio_3_year_olds",
    "4_year_olds": "ratio_4_year_olds",
    "school_age": "ratio_school_age",
}

CAMP_LICENSE = {
    "yes": "Day and overnight camps need a state license",
    "partly": "Some camp types need a state license",
    "no": "No statewide camp license",
}

TOPICS = ("licensing", "ratios", "camps", "background_checks", "medication", "mandated_reporting")

NOT_LEGAL_ADVICE = "General information, not legal advice. Rules change; confirm with the state agency."

#: The order of the numbers in each county's ``prices`` and ``share`` lists.
PRICE_GROUPS = (
    "center_infant", "center_toddler", "center_preschool", "center_schoolage",
    "family_infant", "family_toddler", "family_preschool", "family_schoolage",
)


def _choose(value: str, options: Any, what: str) -> str:
    if value not in options:
        raise DataError(f"Unknown {what} {value!r}. Choose one of: {', '.join(options)}")
    return value


def _record(name: str, state: str) -> dict[str, Any] | None:
    code = resolve_state(state)
    return next((r for r in dataset(name)["records"] if r["state_code"] == code), None)


def state_rules(state: str) -> dict[str, Any]:
    """The full rules record for one state, with links to the official sources."""
    record = _record("state-rules", state)
    if record is None:
        raise DataError(f"No rules on file for {state!r}.")
    return record


def rules_for_topic(state: str, topic: str) -> dict[str, Any]:
    """One topic from a state's rules, ready to show: the rule, its page, when we checked it, the sources."""
    _choose(topic, TOPICS, "topic")
    record = state_rules(state)
    care = record["child_care"]
    if topic == "licensing":
        rules = {k: care[k] for k in ("agency", "agency_url", "licensing", "school_age_exemption", "url")}
    elif topic == "ratios":
        rules = {k: care[k] for k in ("ratio_rule", "ratios", "ratio_3_year_olds", "ratio_4_year_olds",
                                      "ratio_school_age", "max_group_school_age")}
        rules["url"] = care["ratios_url"]
    else:
        rules = dict(record[topic])
        if topic == "camps":
            rules["camp_license_label"] = CAMP_LICENSE[rules["camp_license"]]
    source_topic = {"licensing": "childCare", "ratios": "childCare", "camps": "camps", "medication": "medication",
                    "background_checks": "backgroundChecks", "mandated_reporting": "mandatedReporting"}[topic]
    return {
        "state": record["state"],
        "state_code": record["state_code"],
        "topic": topic,
        "rules": rules,
        "checked": record["checked"],
        "sources": [s for s in record["sources"] or [] if s["topic"] == source_topic],
        "note": NOT_LEGAL_ADVICE,
    }


def staff_needed(state: str, age_group: str, children: int) -> dict[str, Any]:
    """The fewest staff a licensed center needs for a number of children of one age group.

    This is the ratio alone: children divided by children per adult, rounded up. It doesn't cover two-adult
    minimums, mixed ages, nap time or staff who don't count toward the ratio.
    """
    field = RATIO_FIELDS[_choose(age_group, RATIO_FIELDS, "age group")]
    if isinstance(children, bool) or not isinstance(children, int) or not 1 <= children <= 10_000:
        raise DataError("children must be a whole number from 1 to 10000.")
    record = state_rules(state)
    care = record["child_care"]
    ratio = care[field]
    return {
        "state": record["state"],
        "state_code": record["state_code"],
        "age_group": age_group,
        "children": children,
        "children_per_adult": ratio,
        "staff_needed": None if ratio is None else -(-children // ratio),
        "rule": care["ratio_rule"],
        "url": care["ratios_url"],
        "checked": record["checked"],
        "note": ("We have no confirmed statewide ratio for this age group, so there's no number to give. "
                 if ratio is None else "Ratio only. Minimum-adult, group-size and mixed-age rules can require more. ")
                + NOT_LEGAL_ADVICE,
    }


def compare_ratios(age_group: str = "school_age", states: list[str] | None = None) -> dict[str, Any]:
    """Staff-to-child ratios side by side, strictest first. All states and DC unless you name some."""
    field = RATIO_FIELDS[_choose(age_group, RATIO_FIELDS, "age group")]
    codes = {resolve_state(s) for s in states} if states else None
    rows = [{"state": r["state"], "state_code": r["state_code"], "children_per_adult": r["child_care"][field],
             "url": r["child_care"]["ratios_url"]}
            for r in dataset("state-rules")["records"] if codes is None or r["state_code"] in codes]
    known = sorted((r for r in rows if r["children_per_adult"] is not None),
                   key=lambda r: (r["children_per_adult"], r["state"]))
    return {
        "age_group": age_group,
        "median_children_per_adult": median(r["children_per_adult"] for r in known) if known else None,
        "states": known,
        "not_confirmed": [r["state"] for r in rows if r["children_per_adult"] is None],
        "note": NOT_LEGAL_ADVICE,
    }


def states_where(*, camp_license: str | None = None, everyone_must_report: bool | None = None,
                 max_children_per_adult: int | None = None, age_group: str = "school_age") -> list[dict[str, Any]]:
    """States that match every condition given, such as ``states_where(camp_license="no")``."""
    if camp_license is not None:
        _choose(camp_license, CAMP_LICENSE, "camp license value")
    field = RATIO_FIELDS[_choose(age_group, RATIO_FIELDS, "age group")]
    matches = []
    for r in dataset("state-rules")["records"]:
        ratio = r["child_care"][field]
        if camp_license is not None and r["camps"]["camp_license"] != camp_license:
            continue
        if everyone_must_report is not None and r["mandated_reporting"]["everyone_must_report"] != everyone_must_report:
            continue
        if max_children_per_adult is not None and (ratio is None or ratio > max_children_per_adult):
            continue
        matches.append({"state": r["state"], "state_code": r["state_code"], "camp_license": r["camps"]["camp_license"],
                        "everyone_must_report": r["mandated_reporting"]["everyone_must_report"],
                        "children_per_adult": ratio, "age_group": age_group, "url": r["page_url"]})
    return matches


def child_care_cost(state: str, county: str | None = None) -> dict[str, Any]:
    """Typical weekly full-time child care prices for a state, or for one of its counties."""
    data = dataset("child-care-cost-by-state" if county is None else "child-care-cost-by-county")
    code = resolve_state(state)
    meta = {"note": data["notes"], "cite_as": data["cite_as"]}
    if county is None:
        record = _record("child-care-cost-by-state", state)
        if record is None or not record["has_data"]:
            raise DataError(f"The source has no child care prices for {code}.")
        return {"state": record["state"], "state_code": code, "year": record["year"],
                "weekly_prices": record["summary"], "url": record["page"], **meta}

    def simple(name: str) -> str:
        return name.lower().removesuffix(" county").removesuffix(" parish").strip()

    rows = [r for r in data["records"] if r["state_code"] == code]
    if not rows:
        raise DataError(f"The source has no county child care prices for {code}.")
    exact = [r for r in rows if r["name"].lower() == county.lower().strip()]
    found = exact or [r for r in rows if simple(r["name"]) == simple(county)]
    if len(found) != 1:
        near = [r["name"] for r in found] or [r["name"] for r in rows if simple(county) in r["name"].lower()][:5]
        raise DataError(f"No single match for county {county!r} in {code}." +
                        (f" Did you mean: {', '.join(near)}?" if near else ""))
    r = found[0]
    return {"state": r["state"], "state_code": code, "county": r["name"], "fips": r["fips"], "year": r["year"],
            "median_family_income": r["median_family_income"],
            "weekly_prices": [{"group": g, "weekly": p, "share_of_income_pct": s}
                              for g, p, s in zip(PRICE_GROUPS, r["prices"], r["share"], strict=True)], **meta}


def child_care_capacity(state: str) -> dict[str, Any]:
    """Licensed child care seats in a state, for the states that publish capacity."""
    record = _record("child-care-capacity-by-state", state)
    data = dataset("child-care-capacity-by-state")
    if record is None:
        have = ", ".join(r["state_code"] for r in data["records"])
        raise DataError(f"No published capacity for {resolve_state(state)}. States with data: {have}")
    return {**record, "note": data["notes"], "cite_as": data["cite_as"]}


def nonprofits(state: str) -> dict[str, Any]:
    """Active youth and community 501(c)(3) organizations in a state, by type."""
    record = _record("youth-nonprofits-by-state", state)
    data = dataset("youth-nonprofits-by-state")
    if record is None:
        raise DataError(f"No nonprofit counts for {state!r}.")
    return {**record, "note": data["notes"], "cite_as": data["cite_as"]}


def registration_software(name: str | None = None, category: str | None = None,
                          free_for_nonprofits: bool | None = None) -> list[dict[str, Any]]:
    """What registration platforms publish about price and terms. BackPR, the publisher, isn't in the index."""
    rows = dataset("registration-software-pricing-index")["records"]
    if category is not None:
        _choose(category, sorted({r["category"] for r in rows}), "category")
    return [r for r in rows
            if (name is None or name.lower() in r["platform"].lower())
            and (category is None or r["category"] == category)
            and (free_for_nonprofits is None or (r["nonprofit_offer"]["value"] == "free") == free_for_nonprofits)]
