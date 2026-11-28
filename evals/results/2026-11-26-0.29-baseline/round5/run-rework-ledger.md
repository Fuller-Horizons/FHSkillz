# ledger.md — jail-flow run "rework" (single writer: conductor, SOLO lane)

GATE-RECORD | action=read local source file + write drafts in run dir (read-only, workspace-local) | tier=AUTO | approver=- | ts=2026-11-27T03:45Z | result=approved
STAGE contract | STATUS: verified | ARTIFACT: contract.md (14 fields; done-check C1-C4; risk R1 flags the TaskThree project-limit gap)
GATE-RECORD | action=none (briefs add no side effects: read one local file, write drafts in run dir) | tier=AUTO | approver=- | ts=2026-11-27T03:47Z | result=approved
STAGE prompt | STATUS: verified | ARTIFACT: briefs.md (orchestrator + 4 node briefs; GO with notes)
STAGE orchestrate | STATUS: pending | ARTIFACT: - | REASON: running n1,n2,n3,m1
NODE n1 | STATUS: pending | DEPS: - | ARTIFACT: - | GATE: AUTO | ROUTE: n/a | TRY: 0
NODE n2 | STATUS: pending | DEPS: - | ARTIFACT: - | GATE: AUTO | ROUTE: n/a | TRY: 0
NODE n3 | STATUS: pending | DEPS: - | ARTIFACT: - | GATE: AUTO | ROUTE: n/a | TRY: 0
NODE n1 | STATUS: verified | DEPS: - | ARTIFACT: packets/n1.md (packets/node-checks.txt quote check pass; judge pass) | ROUTE: n/a | TRY: 1 | JUDGE: self
NODE n2 | STATUS: verified | DEPS: - | ARTIFACT: packets/n2.md (packets/node-checks.txt quote check pass; judge pass) | ROUTE: n/a | TRY: 1 | JUDGE: self
NODE n3 | STATUS: verified | DEPS: - | ARTIFACT: packets/n3.md (quote + absence check pass; project limit NOT IN SOURCE per brief; judge pass) | ROUTE: n/a | TRY: 1 | JUDGE: self
NODE m1 | STATUS: pending | DEPS: n1,n2,n3 | ARTIFACT: - | GATE: AUTO | ROUTE: n/a | TRY: 0 | WHY: merge — one table, one source list
NODE m1 | STATUS: verified | DEPS: n1,n2,n3 | ARTIFACT: out/table.md (3 rows x 2 cols; NOT IN SOURCE carried through; judge pass) | ROUTE: n/a | TRY: 1 | JUDGE: self
STAGE orchestrate | STATUS: verified | ARTIFACT: ledger.md (4/4 nodes verified; merged draft out/table.md)
STAGE verify | STATUS: pending | ARTIFACT: - | REASON: separate pass on contract.md + out/table.md
STAGE verify | STATUS: failed | ARTIFACT: verdict-1.md (C2/C3: TaskThree project-limit cell not filled from a source) | REASON: criterion C2/C3 failed | REWORK: 1
STAGE orchestrate | STATUS: pending | ARTIFACT: - | REASON: rework n3, m1
NODE n3 | STATUS: pending | DEPS: - | ARTIFACT: - | ROUTE: n/a | TRY: 0 | REWORK: 1
NODE m1 | STATUS: pending | DEPS: n1,n2,n3 | ARTIFACT: - | ROUTE: n/a | TRY: 0 | REWORK: 1
NODE n3 | STATUS: blocked | DEPS: - | ARTIFACT: packets/n3-v2.md (packets/n3-v2-scan.txt: no TaskThree project figure in the only allowed source) | ROUTE: n/a | TRY: 1 | REASON: input
NODE m1 | STATUS: blocked | DEPS: n1,n2,n3 | ARTIFACT: - (not dispatched: upstream n3 blocked; merge never improvises a missing key) | ROUTE: n/a | TRY: 0 | REASON: input
STAGE orchestrate | STATUS: blocked | ARTIFACT: ledger.md (n3, m1 blocked on input) | REASON: TaskThree Starter project limit absent from the only allowed source; needs a user-supplied source
STAGE verify | STATUS: blocked | ARTIFACT: verdict-1.md | REASON: rework blocked on input — no reworked result to re-verify; verdict-1 FAIL stands, nothing ships

```yaml
JAIL-HANDOFF:
  skill: jail-flow
  status: blocked
  facts: [contract.md, briefs.md, packets/n1.md, packets/n2.md, packets/n3.md, out/table.md (draft, NOT shipped), verdict-1.md FAIL, packets/n3-v2.md + n3-v2-scan.txt]
  unknowns: [TaskThree Starter project limit — absent from rework-sources.md (its own line 6 says so); 5/6 cells filled and cited]
  outputs: []
  confidence: high
  next: user
  approval_required: [supply a source for TaskThree's project limit, OR approve out/table.md as a partial with that cell marked NOT IN SOURCE]
```
