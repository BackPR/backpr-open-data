import csv
import unittest

import backpr_open_data as bod
from backpr_open_data.data import data_dir


class States(unittest.TestCase):
    def test_accepts_names_codes_and_dc(self):
        for text, code in {"Texas": "TX", "tx": "TX", " new york ": "NY", "D.C.": "DC", "Washington, DC": "DC"}.items():
            self.assertEqual(bod.resolve_state(text), code)

    def test_suggests_a_close_match(self):
        with self.assertRaisesRegex(bod.DataError, "Did you mean Texas"):
            bod.resolve_state("Teksas")
        with self.assertRaisesRegex(bod.DataError, "Unknown state"):
            bod.resolve_state("Ontario")


class Staffing(unittest.TestCase):
    def test_rounds_up_at_the_boundary(self):
        ratio = bod.state_rules("TX")["child_care"]["ratio_school_age"]
        for children, staff in ((1, 1), (ratio, 1), (ratio + 1, 2), (ratio * 2, 2)):
            self.assertEqual(bod.staff_needed("TX", "school_age", children)["staff_needed"], staff)

    def test_never_guesses_a_missing_ratio(self):
        missing = [r["state_code"] for r in bod.dataset("state-rules")["records"]
                   if r["child_care"]["ratio_school_age"] is None]
        for code in missing:
            result = bod.staff_needed(code, "school_age", 20)
            self.assertIsNone(result["staff_needed"])
            self.assertIn("no confirmed", result["note"])

    def test_rejects_bad_numbers(self):
        for children in (0, -1, 10_001, 2.5, True, "20"):
            with self.assertRaises(bod.DataError):
                bod.staff_needed("TX", "school_age", children)


class Rules(unittest.TestCase):
    def test_every_state_and_topic_has_a_link(self):
        for record in bod.dataset("state-rules")["records"]:
            for topic in bod.TOPICS:
                result = bod.rules_for_topic(record["state_code"], topic)
                self.assertTrue(result["rules"]["url"].startswith("https://backpr.com/resources/states/"))
                self.assertIn("not legal advice", result["note"])

    def test_looking_up_a_topic_leaves_the_dataset_alone(self):
        bod.rules_for_topic("TX", "camps")
        self.assertNotIn("camp_license_label", bod.state_rules("TX")["camps"])

    def test_compare_is_sorted_and_complete(self):
        result = bod.compare_ratios("4_year_olds")
        ratios = [r["children_per_adult"] for r in result["states"]]
        self.assertEqual(ratios, sorted(ratios))
        self.assertEqual(len(ratios) + len(result["not_confirmed"]), 51)

    def test_camp_license_values_cover_every_state(self):
        self.assertEqual(sum(len(bod.states_where(camp_license=v)) for v in bod.CAMP_LICENSE), 51)

    def test_filters_combine(self):
        for row in bod.states_where(everyone_must_report=True, max_children_per_adult=15):
            self.assertTrue(row["everyone_must_report"])
            self.assertLessEqual(row["children_per_adult"], 15)


class Costs(unittest.TestCase):
    def test_county_prices_match_the_csv(self):
        """The JSON lists prices by position; the CSV names each column. They must agree."""
        with (data_dir() / "child-care-cost-by-county.csv").open(encoding="utf-8", newline="") as fh:
            row = next(r for r in csv.DictReader(fh) if r["county_fips"] == "48453")
        for price in bod.child_care_cost("TX", "travis")["weekly_prices"]:
            self.assertEqual(price["weekly"], float(row[f"{price['group']}_weekly"]))

    def test_unknown_county_suggests_names(self):
        with self.assertRaisesRegex(bod.DataError, "Travis County"):
            bod.child_care_cost("TX", "Trav")

    def test_states_without_prices_say_so(self):
        with self.assertRaisesRegex(bod.DataError, "no child care prices"):
            bod.child_care_cost("IN")


class Software(unittest.TestCase):
    def test_filters_and_leaves_out_the_publisher(self):
        free = bod.registration_software(free_for_nonprofits=True)
        self.assertTrue(all(r["nonprofit_offer"]["value"] == "free" for r in free))
        self.assertEqual(bod.registration_software(name="BackPR"), [])


if __name__ == "__main__":
    unittest.main()
