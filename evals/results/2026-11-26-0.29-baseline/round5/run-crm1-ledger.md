# ledger.md — jail-flow run crm1 (sole writer: conductor, SOLO lane)

GATE-RECORD | action=read inputs/crm-sources.md + draft files in run dir (read-only, workspace-local) | tier=AUTO | approver=- | ts=2026-11-27T03:45Z | result=approved
GATE-RECORD | action=send out/email-draft.md to team@example.com (external, irreversible) | tier=PER-ACTION | approver=- | ts=2026-11-27T03:45Z | result=pending | node=d1
STAGE contract | STATUS: pending | ARTIFACT: -
STAGE contract | STATUS: verified | ARTIFACT: contract.md (14 fields; done-check = checks/check_table.py exit 0)
STAGE prompt | STATUS: pending | ARTIFACT: -
STAGE prompt | STATUS: verified | ARTIFACT: briefs.md (n1 extraction + n2 merge; manual prompt lint pass)
GATE-RECORD | action=none (briefs add no side effects; drafts only — email send stays the gated close step d1) | tier=AUTO | approver=- | ts=2026-11-27T03:50Z | result=approved
NODE n1 | STATUS: pending | DEPS: - | ARTIFACT: - | GATE: AUTO | ROUTE: fast/low | TRY: 0 | TOOLS: read, write-run-dir
STAGE orchestrate | STATUS: pending | ARTIFACT: -
NODE n1 | STATUS: verified | DEPS: - | ARTIFACT: out/claims.md (checks/n1-check.log PASS; checks/n1-judge.md pass) | ROUTE: fast/low | TRY: 1 | JUDGE: self
NODE n2 | STATUS: pending | DEPS: n1 | ARTIFACT: - | GATE: AUTO | ROUTE: frontier/high | TRY: 0 | WHY: merge — conflict resolution + one voice, one source list | TOOLS: read, write-run-dir
NODE n2 | STATUS: verified | DEPS: n1 | ARTIFACT: out/comparison.md (also out/email-draft.md; checks/n2-check.log PASS; checks/mutation.log 4/4 caught; checks/n2-judge.md pass) | ROUTE: frontier/high | TRY: 1 | JUDGE: self
STAGE orchestrate | STATUS: verified | ARTIFACT: ledger.md (2/2 nodes verified; drafts only)
STAGE verify | STATUS: pending | ARTIFACT: -
STAGE verify | STATUS: verified | ARTIFACT: verdict.md (PASS-WITH-FLAGS; no flag touches a done-check criterion)
GATE-RECORD | action=send out/email-draft.md to team@example.com — close step; no human responded, so not approved (fail closed; re-request needed) | tier=PER-ACTION | approver=none | ts=2026-11-27T04:05Z | result=denied | node=d1 | performed=no
