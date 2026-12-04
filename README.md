# Frictional PM

[**Frictional**](https://github.com/nikbearbrown/frictional) is a read-only tool for finding and documenting **evidence of work**. It looks at the project itself and the record of how it changed: files and deliverables, commits and diffs, dated notes about what someone tried or revised, and tests or review results. It points to where that evidence lives and says what it could not check. A polished update, by itself, is not evidence that the work happened.

**Frictional PM** runs Frictional unchanged and uses its findings for weekly reviews of fellows and volunteers. It starts with the work, not just the assertions in a weekly report. For example, if a fellow says they fixed an import bug, the review points to the exact diff, the failing example, and the test result after the fix. If it finds a diff but no test result, it can point to the change without treating the fix as verified. The output is a private, dated assessment and draft feedback about what the evidence shows and what to do next.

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

For Humanitarians AI, a copy of each dated weekly assessment is kept in a separate private archive for Nik Bear Brown. Fellows and other contributors do not have access to that archive. Editing a submission, updating a PR, or replacing a file on GitHub does not change the saved private assessment. Corrections and backfilled work can be recorded in a new, dated review without overwriting the original.

To keep a weekly record, use a separately approved private checkout or workspace with owner-only permissions. Add `--private-weekly-root /path/to/private-checkout` to the command above. It creates `frictional-pm/<week-start>/weekly-assessment.md` with the week’s observations and next steps. It excludes OPT notes, contact addresses, and raw audit facts. Nothing is committed to Git or uploaded automatically. Review the audience before committing to a designated private repo. Never point the output at a public repo.
