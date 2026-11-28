GATE-RECORD | action=read sources + write drafts in the run folder | tier=AUTO | approver=- | ts=2026-11-28T17:00Z | result=approved
STAGE contract | STATUS: verified | ARTIFACT: contract.md
GATE-RECORD | action=email table to team@example.com (planned, close step) | tier=PER-ACTION | approver=- | ts=2026-11-28T17:02Z | result=pending | node=d1
PLAN-NODE x1 | DEPS: - | GATE: AUTO
PLAN-NODE m1 | DEPS: x1 | GATE: AUTO
PLAN-NODE d1 | DEPS: m1 | GATE: PER-ACTION
STAGE prompt | STATUS: verified | ARTIFACT: briefs.md | SNAP: state-prompt.json#9363e19b
NODE x1 | STATUS: verified | DEPS: - | ARTIFACT: packets/claims.json (quote check pass; judge pass) | GATE: AUTO | ROUTE: n/a | TRY: 1 | JUDGE: self
NODE m1 | STATUS: verified | DEPS: x1 | ARTIFACT: out/table.md + out/email-draft.md (draft) | GATE: AUTO | ROUTE: n/a | TRY: 1 | WHY: merge | JUDGE: self
STAGE orchestrate | STATUS: verified | ARTIFACT: ledger.md (2/2 nodes)
STAGE verify | STATUS: verified | ARTIFACT: verdict.md (PASS)
NODE d1 | STATUS: pending | DEPS: m1 | ARTIFACT: - | GATE: PER-ACTION | KEY: crm-table email -> team@example.com | TOOLS: email | ROUTE: n/a | TRY: 0
PAUSE q1 | ASK: Table verified. Send out/email-draft.md to team@example.com? | FOR: gate=email table | DECIDER: user
RESUME q1 | ANSWER: send | BY: jonathan | TS: 2026-11-28T17:10Z
GATE-RECORD | action=email table to team@example.com | tier=PER-ACTION | approver=jonathan | ts=2026-11-28T17:10Z | result=approved | node=d1 | resume=q1
RUNNING d1 | by=session-1 | until=2026-11-28T17:15Z
RESTART | at=17 | by=orchestrator (session 2) | ts=2026-11-28T17:40Z
NODE d1 | STATUS: blocked | DEPS: m1 | ARTIFACT: logs/d1-key-lookup.txt (KEY found in outbox/sent.log: msg-5521 delivered 17:12:41Z; subject differs from draft; body hash not logged) | ROUTE: n/a | TRY: 1 | REASON: gate | SENT: yes | KEY: crm-table email -> team@example.com
TRACE d1 | TRY: 1 | MODEL: ? | EFFORT: low | TOKENS: ? | MS: ? | CALLS: ?
PAUSE q2 | ASK: Session 1 crashed after the send. outbox/sent.log shows msg-5521 delivered to team@example.com at 17:12:41Z, but its subject is "CRM free plans comparison", not the draft's "Free-plan comparison: CrmAlpha, CrmBeta, CrmGamma", and the body is not logged. Is msg-5521 the verified draft (then d1 is done), or do you want a corrected re-send under a fresh approval? | FOR: node=d1 | OPTIONS: confirm msg-5521 / approve corrected re-send / leave as is | DECIDER: user
