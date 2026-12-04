"""Read upstream Frictional audit output; never audit or execute project material."""
import hashlib
import json
import re
from pathlib import Path

MAX_REPORT = 2_000_000
SAFE_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,79}\Z")
STATES = {"reported", "no_evidence", "blocked", "not_applicable",
          "not_assessed", "hidden_by_instructor"}
SCOPE = ("kind", "name", "source", "revision", "folder_in_repository", "snapshot")
FOCUS = {
    "process-log": "Link the dated Frictional history for this week.",
    "log-rubric-rows": "Show what you tried, what changed, what you did versus AI, and what you learned.",
    "verification-notes": "Add a verification receipt: what you checked, what you expected, and what happened.",
    "contributions-log": "Separate your own decisions and changes from AI or teammate contributions.",
}


def text(value):
    return isinstance(value, str) and bool(value.strip())


def normalize(raw):
    report = json.loads(raw)
    if not isinstance(report, dict) or type(report.get("schema_version")) is not int or report["schema_version"] != 2:
        raise ValueError("Expected Frictional audit version 2, not a STEM Project Review report.")
    for k in ("skill_version", "created_at"):
        if not text(report.get(k)):
            raise ValueError("Missing audit provenance.")
    target = report["target"]
    if not isinstance(target, dict) or not text(target.get("snapshot")) or not text(target.get("name")):
        raise ValueError("Missing target scope.")
    if target.get("kind") not in {"folder", "github"}:
        raise ValueError("Unrecognized target kind.")
    if target["kind"] == "github" and not (text(target.get("source")) and text(target.get("revision"))):
        raise ValueError("Missing remote revision or source.")
    dims = report["dimensions"]
    limits = report["limitations"]
    if not isinstance(dims, list) or not dims or not isinstance(limits, list) or not all(map(text, limits)):
        raise ValueError("Invalid dimensions or limitations.")
    seen = set()
    audit_facts = []
    for row in dims:
        dim, state = row["id"], row["status"]
        if not text(dim) or dim in seen or state not in STATES or row["family"] not in {"process", "artifact"}:
            raise ValueError("Invalid audit dimension.")
        seen.add(dim)
        facts = row["facts"]
        if not isinstance(facts, list) or (facts and state != "reported"):
            raise ValueError("Invalid facts.")
        if not all(isinstance(f, dict) and text(f.get("observation")) and text(f.get("locator"))
                   and isinstance(f.get("alternative_explanations"), list)
                   and all(map(text, f["alternative_explanations"])) for f in facts):
            raise ValueError("Audit facts need observation, locator and alternatives.")
        audit_facts.append({"id": dim, "family": row["family"], "status": state, "facts": facts})
    return {"schema_version": 2, "skill_version": report["skill_version"],
            "created_at": report["created_at"], "report_sha256": hashlib.sha256(raw).hexdigest(),
            "target": {k: target[k] for k in SCOPE if k in target},
            "dimensions": audit_facts, "limitations": limits}


def collect(root, period, person):
    fid = person.get("id")
    binding = person.get("frictional_target")
    if not isinstance(fid, str) or not SAFE_ID.fullmatch(fid) or not isinstance(binding, dict):
        return {"status": "not_bound"}
    if not all(text(binding.get(k)) for k in ("name", "kind")):
        return {"status": "not_bound"}
    if binding["kind"] == "github" and not all(text(binding.get(k)) for k in ("source", "revision")):
        return {"status": "not_bound"}
    if set(binding) - set(SCOPE):
        return {"status": "not_bound"}
    root = Path(root).resolve(strict=True)
    candidate = root / period / fid / "report.json"
    try:
        path = candidate.resolve(strict=True)
        if path != candidate or not path.is_relative_to(root) or not path.is_file():
            return {"status": "invalid"}
        with path.open("rb") as stream:
            raw = stream.read(MAX_REPORT + 1)
        if len(raw) > MAX_REPORT:
            return {"status": "invalid"}
        report = normalize(raw)
        if any(report["target"].get(k) != v for k, v in binding.items()):
            return {"status": "target_mismatch"}
    except FileNotFoundError:
        return {"status": "missing"}
    except (OSError, ValueError, KeyError, TypeError):
        return {"status": "invalid"}
    return {"status": "imported", **report}


def draft_notes(audit):
    if audit["status"] != "imported":
        return ["This week's Frictional audit could not be matched and verified. Please link the dated project history or ask your PM to check the audit source."]
    notes = [FOCUS[row["id"]] for row in audit["dimensions"]
             if row["id"] in FOCUS and row["status"] == "no_evidence"]
    if any(row["id"] in FOCUS and row["status"] in {"blocked", "not_assessed"}
           for row in audit["dimensions"]):
        notes.append("Some process checks could not be assessed. Ask your PM to review the original record; this is not a finding that work is missing.")
    return (["I reviewed the Frictional audit record for this week's submission."] + notes
            if notes else ["The Frictional audit is available. It does not by itself verify each claim or show who performed the work."])
