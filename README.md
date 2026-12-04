# Frictional PM

A weekly project-management audit for Fellows and other contributor cohorts. The agent checks what the records actually show and prepares one useful note per person. Humans own discussion, judgment, and any HR decision.

1. Use a private roster and approved read-only sources. Pin the reporting period, exact timezone/cutoff and evidence snapshot.
2. Check reports on main, substantive open-PR reports, and separately linked evidence. A commit alone is not a weekly report.
3. Draft individualized feedback: what landed, what is missing, the next deliverable and its owner, a Frictional claim-to-evidence check, and a private OPT reminder where applicable.
4. Preview drafts, get the authorized human's approval of exact content and recipients, and record any verified send. If feedback goes unanswered after the configured response window, a human PM reaches out. Silence isn't a departure.
5. If a fellow says they have left, direct them to the designated HR channel, and prepare a private handoff for review. No automatic termination, status change, HR message or immigration filing.

**Run the synthetic audit locally** (Python 3.10+, stdlib only):

```sh
python agents/weekly-fellows-audit/audit.py examples/synthetic-week.json
python -m unittest discover -s tests -v
```

Install the repo as `~/.claude/skills/frictional-pm` to use [SKILL.md](SKILL.md). See the [operator guide](docs/operator-guide.md), [source audit](docs/source-audit.md) and [Claude Code research prompt](prompts/claude-code-pm-research.md).

This release runs from a supplied evidence snapshot. It creates private feedback drafts and human review routes, not outbound mail. A live weekly run needs a private roster, an approved evidence adapter, named PM and HR routes, a schedule and a mail approval mechanism. There is no live roster or mail setup in this public repo.

## Use a real Frictional audit

Run [Frictional](https://github.com/nikbearbrown/frictional) first on each approved, scoped submission. Keep all inputs and outputs private:

```sh
umask 077
/path/to/frictional/frictional audit /path/to/scoped-material --out private/audits/2026-11-30/example-1
python agents/weekly-fellows-audit/audit.py private/week.json --frictional-dir private/audits > private/drafts.json
```

Add `"frictional_target": {"kind": "folder", "name": "scoped-material"}` for that fellow in the verified roster snapshot. For a GitHub audit also specify canonical `source` and audited `revision`; include `folder_in_repository` when auditing a subfolder. A local report covers the working copy, not necessarily Git HEAD. The operator supplies and verifies the binding between the scoped material, fellow and week. Full audit facts are available only to authorized reviewers using `--include-audit-evidence`; never forward that JSON or raw audit as an email. The normal output contains reviewable feedback drafts and only audit status, not the raw findings. There is no external sender.

## Save a dated weekly PM assessment

To keep a weekly record, use a separately approved private checkout or workspace with owner-only permissions. Add `--private-weekly-root /path/to/private-checkout` to the command above. It creates `frictional-pm/<week-start>/weekly-assessment.md` with the week’s observations and next steps. It excludes OPT notes, contact addresses, and raw audit facts. Nothing is committed to Git or uploaded automatically. Review the audience before committing to a designated private repo. Never point the output at a public repo.
