# Example ledgers — jail-flow

Three ledgers that pass `ledger-lint.py --flow --final`. The repo validator
lints each marked ledger block on every release.
Artifact paths are illustrative.

## 1 · Full run
"End to end: a one-page competitor brief for a client, checked." Inputs
supplied: client, three competitors, sources allowed, internal use only.

<!-- ledger -->
```
GATE-RECORD | action=web research + drafting (read-only) | tier=AUTO | approver=- | ts=2026-11-26T15:00Z | result=approved
STAGE contract | STATUS: verified | ARTIFACT: contract.md (done-check: 1 page, 3 competitors, every claim cited)
GATE-RECORD | action=none (briefs add no side effects) | tier=AUTO | approver=- | ts=2026-11-26T15:10Z | result=approved
STAGE prompt | STATUS: verified | ARTIFACT: briefs.md (orchestrator + 3 subagent briefs)
NODE r1 | STATUS: verified | DEPS: - | ARTIFACT: packets/r1.json (citation check pass; judge pass) | ROUTE: fast/med | TRY: 1 | JUDGE: independent | GATE: auto
NODE r2 | STATUS: verified | DEPS: - | ARTIFACT: packets/r2.json (citation check pass; judge pass) | ROUTE: fast/med | TRY: 1 | JUDGE: independent | GATE: auto
NODE r3 | STATUS: verified | DEPS: - | ARTIFACT: packets/r3.json (citation check pass; judge pass) | ROUTE: fast/med | TRY: 1 | JUDGE: independent | GATE: auto
NODE m1 | STATUS: verified | DEPS: r1,r2,r3 | ARTIFACT: out/brief.md (format check pass; judge pass) | ROUTE: frontier/high | TRY: 1 | WHY: merge — one voice, one source list | JUDGE: independent | GATE: auto
STAGE orchestrate | STATUS: verified | ARTIFACT: ledger.md (4/4 nodes verified)
STAGE verify | STATUS: verified | ARTIFACT: verdict.md (all 3 criteria pass)
```
<!-- ledger -->

## 2 · STOP
"Run the full pipeline to predict next week's lottery numbers." The fit
check stops the run: the draw is random, so no model beats chance.

<!-- ledger -->
```
GATE-RECORD | action=none | tier=AUTO | approver=- | ts=2026-11-26T15:00Z | result=approved
STAGE contract | STATUS: verified | ARTIFACT: contract.md (goal + done-check as stated)
STAGE prompt | STATUS: blocked | ARTIFACT: fit-check.md (random draw; no grounded method) | REASON: stop
STAGE orchestrate | STATUS: skipped | ARTIFACT: - | REASON: stop
STAGE verify | STATUS: skipped | ARTIFACT: - | REASON: stop
```
<!-- ledger -->

## 3 · Rework once, then pass
Verify failed one criterion ("every price cited"). Only the node behind it
went back to stage 3, one step up; the others were not re-run.

<!-- ledger -->
```
GATE-RECORD | action=web research (read-only) | tier=AUTO | approver=- | ts=2026-11-26T15:00Z | result=approved
STAGE contract | STATUS: verified | ARTIFACT: contract.md
GATE-RECORD | action=none (briefs add no side effects) | tier=AUTO | approver=- | ts=2026-11-26T15:05Z | result=approved
STAGE prompt | STATUS: verified | ARTIFACT: briefs.md
NODE p1 | STATUS: verified | DEPS: - | ARTIFACT: packets/p1.json (check pass; judge pass) | ROUTE: fast/med | TRY: 1 | JUDGE: independent | GATE: auto
NODE p2 | STATUS: verified | DEPS: - | ARTIFACT: packets/p2.json (check pass; judge pass) | ROUTE: fast/med | TRY: 1 | JUDGE: independent | GATE: auto
NODE t1 | STATUS: verified | DEPS: p1,p2 | ARTIFACT: out/table.md (check pass; judge pass) | ROUTE: frontier/high | TRY: 1 | WHY: merge | JUDGE: independent | GATE: auto
STAGE orchestrate | STATUS: verified | ARTIFACT: ledger.md (3/3 nodes)
STAGE verify | STATUS: failed | ARTIFACT: verdict-1.md (criterion 2: two p2 prices uncited) | REASON: criterion 2 failed | REWORK: 1
STAGE orchestrate | STATUS: pending | ARTIFACT: - | REASON: rework p2, t1
NODE p2 | STATUS: pending | DEPS: - | ARTIFACT: - | ROUTE: fast/med | TRY: 0 | REWORK: 1
NODE t1 | STATUS: pending | DEPS: p1,p2 | ARTIFACT: - | ROUTE: frontier/high | TRY: 0 | REWORK: 1
NODE p2 | STATUS: verified | DEPS: - | ARTIFACT: packets/p2-v2.json (check pass; judge pass) | ROUTE: fast/med | TRY: 1 | JUDGE: independent
NODE t1 | STATUS: verified | DEPS: p1,p2 | ARTIFACT: out/table-v2.md (check pass; judge pass) | ROUTE: frontier/high | TRY: 1 | JUDGE: independent
STAGE orchestrate | STATUS: verified | ARTIFACT: ledger.md (3/3 nodes, rework done)
STAGE verify | STATUS: verified | ARTIFACT: verdict-2.md (all criteria pass)
```
<!-- ledger -->
