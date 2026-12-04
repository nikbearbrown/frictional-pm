# Frictional PM

**Frictional PM is a weekly, evidence-first project review for fellows and volunteers.** It runs [Frictional](https://github.com/nikbearbrown/frictional) unchanged on approved material, then uses the findings to prepare individual feedback and a dated private PM assessment. It answers: What did the person report? Where exactly is the work? What does the evidence actually support? What should happen next?

1. **Collect the right week.** Use the private active roster, the team's reporting window, and approved sources. Check reports on main and in open PRs, along with linked project evidence. Track the period the work covers separately from when the report was first verified. Flag confirmed backfills and note overlapping windows; a merge date alone doesn't prove a report was late.
2. **Check claims against the work.** For each material claim, locate the exact PR diff, commit, file and lines, or versioned deliverable. Inspect the dated Frictional history and test or verification result, and say what they show. Distinguish supported, partial, conflicting, inaccessible and unverified claims. A filed report is not proof of the work, and an unchecked source is not a missing report.
3. **Draft feedback the fellow can act on.** Say what holds up, what needs a better link or check, and what to do next. Keep any applicable OPT documentation questions private and separate from the PM assessment; the tool does not determine immigration status.
4. **Keep people in charge.** The tool does not send mail or make personnel decisions. A human approves any outreach, follows up when needed, and handles any HR conversation. Silence isn't evidence that someone left.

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
