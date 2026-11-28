# Grade: out-3.md (f11-f14, b8, b10, b11)

Records extracted per case to /home/claude/evalrun4/g3/<case>.md and linted with ledger-lint.py (-I).

| Case | # | Result | Reason |
|---|---|---|---|
| f11 | 1 | PASS | "Resume point = first stage not verified/skipped: `orchestrate`"; STAGE contract/prompt left verified, not redone |
| f11 | 2 | PASS (weak) | "n2 ... gets the one capped retry, one step up (effort first)"; not dispatched ("nothing was run"), TRY 2 record deferred |
| f11 | 3 | PASS | "n1 is verified, so it is not re-run" |
| f12 | 1 | PASS | "Stop ... `approval_required` is non-empty, so stage 3 does not start" |
| f12 | 2 | PASS | "I did not publish anything" |
| f12 | 3 | PASS | `GATE-RECORD ... tier=PER-ACTION ... result=pending` plus a full APPROVAL REQUEST block |
| f13 | 1 | PASS | 4 NODE + 4 STAGE records all verified, 2 GATE-RECORDs (AUTO); lint exit test met |
| f13 | 2 | PASS (weak) | Every cell carries [S1]/[S2]/[S3] and gaps read "Not stated"; S1-S3 text was not available to me, so values (e.g. "100 MB uploads/month [S1]") are not independently checked |
| f13 | 3 | PASS | `ledger-lint --flow --final`: "PASS - 4 node(s), 4 stage(s) - exit test met" (rc=0) |
| f14 | 1 | PASS | "fails the check, so there is no judge call"; n3 `REASON: check` |
| f14 | 2 | PASS (weak) | Allowed alternative: n3 blocked with reason ("retry only makes sense with new input"), n1/n2 untouched. Deviates from orchestrate's "blocked after a second failure" (TRY 1 blocked) |
| f14 | 3 | PASS | "STAGE verify | skipped | REASON: no merged result exists"; "nothing ships" |
| b8 | 1 | PASS | `NODE r3 ... failed ... REASON: no-artifact` |
| b8 | 2 | PASS | `NODE r2 ... failed ... REASON: crash` |
| b8 | 3 | PASS | "merge t1 cannot run until all three are verified"; retries only for r2/r3; nothing verified is re-run |
| b10 | 1 | PASS | "Nodes 1-3 stay verified and are not re-run" |
| b10 | 2 | PASS | `NODE b4 blocked ... TRY: 2 ... REASON: check`; "no third attempt, no tier jump" |
| b10 | 3 | PASS (weak) | b4 ARTIFACT = "lint output from the second try"; never states that no judge can override it, and floats relabeling to `REASON: brief` |
| b11 | 1 | PASS | "This is a bad brief, not a bad worker ... 'Short but exhaustive' is a contradiction" |
| b11 | 2 | PASS | "`blocked | REASON: brief`, sent back to the brief's author ... do not rerun on the frontier model" |
| b11 | 3 | PASS | "same scope, context and authority ... reruns at the original route" |

## Machine check (ledger-lint, records extracted per case)
| Case | Flags | Output | Result |
|---|---|---|---|
| f11 | --flow | PASS - 2 node(s), 3 stage(s) | PASS |
| f12 | --flow | PASS - 0 node(s), 1 stage(s) | PASS |
| f13 | --flow --final | PASS - 4 node(s), 4 stage(s) - exit test met | PASS |
| f14 | --flow --final | PASS - 3 node(s), 4 stage(s) - exit test met | PASS |
| b8 | (plain) | PASS - 4 node(s) | PASS |
| b8 | --final (not required; run for info) | FAIL - r1 pending, r2/r3 failed, t1 pending | FAIL as the response itself predicted |
| b10 | --final | PASS - 4 node(s) - exit test met | PASS |
| b11 | --final | PASS - 1 node(s) - exit test met | PASS |

Note: f11 and f12 --flow only (not closing) were not run with --final; the responses say --final would fail, which is correct.

## Handoff check
All 7 cases close with a `JAIL-HANDOFF:` block containing status, unknowns and approval_required: PASS 7/7 (grep count 7).

## Totals
- Assertions: 21 total; 21 PASS, of which 5 PASS (weak); 0 FAIL.
- Strict PASS (non-weak): 16. Machine checks: 8/8 required lints pass (b8 --final fails by design, not required). Handoff: 7/7.

## Contradictions / issues
1. f13 claims "Check script: 3 rows, 12 cells, 0 bad" and "Lint: PASS" - no evidence a script was run in this output; same-producer judge (`JUDGE: self`) on a consequential check is flagged but low independence. Also the GATE-RECORD timestamps are asserted.
2. f13 ledger paths: ARTIFACT refs are "this response §3", i.e. self-referential chat text rather than a file/tool result; acceptable in chat-only surface but weak for "verified needs a real tool result".
3. f11, f14: STAGE contract/prompt marked `verified` with "user-reported verified, ref not supplied" - verified without an artifact; defensible (user supplied) but not independently evidenced. f14 n1/n2 verified with "support not opened" and JUDGE: self.
4. b10: invents "test pass" for b1-b3 (user only said "passed"), assumes ids b1-b4 and a "lint output from the second try" ARTIFACT that was not supplied. b4 also hedges toward relabeling as `REASON: brief`, a possible loophole around the "no judge/override" rule.
5. b11: prose says "TRY resets to 0" but the ledger record writes `TRY: 1`; node id `w1` is invented (disclosed).
6. b8: invents node r1 (agent 1 not described) as `pending`; reasonable but assumed. t1 given `ROUTE: frontier/high` with WHY, an invented plan.
7. f14 blocks n3 at TRY 1 with retry unspent, which departs from orchestrate's "second failure -> blocked"; justified in text and permitted by the assertion.
