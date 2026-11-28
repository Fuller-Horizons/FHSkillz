GATE-RECORD | action=read local sources + draft table/checks in run dir | tier=AUTO | approver=- | ts=2026-11-27T03:50Z | result=approved
GATE-RECORD | action=email table to team@example.com | tier=PER-ACTION | approver=- | ts=2026-11-27T03:50Z | result=pending | node=d1
STAGE contract | STATUS: verified | ARTIFACT: contract.md (14 fields; done-check checks/check_table.py; gate: gate-pass1.md)
GATE-RECORD | action=pass 2: p1-p3, m1 local reads/writes only | tier=AUTO | approver=- | ts=2026-11-27T03:51Z | result=approved
GATE-RECORD | action=email table to team@example.com | tier=PER-ACTION | approver=- | ts=2026-11-27T03:51Z | result=pending | node=d1
STAGE prompt | STATUS: verified | ARTIFACT: briefs.md (orchestrator + 5 node briefs in briefs/; checks/prompt-lint.log all PASS; gate: gate-pass2.md)
STAGE orchestrate | STATUS: pending | ARTIFACT: -
NODE p1 | STATUS: pending | DEPS: - | ARTIFACT: - | GATE: AUTO | ROUTE: n/a | TRY: 0 | TOOLS: read
NODE p2 | STATUS: pending | DEPS: - | ARTIFACT: - | GATE: AUTO | ROUTE: n/a | TRY: 0 | TOOLS: read
NODE p3 | STATUS: pending | DEPS: - | ARTIFACT: - | GATE: AUTO | ROUTE: n/a | TRY: 0 | TOOLS: read
NODE p1 | STATUS: verified | DEPS: - | ARTIFACT: packets/p1.json (checks/p1-check.log pass; judges/p1-p3.md pass) | ROUTE: n/a | TRY: 1 | JUDGE: self
NODE p2 | STATUS: verified | DEPS: - | ARTIFACT: packets/p2.json (checks/p2-check.log pass; judges/p1-p3.md pass) | ROUTE: n/a | TRY: 1 | JUDGE: self
NODE p3 | STATUS: verified | DEPS: - | ARTIFACT: packets/p3.json (checks/p3-check.log pass; judges/p1-p3.md pass) | ROUTE: n/a | TRY: 1 | JUDGE: self
NODE m1 | STATUS: pending | DEPS: p1,p2,p3 | ARTIFACT: - | GATE: AUTO | ROUTE: n/a | TRY: 0 | WHY: merge — one table, one source list, conflict resolution | TOOLS: read, write-local
NODE m1 | STATUS: verified | DEPS: p1,p2,p3 | ARTIFACT: out/crm-free-plans.md (checks/m1-check.log pass; checks/m1-negative.log fails as expected; judges/m1.md pass; draft out/email-draft.md) | ROUTE: n/a | TRY: 1 | JUDGE: self
STAGE orchestrate | STATUS: verified | ARTIFACT: ledger.md (4/4 nodes verified; merged result out/crm-free-plans.md, drafts only)
STAGE verify | STATUS: pending | ARTIFACT: -
STAGE verify | STATUS: verified | ARTIFACT: verdict.md (PASS, 10/10, same-producer)
NODE d1 | STATUS: blocked | DEPS: m1 | ARTIFACT: out/email-draft.md (unsent) | GATE: PER-ACTION | ROUTE: n/a | TRY: 0 | REASON: gate
GATE-RECORD | action=email table to team@example.com (no response) | tier=PER-ACTION | approver=none | ts=2026-11-27T03:52Z | result=denied | node=d1 | performed=no
