"""Exercise the compatibility workflow's exit status with local Git objects."""

import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools import check_upstream_status as probe


class CompatibilityTrackingTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.repo = Path(temporary.name)
        probe.git(self.repo, "init", "--quiet")
        self.doc = self.repo / probe.FORMAT
        self.doc.parent.mkdir(parents=True)
        fixture = Path(__file__).resolve().parents[1] / "tests/fixtures/upstream/uninitialized.json"
        self.report = json.loads(fixture.read_bytes())
        self.write_example()
        self.baseline = self.commit()

    def write_example(self):
        self.doc.write_text("Example\n-------\n\n.. code-block:: json\n\n   "
                            + json.dumps(self.report) + "\n", encoding="utf-8")

    def commit(self):
        probe.git(self.repo, "add", ".")
        probe.git(self.repo, "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                  "commit", "--quiet", "--no-gpg-sign", "-m", "Test snapshot")
        return probe.git(self.repo, "rev-parse", "HEAD").decode().strip()

    def run_probe(self, revision):
        self.go_case = self.repo / ".git" / f"case-{revision}.json"
        args = ["probe", "--repository", str(self.repo), "--candidate", revision,
                "--go-case", str(self.go_case)]
        output = io.StringIO()
        with patch.object(probe, "BASELINE", self.baseline), patch("sys.argv", args):
            with contextlib.redirect_stdout(output):
                code = probe.main()
        return code, output.getvalue()

    def test_unrelated_change_and_additive_change(self):
        (self.repo / "unrelated.txt").write_text("v2", encoding="utf-8")
        code, message = self.run_probe(self.commit())
        self.assertEqual(code, 0)
        self.assertIn("No changes in watched status paths", message)

        (self.repo / "builtin-status.c").write_text("/* changed producer */", encoding="utf-8")
        self.report["new_field"] = [1, 2]
        self.write_example()
        code, message = self.run_probe(self.commit())
        self.assertEqual(code, 0)
        self.assertIn("2 watched paths changed", message)
        self.assertIn("Candidate documented example passed", message)
        manifest = json.loads(self.go_case.read_bytes())
        self.assertEqual(manifest["profile"], "shirudo-status-summary-v1")
        self.assertEqual(manifest["upstream_commit"], probe.git(self.repo, "rev-parse", "HEAD").decode().strip())
        case, = manifest["cases"]
        self.assertEqual(case["text"], json.dumps(self.report))
        fields = ("schema", "version_id", "host", "status", "is_target", "is_operator", "reason")
        self.assertEqual(case["want"], {name: self.report[name] for name in fields})

    def test_rejected_example_and_unavailable_probe_fail(self):
        self.report["tpm"] = "unknown format"
        self.write_example()
        code, message = self.run_probe(self.commit())
        self.assertEqual(code, 1)
        self.assertIn("Candidate documented example rejected by the SDK", message)
        self.assertIn("want", json.loads(self.go_case.read_bytes())["cases"][0])

        self.report["schema"] = 2
        self.write_example()
        code, message = self.run_probe(self.commit())
        self.assertEqual(code, 1)
        self.assertIn("Candidate documented example rejected by the SDK", message)
        self.assertEqual(json.loads(self.go_case.read_bytes())["cases"][0]["error"], "unsupported_schema")

        self.doc.write_text("Example moved\n", encoding="utf-8")
        code, message = self.run_probe(self.commit())
        self.assertEqual(code, 1)
        self.assertIn("Candidate example probe could not complete", message)
        self.assertFalse(self.go_case.exists())
