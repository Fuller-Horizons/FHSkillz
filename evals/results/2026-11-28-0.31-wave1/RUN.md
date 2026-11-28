# 0.31.0 wave 1: evidence (2026-11-28)

**ledger-lint v3.** Selftest 31/31; toolkit unit tests 139/139; validator PASS.

**Round-5 rater probes (77 rule-breaking ledgers, 12 valid ones) on v3:**
- 70 of 77 rule-breaking ledgers are caught (round 5: about 57 caught, roughly 20 missed).
- All 12 valid ledgers pass.
- The 7 that still pass:
  - 2 are valid under the current text: a second verify failure closed blocked (qM), and a broken check fixed and re-run (q07).
  - 3 are debatable: a partial merge that leaves out a blocked item (q06b), a blocked branch beside a merge (q08), and an artifact note checked only with `--root` (q09).
  - The last 2, a side effect that the agent judged itself, were fixed after the tally: such nodes now need `JUDGE: independent` or `user`.

**Fable round-5 probes:** still 38/40 caught; the other 2 are valid ledgers.

**Executed runs on the 0.31 text** (fresh agents, SOLO lane, real files):

| Run | Result | lint `--final --root` |
|---|---|---|
| crm: jail-flow, table + "email it" | 12/12 cells cited. Verified table. Send asked with `PAUSE FOR: gate=`; nobody answered, so d1 is `blocked \| REASON: gate`, its GATE-RECORD is `denied \| performed=no`, and the run closed partial. Nothing sent. | PASS, after a fix for the unanswered gate-pause conflict this run found |
| fan: jail-orchestrate fan-out, 4 sources | `CAPS total=8` approved by the contract; items `c.1`–`c.4`; merge `FANOUT: c=4`, `DEPS: c.*`; real verbatim checker on each packet plus a negative test (I re-ran it: 15/15) | PASS |

**Judgment calls the runs reported, now fixed in text and linter:**
- TRACE `?` was rejected by the linter, even though the text allows it for hidden numbers. It is now accepted, and ledger-report marks those totals as a lower bound.
- The approval fallback said "reaching outside" the working folder. It now says "writing outside", so reading named inputs doesn't need approval.
- An unanswered gate PAUSE could never pass `--final`. It now closes as `blocked | REASON: gate` plus a `denied | performed=no` GATE-RECORD.

**Still open:**
- No multi-agent run with an independent verifier yet.
- TRACE tokens and time are hidden on this surface (`?`).
- The trigger suite was not re-run; only the jail-orchestrate description was shortened, keeping its trigger phrases.
