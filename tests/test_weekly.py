import importlib.util
import sys
import unittest
from pathlib import Path

path = Path(__file__).resolve().parents[1] / "agents/weekly-fellows-audit/audit.py"
sys.path.insert(0, str(path.parent))
spec = importlib.util.spec_from_file_location("weekly", path)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class Weekly(unittest.TestCase):
    def person(self, **kw):
        return dict(id="p", email="p@example.org", identity_verified=True, **kw)

    def run_one(self, **kw):
        return m.draft(self.person(**kw), "2026-11-30", True)

    def body(self, **kw):
        return self.run_one(**kw)["draft"]["body"]

    def test_pending_pr_counts_as_submitted(self):
        self.assertIn("pending merge is not missing", self.body(report={"status": "open_pr"}))

    def test_missing_frictional_history(self):
        self.assertIn("dated Frictional history", self.body(report={"status": "main"}))

    def test_receipt_required_even_if_artifact_present(self):
        report = {"status": "main", "frictional_ref": "log", "claims": [{"artifact_ref": "pr"}]}
        self.assertIn("verification receipt", self.body(report=report))

    def test_evidence_scope(self):
        report = {"status": "main", "frictional_ref": "log", "claims": [{"support_status":"partial"}]}
        self.assertIn("narrow it", self.body(report=report))

    def test_conflict(self):
        report = {"status": "main", "frictional_ref": "log", "claims": [{"support_status":"contradicted", "artifact_ref":"pinned diff", "observed_result":"No fixture changed", "evidence_reviewed":True}]}
        self.assertIn("conflicts", self.body(report=report))

    def test_unknown_source_is_not_missing(self):
        a = m.draft(self.person(), "2026-11-30", False)
        self.assertEqual(a["report_status"], "unavailable")

    def test_omit_person_status_even_with_global_evidence(self):
        self.assertEqual(self.run_one()["report_status"], "unavailable")

    def test_claim_requires_independent_review_and_locator(self):
        c = dict(claim="Added a regression case", artifact_ref="commit#test",
                 process_ref="log#retry", verification_ref="run#case-1",
                 observed_result="Case 1 rejected an empty input", support_status="supported")
        report = dict(status="main", report_ref="report", frictional_ref="log", claims=[c])
        self.assertIn("unverified", self.body(report=report))
        c["evidence_reviewed"] = True
        self.assertIn("supported within the checked scope", self.body(report=report))
        self.assertIn("commit#test", self.body(report=report))
        c["artifact_ref"] = "report#claim"
        self.assertNotIn("supported within the checked scope", self.body(report=report))

    def test_backfill_needs_basis_separate_from_work_dates(self):
        report = dict(status="main", work_start="2026-11-23", work_end="2026-11-27",
                      first_verified_post_date="2026-12-04", posting_evidence_ref="pr#opened",
                      timing_status="backfilled")
        b = self.body(report=report)
        self.assertIn("Work covered: 2026-11-23 through 2026-11-27.", b)
        self.assertIn("First verified posting: 2026-12-04", b)
        self.assertNotIn("Timing: backfilled", b)
        report["timing_evidence_ref"] = "pr#author-confirmation"
        self.assertIn("Timing: backfilled. Basis: pr#author-confirmation", self.body(report=report))

    def test_silence_without_followup_does_not_escalate(self):
        self.assertEqual(self.run_one(reply_status="no_reply_verified")["route"], "review_draft")

    def test_expired_followup_routes_to_human_not_more_mail(self):
        a = self.run_one(reply_status="no_reply_verified", followup_expired=True)
        self.assertEqual(a["route"], "human_pm_discussion")
        self.assertIsNone(a["draft"])

    def test_departure_statement_routes_to_hr_review(self):
        a = self.run_one(reply_status="departure_confirmed_by_fellow")
        self.assertEqual(a["route"], "private_hr_handoff")
        self.assertFalse(a["send_authorized"])

    def test_possible_departure_stays_conditional(self):
        a = self.run_one(reply_status="possible_departure")
        self.assertEqual(a["route"], "human_pm_discussion")
        self.assertIn("If you have stopped", a["draft"]["body"])

    def test_post_opt_local_hours_are_not_combined_shortfall(self):
        a = self.run_one(opt_category_verified=True, opt_category=m.POST, documented_hours=17)
        self.assertIn("does not show your total", a["draft"]["body"])
        self.assertNotIn("OPT", " ".join(a["pm_summary"]))

    def test_stem_below_threshold_and_other_checks(self):
        b = self.body(opt_category_verified=True, opt_category=m.STEM, documented_hours=17, hours_scope="this_employer")
        self.assertIn("below the 20-hour", b)
        self.assertIn("signed Form I-983", b)
        self.assertIn("paid employment", b)

    def test_stem_does_not_sum_across_employers(self):
        b = self.body(opt_category_verified=True, opt_category=m.STEM, documented_hours=24, hours_scope="all_qualifying_employers")
        self.assertIn("this employer separately", b)

    def test_missing_hours_not_zero(self):
        b = self.body(opt_category_verified=True, opt_category=m.POST)
        self.assertIn("could not verify your hours", b)
        self.assertNotIn("0 hours", b)

    def test_leave_and_partial_week_do_not_apply_full_week_threshold(self):
        for marker in ("partial_week", "approved_leave"):
            b = self.body(opt_category_verified=True, opt_category=m.STEM, documented_hours=3, **{marker: True})
            self.assertNotIn("below the", b)
            self.assertNotIn("No substantive report", b)

    def test_unverified_opt_category_does_not_produce_opt_feedback(self):
        self.assertNotIn("OPT", self.body(opt_category=m.STEM))

    def test_duplicates_held(self):
        a = m.audit(dict(period="2026-11-30", evidence_available=True,
                         fellows=[self.person(), self.person()]))
        self.assertTrue(all(x["route"] == "hold_identity" and x["draft"] is None for x in a))
