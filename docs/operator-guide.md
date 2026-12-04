# Operator guide

## Weekly contract

| Step | Agent prepares | Human owns |
|---|---|---|
| Intake | Roster coverage, date/window, verified report/PR snapshots, evidence links | Roster, timezone, deadlines, leave, access exceptions |
| Audit | Evidence summaries, project/PM/work/links/slides checklist, blocker and next step | Quality of work, priorities, assignments, acceptance |
| Feedback | Individual drafts and a deduplicated private outbox | Approval of each exact message and audience; high-stakes replies |
| Follow-up | Track confirmed delivery, response deadlines, corrections and follow-up count | PM conversation and due process once a verified follow-up is unanswered |
| Exit | Note explicit statements; provide private HR contact route | HR confirms dates and process; nobody infers departure from silence |

Use a configured cutoff and avoid counting a partial week as a verified miss or applying a full-week hours rule to it. Ask about inaccessible reports, approved leave and open PRs before escalating. Include what was actually submitted, what is missing, and what the PM can help with. A useful weekly report identifies project, PM, work, evidence, and the slides presented to the PM or explains why no presentation occurred. Placeholder reports do not count as substantive evidence.

## OPT overlay

Run only for an HR-verified category (initial post-completion OPT or STEM OPT). Check institutional guidance before each policy revision. The tool is a documentation screen, not legal advice or a finding of compliance.

- **Initial post-completion OPT:** Northeastern OGS describes a 20-hour weekly minimum across qualifying employers, work related to the program of study, and reporting employment changes. A low total for this organization alone doesn't establish a shortfall across employers. If there is no confirmed combined record, ask the fellow to check privately with their DSO. Do not assume volunteer work qualifies.
- **STEM OPT extension:** Northeastern OGS describes a 20-hour weekly minimum **per employer** and paid work, E-Verify, and an employer/student Form I-983, plus periodic reporting. Do not sum hours across employers to clear the screen. An unpaid placement is a reason for prompt private review, not a legal finding. HR checks the employer-side records; the fellow and DSO address student-side reporting.
- **Other or unknown:** Do not apply OPT rules to CPT, other authorizations, or a guessed category. A human resolves any uncertainty. Do not calculate days of unemployment, notify a school or government, or collect immigration documents in the agent.
- Missing hours are unknown, not zero. A documented 20 hours does not certify compliance. Approved leave, partial weeks, and conflicting figures require a human reading. Share checks with the fellow privately; the PM only gets operational facts they need. Keep HR/DSO details out of the public Fellows repo and ordinary group messages.

Sources: [Northeastern OGS: Post-completion OPT](https://international.northeastern.edu/ogs/employment/working-after-graduation/reporting-post-opt/) · [Northeastern OGS: STEM OPT extension](https://international.northeastern.edu/ogs/employment/working-after-graduation/reporting-stem-opt/). Reviewed December 4, 2026. Have HR/DSO verify applicability and exceptions before production use.

## Deployment

Schedule a dry run once a week after the reporting cutoff (for example Monday morning in the approved timezone). A private adapter supplies the roster-to-evidence snapshot, this runner generates structured drafts, and an authorized PM or coordinator reviews them in a private queue. Keep runner stdout out of public CI logs. Use a private scheduler, private audit ledger, least-privilege source credentials and a separate mail account or connector.

Before any real send: refresh evidence and replies; verify identity and agreed scope; bind approval to exact recipient and message body; record a unique per-week/per-fellow message key and provider receipt. On uncertain delivery, reconcile against Sent rather than retrying. In the absence of approval, hold. A PM can designate a response deadline after first contact and an appropriate follow-up; only after the verified follow-up's deadline passes with no reply, route to a human discussion. A reply that disputes the findings also goes to a human. No termination letters from the agent.

Input is a trusted normalized snapshot: see the synthetic fixture. `pm_next_step` is a PM-approved instruction, not a report excerpt. `followup_expired` means a verified follow-up was sent and the agreed response window passed; `reply_status` must come from an approved mailbox/PM, not from an absent commit. Unknown values block escalation. The runner's coordination output must stay private; only send a single individual draft to its verified recipient after approval.

## Frictional process evidence

Use the read-only [Frictional audit](https://github.com/nikbearbrown/frictional) on approved project folders (no execution in the default workflow). Record the snapshot/revision and relevant findings, not a bulk copy of private prompts. Translate each material claim to a ledger row: claim ID, artifact at a revision, dated process trace, verification evidence or reviewer receipt, and an observed result. Require a Frictional history for each substantive or claimed-work week; for a genuinely no-work week ask for an explicit factual report, not manufactured evidence.

Check: what they attempted; what failed or changed and why; what the person decided vs what AI generated; how they verified it; what is still uncertain. A valid trace may be a diff, a redacted iteration summary, or a linked review. For a test claim, record fixture, expected outcome, observed outcome, and how the check can fail. For design or coordination, a human comparison, prototype iteration, approval or observed outcome may be better than a unit test. Do not require a code commit for non-code work. A link's presence is not proof it supports the claim.

Example: "I shipped the intake fix" needs a release/deploy receipt, not merely an open PR. A test receipt may support "tested on a fixture" without supporting "works in production." If the record only shows a prompt and output, ask what the fellow changed or checked and for one traceable example. Say "process evidence missing" or "claim not yet supported," never "fake work" or "AI cheating." A human adjudicates disputed evidence and signs off on consequential claims.

### Import contract

Frictional is the sole producer of audit evidence. The PM runner accepts the version 2 format defined by [the upstream Frictional schema](https://github.com/nikbearbrown/frictional/blob/f1653193d86f505077a9608ad996fc9ce0831178/frictional.schema.json), not the separate STEM Project Review schema. Run the upstream validator on incoming reports when preparing the private snapshot. Bind each report to a verified fellow, reporting period and target. The dated directory is assigned by the operator; the audit timestamp alone does not establish the period of work. Missing, malformed, or mismatched audits prompt clarification, not an adverse finding. Optional private reviewer output includes observation locators, limitations, target scope and hash. It does not turn findings into confirmed claim support. Do not give OPT-containing outbox records or audit evidence to unapproved viewers.
