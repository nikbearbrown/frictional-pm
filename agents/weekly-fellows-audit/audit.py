"""Offline, draft-only audit of a trusted normalized evidence snapshot."""
import argparse
import json
import math
import re
from pathlib import Path
from frictional_input import collect, draft_notes
from weekly_output import save as save_weekly
from collections import Counter
from datetime import date

POST = "post-completion-opt"
STEM = "stem-opt"
MIN_HOURS = 20
REQUIRED = ("project", "pm", "work_summary", "artifact_refs")
EMAIL = re.compile(r"[^\s,@<>]+@[^\s,@<>]+\.[^\s,@<>]+\Z")


def contact_flags(person):
    state = person.get("reply_status")
    if state == "departure_confirmed_by_fellow":
        return "private_hr_handoff", ["You indicated you have stopped participating. Please contact HR privately to confirm next steps and your last day."], False
    if state == "possible_departure":
        return "human_pm_discussion", ["Please confirm whether you are still on this project. If you have stopped participating, contact HR privately to confirm next steps."], False
    if state == "disputed":
        return "human_pm_discussion", [], True
    if state == "no_reply_verified" and person.get("followup_expired") is True:
        return "human_pm_discussion", [], True
    return "review_draft", [], False


def opt_flags(person):
    if person.get("opt_category_verified") is not True:
        return []
    category = person.get("opt_category")
    if category not in {POST, STEM}:
        return []
    flags = []
    if person.get("partial_week") is True or person.get("approved_leave") is True:
        flags.append("This is a partial or leave week. Please check how to document it privately with HR and your designated school official (DSO).")
    else:
        hours = person.get("documented_hours")
        valid = type(hours) in (int, float) and math.isfinite(hours) and 0 <= hours <= 168
        qualifier = "for this employer" if category == STEM else "across qualifying employers"
        if not valid:
            flags.append("We could not verify your hours for this week. Please correct or complete the private record and check with your DSO.")
        elif hours < MIN_HOURS:
            if category == POST and person.get("hours_scope") != "all_qualifying_employers":
                flags.append(f"Our record shows {hours:g} hours here. It does not show your total across qualifying employers. Please verify the 20-hour weekly requirement with your DSO and correct the private record if needed.")
            elif category == STEM and person.get("hours_scope") != "this_employer":
                flags.append("The record doesn't verify hours for this employer separately. Please check the per-employer weekly hours with HR and your DSO.")
            else:
                flags.append(f"The record shows {hours:g} hours {qualifier}, below the 20-hour weekly benchmark. Please check the figures and any applicable exception privately with HR and your DSO.")
        elif category == STEM and person.get("hours_scope") != "this_employer":
            flags.append("The record doesn't verify hours for this employer separately. Please check the per-employer weekly hours with HR and your DSO.")
        elif category == POST and person.get("hours_scope") != "all_qualifying_employers":
            flags.append("Our record covers this placement only. Verify that qualifying work and reporting are current with your DSO.")
    if category == STEM:
        for key, label in (("paid", "paid employment"), ("everify", "E-Verify participation"), ("i983", "the signed Form I-983")):
            if person.get(key) is not True:
                flags.append(f"Our private record does not confirm {label}. Please check this with HR and your DSO; do not post documents publicly.")
    for key, label in (("degree_related", "how the work relates to your degree"), ("reporting_current", "whether required reporting is current")):
        if person.get(key) is not True:
            flags.append(f"Our record does not verify {label}. Please check privately with your DSO.")
    return flags


def short(value):
    return " ".join(value.split())[:500] if isinstance(value, str) else ""


def iso_day(value):
    try:
        day = date.fromisoformat(value)
        return day.isoformat() if day.isoformat() == value else ""
    except (ValueError, TypeError):
        return ""


def timing_notes(report):
    start = iso_day(report.get("work_start"))
    end = iso_day(report.get("work_end"))
    posted = iso_day(report.get("first_verified_post_date"))
    notes = []
    if start and end and start <= end:
        notes.append(f"Work covered: {start} through {end}.")
    if posted:
        ref = short(report.get("posting_evidence_ref"))
        if ref:
            notes.append(f"First verified posting: {posted}. Source: {ref}")
    timing = report.get("timing_status")
    basis = short(report.get("timing_evidence_ref"))
    if timing == "backfilled" and basis:
        notes.append(f"Timing: backfilled. Basis: {basis}")
    elif timing == "overlapping_window" and basis:
        notes.append(f"Timing: work window overlaps this sample. Basis: {basis}")
    else:
        notes.append("Timing: backfill or on-time status was not established. A merge date alone does not establish submission timing.")
    return notes


def process_flags(report):
    notes = []
    if not report.get("frictional_ref"):
        notes.append("Link your dated Frictional history: what you tried, where you got stuck, what you changed, and how you checked it.")
    claims = report.get("claims") or []
    if not claims:
        return notes + ["No material claim was independently verified. For each claim, point to the exact work, such as a pinned PR diff, file and lines, or a dated deliverable, and show the check and result."]
    for i, claim in enumerate(claims, 1):
        label = short(claim.get("claim"))
        notes.append(f"Claim {i} (as reported): {label or 'not stated specifically'}")
        fields = {"artifact_ref": "artifact", "process_ref": "dated process evidence", "verification_ref": "verification receipt"}
        refs = {k: short(claim.get(k)) for k in fields}
        # A report repeating a claim is not its own supporting artifact.
        report_ref = short(report.get("report_ref"))
        if report_ref and refs["artifact_ref"].split("#", 1)[0] == report_ref.split("#", 1)[0]:
            refs["artifact_ref"] = ""
        missing = [fields[k] for k, val in refs.items() if not val]
        for k, val in refs.items():
            if val:
                notes.append(f"Claim {i} {fields[k]}: {val}")
        observed = short(claim.get("observed_result"))
        state = claim.get("support_status")
        # Only trusted intake may set assessment fields, after opening the cited evidence.
        checked = claim.get("evidence_reviewed") is True and bool(refs["artifact_ref"] and observed)
        if state == "supported" and checked and not missing and label:
            notes.append(f"Claim {i}: supported within the checked scope. Observed: {observed}")
        elif state == "contradicted" and checked:
            notes.append(f"Claim {i}: the reviewed evidence conflicts with the claim. Observed: {observed}")
        elif state == "partial":
            notes.append(f"Claim {i}: narrow it to what the evidence actually supports." +
                         (f" Observed: {observed}" if checked else " Evidence review is still needed."))
        elif state == "inaccessible":
            notes.append(f"Claim {i}: evidence could not be opened. Supply an accessible version or ask your PM to review it privately.")
        else:
            notes.append(f"Claim {i}: unverified. References alone are not proof; compare the exact work and check result with the claim.")
        if missing:
            notes.append(f"Claim {i}: add " + ", ".join(missing) + ".")
    return notes


def draft(person, period, evidence_available, duplicate=False):
    fid, email = person.get("id"), person.get("email")
    identity = (
        isinstance(fid, str) and bool(fid.strip())
        and isinstance(email, str) and bool(EMAIL.fullmatch(email))
        and person.get("identity_verified") is True and not duplicate
    )
    if not identity:
        return {"person_id": fid, "route": "hold_identity", "draft": None}
    route, feedback, no_further_draft = contact_flags(person)
    reported = person.get("report") or {}
    status = reported.get("status", "unavailable") if evidence_available else "unavailable"
    if not evidence_available or status not in {"main", "open_pr", "missing", "unavailable", "template"}:
        status = "unavailable"
    if (person.get("approved_leave") is True or person.get("partial_week") is True) and status in {"missing", "template"}:
        feedback.append("No missed-report conclusion for this leave or partial period.")
    elif status in {"main", "open_pr"}:
        feedback.append("A report is on main." if status == "main" else "A report was submitted in an open PR; pending merge is not missing work.")
        if reported.get("report_ref"):
            feedback.append("Report (not proof of work): " + reported["report_ref"])
        feedback.extend(timing_notes(reported))
        if reported.get("work_summary"):
            feedback.append("Reported work (not independently verified here): " + reported["work_summary"])
        missing = [name for name in REQUIRED if not reported.get(name)]
        if not reported.get("slides_ref") and not reported.get("presentation_explanation"):
            missing.append("slides or presentation status")
        if missing:
            feedback.append("Complete the report fields: " + ", ".join(missing) + ".")
        if reported.get("no_work") is not True:
            feedback.extend(process_flags(reported))
    elif status == "unavailable":
        feedback.append("The source could not be verified. Please point your PM to your report if it is already posted; this is not counted as a missed report.")
    else:
        feedback.append("No substantive report was verified for this period. Please post or link your dated update, including project, PM, work evidence and presentation slides or status.")
    if person.get("pm_next_step"):
        feedback.append("Next step agreed with your PM: " + person["pm_next_step"])
    elif person.get("blocker") is True:
        feedback.append("Please tell your PM what decision, access or dependency is blocking you.")
    ordinary_feedback = list(feedback)
    flags = opt_flags(person)
    if flags and route == "review_draft":
        route = "private_opt_review"
    if flags:
        feedback += ["Private OPT documentation check (not a status determination):"] + flags
    if person.get("approved_leave") is True and not flags and route == "review_draft":
        route, no_further_draft = "hold_leave", True
    header = f"Weekly project feedback: {period}"
    return {"person_id": fid, "report_status": status, "route": route,
            "send_authorized": False, "pm_summary": ordinary_feedback, "message_key": f"{period}:{fid}",
            "draft": None if no_further_draft else {
                "to": email, "subject": header, "body": "\n\n".join(feedback)}}


def audit(snapshot, frictional_dir=None, include_audit_evidence=False):
    parsed = date.fromisoformat(snapshot["period"])
    if parsed.isoformat() != snapshot["period"]:
        raise ValueError("period must be YYYY-MM-DD")
    people = snapshot["fellows"]
    ids = Counter(p.get("id") for p in people)
    emails = Counter(str(p.get("email", "")).lower() for p in people)
    rows = []
    for p in people:
        duplicate = ids[p.get("id")] > 1 or emails[str(p.get("email", "")).lower()] > 1
        row = draft(p, snapshot["period"], snapshot.get("evidence_available") is True, duplicate)
        if frictional_dir is not None and row.get("draft") is not None and row.get("report_status") in {"main", "open_pr"}:
            imported = collect(frictional_dir, snapshot["period"], p)
            notes = draft_notes(imported)
            row["draft"]["body"] += "\n\n" + "\n\n".join(notes)
            row["pm_summary"].extend(notes)
            row["frictional_audit"] = imported if include_audit_evidence else {"status": imported["status"]}
        rows.append(row)
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Draft private weekly feedback. Never sends email.")
    parser.add_argument("snapshot", help="Verified weekly snapshot JSON")
    parser.add_argument("--frictional-dir", type=Path, help="Private root of dated upstream audit outputs")
    parser.add_argument("--private-weekly-root", type=Path, help="Existing approved private checkout/workspace; writes a dated PM assessment locally")
    parser.add_argument("--include-audit-evidence", action="store_true", help="Include upstream facts and locators for authorized review only")
    args = parser.parse_args()
    if args.frictional_dir is not None and not args.frictional_dir.is_dir():
        parser.error("--frictional-dir must be an existing private directory")
    if args.include_audit_evidence and args.frictional_dir is None:
        parser.error("--include-audit-evidence requires --frictional-dir")
    with open(args.snapshot, encoding="utf-8") as handle:
        snapshot = json.load(handle)
    rows = audit(snapshot, args.frictional_dir, args.include_audit_evidence)
    if args.private_weekly_root is not None:
        save_weekly(args.private_weekly_root, snapshot["period"], rows)
    print(json.dumps(rows, indent=2))
