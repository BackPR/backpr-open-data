"""The validator guards what gets published, so check that it catches real damage."""

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from validate import validate  # noqa: E402


class Validate(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.folder = Path(self.tmp.name) / "data"
        shutil.copytree(ROOT / "data", self.folder)

    def damage(self, change):
        path = self.folder / "state-rules.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        change(data["records"])
        path.write_text(json.dumps(data), encoding="utf-8")
        return "\n".join(validate(self.folder))

    def test_current_data_passes(self):
        self.assertEqual(validate(self.folder), [])

    def test_catches_a_missing_state(self):
        self.assertIn("missing AL", self.damage(lambda rows: rows.pop(0)))

    def test_catches_an_impossible_ratio(self):
        self.assertIn("ratio_school_age is 900",
                      self.damage(lambda rows: rows[0]["child_care"].update(ratio_school_age=900)))

    def test_catches_lost_sources(self):
        self.assertIn("no sources", self.damage(lambda rows: rows[0].update(sources=[])))

    def test_catches_a_missing_file(self):
        (self.folder / "state-rules.csv").unlink()
        self.assertIn("missing file: state-rules.csv", "\n".join(validate(self.folder)))


if __name__ == "__main__":
    unittest.main()
