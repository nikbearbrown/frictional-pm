import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "agents/weekly-fellows-audit"))
from weekly_output import save


class Output(unittest.TestCase):
    def test_dated_private_assessment_excludes_opt_and_raw(self):
        rows = [{"person_id": "volunteer-1", "report_status": "main", "route": "private_opt_review",
                 "pm_summary": ["Add one reviewable verification receipt."],
                 "draft": {"to": "private@example.org", "body": "STEM OPT details"},
                 "frictional_audit": {"status": "imported", "internal": "RAW_FACT"}}]
        with tempfile.TemporaryDirectory() as dest:
            out = save(dest, "2026-11-30", rows)
            self.assertEqual(out.relative_to(Path(dest).resolve()).as_posix(), "frictional-pm/2026-11-30/weekly-assessment.md")
            self.assertNotIn("OPT details", out.read_text())
            self.assertNotIn("private_opt_review", out.read_text())
            self.assertNotIn("RAW_FACT", out.read_text())
            self.assertNotIn("private@example.org", out.read_text())
            self.assertEqual(out.stat().st_mode & 0o777, 0o600)
            self.assertEqual(save(dest, "2026-11-30", rows), out)
            with self.assertRaises(ValueError):
                save(dest, "2026-11-30", [])
