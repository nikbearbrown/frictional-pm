"""Save a date-stamped private coordination review; never emit OPT drafts here."""
from pathlib import Path
import os
from frictional_input import SAFE_ID


def one_line(value):
    return " ".join(str(value).split())


def render(period, rows):
    lines = [f"# Frictional PM weekly assessment: {period}", "",
             "Private working assessment. Evidence gaps are not findings of no work.",
             "Individual OPT feedback is excluded.", "",
             f"Records reviewed: {len(rows)}.", ""]
    for row in rows:
        fid = row.get("person_id")
        label = fid if isinstance(fid, str) and SAFE_ID.fullmatch(fid) and row["route"] != "hold_identity" else "Identity held"
        # Don't expose OPT category or reviewer routing even indirectly.
        route = row["route"]
        if route == "private_opt_review":
            route = "review_draft"
        audit = row.get("frictional_audit", {}).get("status", "not supplied")
        lines += [f"## {label}", "", f"- Weekly report: {row.get('report_status', 'not verified')}",
                  f"- Frictional import: {audit}", f"- PM next action: {route}", ""]
        lines += ["- " + one_line(note) for note in row.get("pm_summary", [])]
        lines.append("")
    return "\n".join(lines) + "\n"


def save(root, period, rows):
    root = Path(root)
    if not root.is_dir() or root.is_symlink():
        raise ValueError("Provide an existing private workspace or approved private repo checkout.")
    path = root.resolve(strict=True)
    if path.stat().st_mode & 0o077:
        raise ValueError("Weekly output root must be private (chmod 700).")
    for name in ("frictional-pm", period):
        path = path / name
        path.mkdir(mode=0o700, exist_ok=True)
        if not path.is_dir() or path.is_symlink() or path.stat().st_mode & 0o077:
            raise ValueError("Weekly output folders must not be symlinks or readable by other local users.")
    dest = path / "weekly-assessment.md"
    content = render(period, rows)
    try:
        fd = os.open(dest, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    except FileExistsError:
        if dest.is_symlink() or not dest.is_file() or dest.stat().st_mode & 0o077:
            raise ValueError("Refusing to use an unsafe existing weekly assessment.")
        if dest.read_text(encoding="utf-8") == content:
            return dest
        raise ValueError("A different assessment already exists; archive it before regenerating.")
    with os.fdopen(fd, "w", encoding="utf-8") as stream:
        stream.write(content)
    return dest
