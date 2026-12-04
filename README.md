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
