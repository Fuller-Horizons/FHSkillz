# Example ledgers — jail-flow

Seven ledgers that pass `ledger-lint.py --final` (full run, STOP, rework, delivery after verify, approved partial, awaiting the user, planned fan-out with a restart). The repo validator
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

## 4. Delivery after verify — "then email it to my team"

The request names the send, so the briefs plan it, but the user approves
only after seeing the verified table. Stage 3 drafts the email; the send
is its own node, recorded after verify.

<!-- ledger -->
```
GATE-RECORD | action=read sources + write drafts in the run folder | tier=AUTO | approver=- | ts=2026-11-28T09:00Z | result=approved
STAGE contract | STATUS: verified | ARTIFACT: contract.md (done-check: 12 cells, each cited)
GATE-RECORD | action=email table to team@example.com (planned, close step) | tier=PER-ACTION | approver=- | ts=2026-11-28T09:04Z | result=pending | node=d1
STAGE prompt | STATUS: verified | ARTIFACT: briefs.md (2 node briefs + draft-email brief)
NODE x1 | STATUS: verified | DEPS: - | ARTIFACT: packets/claims.json (quote check pass; judge pass) | GATE: AUTO | ROUTE: fast/med | TRY: 1 | JUDGE: independent
NODE m1 | STATUS: verified | DEPS: x1 | ARTIFACT: out/table.md + out/email-draft.md (draft, not sent) | GATE: AUTO | ROUTE: fast/med | TRY: 1 | WHY: merge | JUDGE: independent
STAGE orchestrate | STATUS: verified | ARTIFACT: ledger.md (2/2 nodes)
STAGE verify | STATUS: verified | ARTIFACT: verdict.md (PASS, 4/4 criteria)
NODE d1 | STATUS: pending | DEPS: m1 | ARTIFACT: - | GATE: PER-ACTION | TOOLS: email | KEY: table email -> team@example.com | ROUTE: n/a | TRY: 0
PAUSE q1 | ASK: Table verified (verdict.md). Send out/email-draft.md to team@example.com? | FOR: gate=email table | OPTIONS: send / hold | DECIDER: user
RESUME q1 | ANSWER: send | BY: jonathan | TS: 2026-11-28T09:20Z
GATE-RECORD | action=email table to team@example.com | tier=PER-ACTION | approver=jonathan | ts=2026-11-28T09:20Z | result=approved | node=d1 | resume=q1
NODE d1 | STATUS: verified | DEPS: m1 | ARTIFACT: logs/send.log (1 message, id 7f3a; recipient matches) | ROUTE: n/a | TRY: 1 | JUDGE: independent
```
<!-- ledger -->

## 5. Approved partial — one item can't be finished

Node b is blocked on input. The partial is offered only after the block,
approved by a named person at PER-ACTION, then verified against the
criteria it covers.

<!-- ledger -->
```
GATE-RECORD | action=read + draft only | tier=AUTO | approver=- | ts=2026-11-28T10:00Z | result=approved
STAGE contract | STATUS: verified | ARTIFACT: contract.md (criteria C1-C3)
GATE-RECORD | action=none (briefs add no side effects) | tier=AUTO | approver=- | ts=2026-11-28T10:03Z | result=approved
STAGE prompt | STATUS: verified | ARTIFACT: briefs.md
NODE a | STATUS: verified | DEPS: - | ARTIFACT: packets/a.json (check pass; judge pass) | GATE: AUTO | ROUTE: fast/med | TRY: 1 | JUDGE: independent
NODE b | STATUS: blocked | DEPS: - | ARTIFACT: packets/b-scan.txt (no source states b's limit) | GATE: AUTO | ROUTE: fast/med | TRY: 1 | REASON: input
PAUSE q1 | ASK: No source gives b's limit (C3). Supply one, or ship a partial covering C1-C2? | FOR: node=b | OPTIONS: supply source / partial | DECIDER: user
RESUME q1 | ANSWER: ship partial, mark C3 not stated | BY: jonathan | TS: 2026-11-28T10:30Z
GATE-RECORD | action=ship partial without b (C3 marked not stated) | tier=PER-ACTION | approver=jonathan | ts=2026-11-28T10:30Z | result=approved | resume=q1
STAGE orchestrate | STATUS: blocked | ARTIFACT: out/partial.md | REASON: user-approved partial
STAGE verify | STATUS: verified | ARTIFACT: verdict.md (C1-C2 pass; C3 marked not stated as approved)
```
<!-- ledger -->

## 6. Awaiting the user — the contract can't be met yet

The gap shows at stage 1, so the run asks before any work is dispatched
and every later stage waits.

<!-- ledger -->
```
GATE-RECORD | action=read the source file + draft the contract | tier=AUTO | approver=- | ts=2026-11-28T11:00Z | result=approved
STAGE contract | STATUS: pending | ARTIFACT: contract.md (draft; done-check needs a cell no source fills)
PAUSE q1 | ASK: The source has no project limit for TaskThree. Add a source, accept "not stated", or drop the column? | FOR: stage=contract | DECIDER: user
STAGE contract | STATUS: blocked | ARTIFACT: contract.md (draft) | REASON: awaiting user answer to q1
STAGE prompt | STATUS: blocked | ARTIFACT: - | REASON: awaiting contract
STAGE orchestrate | STATUS: blocked | ARTIFACT: - | REASON: awaiting contract
STAGE verify | STATUS: blocked | ARTIFACT: - | REASON: awaiting contract
```
<!-- ledger -->

## 7. Planned fan-out, snapshots, a crash and a restart

Stage 2 writes the graph as PLAN-NODE lines; each verified stage carries a
`SNAP` hash from `ledger-snapshot.py`. Session 1 dies while `s.2` is
running; session 2 appends RESTART, closes the claim as a crash, and redoes
only `s.2` — `s.1` stays verified.

<!-- ledger -->
```
GATE-RECORD | action=read sources + write drafts in the run folder | tier=AUTO | approver=- | ts=2026-11-28T16:00Z | result=approved
STAGE contract | STATUS: verified | ARTIFACT: contract.md (done-check: 3 summaries, each cited)
GATE-RECORD | action=none (briefs add no side effects) | tier=AUTO | approver=- | ts=2026-11-28T16:04Z | result=approved
PLAN-NODE s.* | DEPS: - | GATE: AUTO
PLAN-NODE m | DEPS: s.* | GATE: AUTO | FANOUT: s=3
STAGE prompt | STATUS: verified | ARTIFACT: briefs.md (item brief + merge brief) | SNAP: state-prompt.json#9363e19b
NODE s.1 | STATUS: verified | DEPS: - | ARTIFACT: out/s1.md (cite check pass; judge pass) | GATE: AUTO | ROUTE: fast/med | TRY: 1 | JUDGE: independent
TRACE s.1 | TRY: 1 | MODEL: fast | EFFORT: med | TOKENS: 9100 | MS: 22000 | CALLS: 4
NODE s.2 | STATUS: pending | DEPS: - | ARTIFACT: - | GATE: AUTO | ROUTE: fast/med | TRY: 0
RUNNING s.2 | by=subagent-2 | until=2026-11-28T16:20Z
RESTART | at=10 | by=orchestrator (session 2) | ts=2026-11-28T16:45Z
NODE s.2 | STATUS: failed | DEPS: - | ARTIFACT: logs/session-1-ended.txt | ROUTE: fast/med | TRY: 1 | REASON: crash
NODE s.2 | STATUS: verified | DEPS: - | ARTIFACT: out/s2.md (cite check pass; judge pass) | ROUTE: fast/high | TRY: 2 | JUDGE: independent
NODE s.3 | STATUS: verified | DEPS: - | ARTIFACT: out/s3.md (cite check pass; judge pass) | GATE: AUTO | ROUTE: fast/med | TRY: 1 | JUDGE: independent
NODE m | STATUS: verified | DEPS: s.* | ARTIFACT: out/summaries.md (3 sections, one source list; judge pass) | GATE: AUTO | FANOUT: s=3 | ROUTE: fast/med | TRY: 1 | JUDGE: independent
STAGE orchestrate | STATUS: verified | ARTIFACT: ledger.md (4/4 nodes) | SNAP: state-orchestrate.json#0d8a80cb
STAGE verify | STATUS: verified | ARTIFACT: verdict.md (PASS, 3/3 criteria)
```
<!-- ledger -->
