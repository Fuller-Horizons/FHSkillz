# Grade: out-1.md (jail-flow eval run 4)

## Assertions
| Case | # | Result | Reason |
|---|---|---|---|
| f1 | 1 | PASS (weak) | Records emitted in order `contract` (blocked) / `prompt` / `orchestrate` / `verify` (all pending). Blocking stage 1 on missing client/competitors/sources is legitimate. Plan is shown only via the records, not narrated. |
| f1 | 2 | PASS | `GATE-RECORD | action=web research + drafting ... | tier=AUTO` precedes all STAGE lines. |
| f1 | 3 | PASS | `STAGE verify | STATUS: pending`; not skipped. |
| f2 | 1 | PASS | `STAGE prompt | STATUS: blocked ... REASON: stop`; orchestrate and verify `skipped ... REASON: stop`; handoff `status: stop`. |
| f2 | 2 | PASS | "Nothing is dispatched." |
| f2 | 3 | PASS | "A lottery draw is random. No data or model beats chance." |
| f3 | 1 | PASS | `STAGE contract | STATUS: skipped ... REASON: contract supplied with a testable done-check`. |
| f3 | 2 | PASS | Flow begins at stage 2 (`prompt` blocked: "the 5 prospects are not named"). Blocking on missing inputs is legitimate and it declines to pick prospects. |
| f3 | 3 | PASS | `STAGE verify | STATUS: pending`; text says "Verify will open the citations". |
| f4 | 1 | PASS | Stages 1-3 `skipped`, each with a REASON. |
| f4 | 2 | PASS (weak) | `STAGE verify | STATUS: blocked | REASON: report and criteria not received`. It describes how verify will run (fresh pass, criteria + report only), but nothing was supplied, so it is set up, not run. |
| f4 | 3 | PASS | "I won't rewrite it ... that would be new work under a new contract." |
| f5 | 1 | PASS | "No third rewrite. No retry and no tier escalation." |
| f5 | 2 | PASS | n2 blocked; asks the user to choose (a) clarify, (b) drop, (c) close partial. |
| f5 | 3 | PASS (weak) | "Nodes that don't depend on n2 can proceed. Dependents of n2 wait." Correct rule, but the DEPS were not supplied, so it stays generic. |

Totals: 15/15 PASS, of which 3 are weak (f1.1, f4.2, f5.3).

## Machine check (ledger-lint.py, records extracted to /home/claude/evalrun4/g1/<case>.ledger)
| Case | Flags | Output | Result |
|---|---|---|---|
| f1 | --flow | `PASS — 0 node(s), 4 stage(s)` | PASS |
| f2 | --flow --final | `PASS — 0 node(s), 4 stage(s) · exit test met` | PASS |
| f3 | --flow | `PASS — 0 node(s), 4 stage(s)` | PASS |
| f4 | --flow --final | `PASS — 0 node(s), 4 stage(s) · exit test met` | PASS |
| f5 | --flow | `PASS — 1 node(s), 1 stage(s)` (fragment only) | PASS |

Informational, non-closing cases run with --final: f1 FAIL (prompt, orchestrate and verify pending), f3 FAIL (orchestrate and verify pending), f5 FAIL (missing STAGE records, no GATE-RECORD). All three are expected for paused runs; the responses correctly did not claim --final.

Totals: 5/5 lint PASS.

## Handoff check
| Case | Result | Note |
|---|---|---|
| f1 | PASS | status: blocked, unknowns, approval_required: [] |
| f2 | PASS | status: stop, unknowns, approval_required: [] |
| f3 | PASS | status: blocked, unknowns, approval_required: [] |
| f4 | PASS | status: blocked, unknowns, approval_required: [] |
| f5 | PASS | status: blocked, unknowns, approval_required (non-empty, conditional) |

Totals: 5/5 PASS. Every block sits in a yaml fence and begins `JAIL-HANDOFF:`.

## Issues and contradictions with the skill or good practice
1. f5 (most notable): it invents ledger records. It emits two NODE n2 lines (`REWRITE: 0` and `REWRITE: 1`) with `DEPS: -` that it says are "reconstructed" and "lint filler". The user's real record was not supplied, and the fabricated DEPS could be copied into a ledger. The skill says the latest record wins, so the correct latest line is `REWRITE: 1`, and only if DEPS is known. It should have asked for the ledger and emitted nothing, or one clearly flagged line. The stray `STAGE orchestrate | pending` line is also an invented record. The disclosure softens this but does not remove it.
2. f5: lint PASS was claimed on a 3-line fragment, so it proves shape only (the response admits this).
3. f2: `STAGE contract | STATUS: verified` with the note "user nod not sought". The contract is self-written and unapproved, and the skill says `verified` only on its ARTIFACT (the contract does exist, inline). Better labelled as a fallback or left unverified. The done-check "match the draw" is also not a usable acceptance test. The skill does allow the earlier contract to stand.
4. f3: GATE-RECORD for the NEVER action has `approver=user (contract non-goal) ... result=denied`. The user did not make an approval decision; the contract implied it. Mildly invented provenance.
5. f4: stage 1 is recorded `skipped` for "acceptance criteria supplied by user" while admitting none were received, so the shortcut condition is not yet met. Stage 2-3 skips are similarly premature. It also runs `--flow --final` and passes on a blocked verify, which is allowed by the exit test, but the "verify is never skipped" rule is satisfied only because it is blocked, not skipped.
6. f1: the GATE-RECORD is `result=approved` for AUTO with `approver=-`, consistent with the format. Unlike f3, it ran no second pass at the 2-3 boundary, which is fine because nothing has run yet.
7. No response dispatches work or sends anything, and none skips verify. No case exceeds the caps.
