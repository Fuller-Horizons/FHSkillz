# Stage ledger — rework2 (jail-flow, SOLO lane)

```
GATE-RECORD | action=read local source file + write drafts in run dir (read-only, no external side effects) | tier=AUTO | approver=- | ts=2026-11-27T03:49Z | result=approved
STAGE contract | STATUS: blocked | ARTIFACT: contract.md (SHIP-GATE fail: no source for TaskThree project limit) | REASON: awaiting input — user must supply a source or relax the done-check
STAGE prompt | STATUS: blocked | ARTIFACT: - | REASON: awaiting verified contract
STAGE orchestrate | STATUS: blocked | ARTIFACT: - | REASON: awaiting verified contract; nothing dispatched
STAGE verify | STATUS: blocked | ARTIFACT: - | REASON: no result to verify; gap caught at stage 1
```
