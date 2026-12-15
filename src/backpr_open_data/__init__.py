"""Open data on US youth programs: state rules, staff ratios, child care costs and nonprofits.

>>> import backpr_open_data as bod
>>> bod.state_rules("TX")["child_care"]["ratio_4_year_olds"]
18

The data ships with the package, so nothing here uses the network. General information, not legal advice.
"""

from .data import DataError, dataset, datasets, resolve_state
from .queries import (
    CAMP_LICENSE,
    RATIO_FIELDS,
    TOPICS,
    child_care_capacity,
    child_care_cost,
    compare_ratios,
    nonprofits,
    registration_software,
    rules_for_topic,
    staff_needed,
    state_rules,
    states_where,
)

__version__ = "0.1.0"

__all__ = [
    "CAMP_LICENSE",
    "RATIO_FIELDS",
    "TOPICS",
    "DataError",
    "child_care_capacity",
    "child_care_cost",
    "compare_ratios",
    "dataset",
    "datasets",
    "nonprofits",
    "registration_software",
    "resolve_state",
    "rules_for_topic",
    "staff_needed",
    "state_rules",
    "states_where",
]
