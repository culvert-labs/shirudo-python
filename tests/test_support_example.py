import json
import runpy
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
summarize = runpy.run_path(str(ROOT / "examples" / "support_summary.py"))["summarize"]


class SupportExampleTests(unittest.TestCase):
    def test_loaded_guest(self):
        data = (ROOT / "tests/fixtures/upstream/target-loaded.json").read_bytes()
        self.assertEqual(
            summarize(data),
            dict(status="ok", reason=None, alert_conditions=[], loaded_upatches=["basic"],
                 tamper_total=24, integrity_total=0),
        )

    def test_operator_and_historical_omission(self):
        data = (ROOT / "tests/fixtures/upstream/operator.json").read_bytes()
        row = summarize(data)
        self.assertEqual(row["alert_conditions"], ["LsmAttached"])
        self.assertIsNone(row["integrity_total"])
        legacy = json.loads(data)
        del legacy["integrity_attempts"]
        self.assertNotIn("integrity_total", summarize(json.dumps(legacy).encode()))
