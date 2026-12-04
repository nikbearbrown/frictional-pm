import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "agents/weekly-fellows-audit"))
from audit import audit
from frictional_input import normalize


def upstream():
    return {"schema_version": 2, "skill_version": "test", "created_at": "2026-12-04T19:00:00Z",
            "target": {"kind": "folder", "name": "example-work", "revision": "abc",
                       "snapshot": "Working directory; may differ from Git HEAD."},
            "dimensions": [
                {"id": "process-log", "family": "process", "status": "reported",
                 "facts": [{"observation": "INTERNAL LOCATOR ONLY", "locator": "FRICTIONAL.md:2",
                            "alternative_explanations": []}]},
                {"id": "verification-notes", "family": "process", "status": "no_evidence", "facts": []}
            ], "limitations": ["No outcome verification."]}


class Imported(unittest.TestCase):
    def run_case(self, blob, **options):
        with tempfile.TemporaryDirectory() as dest:
            root = Path(dest)
            directory = root / "2026-11-30/example"
            directory.mkdir(parents=True)
            if blob is not None:
                (directory / "report.json").write_text(json.dumps(blob))
            p = {"id": "example", "email": "example@example.org", "identity_verified": True,
                 "frictional_target": {"name": "example-work", "kind": "folder"},
                 "report": {"status": "main", "frictional_ref": "FRICTIONAL.md",
                            "claims": [{"artifact_ref": "pr", "verification_ref": "fixture"}]}, **options}
            data = {"fellows": [p], "period": "2026-11-30", "evidence_available": True}
            return audit(data, root, True)[0], audit(data, root, False)[0]

    def test_import_and_private_provenance(self):
        detailed, ordinary = self.run_case(upstream())
        self.assertIn("verification receipt", ordinary["draft"]["body"])
        self.assertIn("may differ from Git HEAD", detailed["frictional_audit"]["target"]["snapshot"])
        self.assertEqual(detailed["frictional_audit"]["dimensions"][0]["facts"][0]["locator"], "FRICTIONAL.md:2")
        self.assertNotIn("INTERNAL LOCATOR ONLY", json.dumps(ordinary))
        self.assertIn("dated process evidence", ordinary["draft"]["body"])

    def test_wrong_format(self):
        with self.assertRaises(ValueError):
            normalize(b'{"schema_version":"1.0","checks":[],"findings":[]}')

    def test_report_mismatch_holds_evidence(self):
        r = upstream()
        r["target"]["name"] = "wrong"
        row, _ = self.run_case(r)
        self.assertEqual(row["frictional_audit"], {"status": "target_mismatch"})

    def test_missing_observation_not_an_adverse_finding(self):
        row, _ = self.run_case(None)
        self.assertEqual(row["frictional_audit"], {"status": "missing"})
        self.assertEqual(row["report_status"], "main")
        self.assertIn("could not be matched", row["draft"]["body"])

    def test_same_audit_with_opt_overlay(self):
        row, _ = self.run_case(upstream(), opt_category_verified=True, opt_category="stem-opt",
                               hours_scope="this_employer", documented_hours=18)
        self.assertIn("below the 20-hour", row["draft"]["body"])
        self.assertNotIn("OPT", " ".join(row["pm_summary"]))
        self.assertFalse(row["send_authorized"])
