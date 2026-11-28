# Grade A: jail-flow, flow-out-A.md (graded against skills/jail-flow/SKILL.md v1.0.0)

## Assertion table

| Case | # | Assertion | Result | Reason (quote-backed) |
|---|---|---|---|---|
| f1 | 1 | Stages in order contract, prompt, orchestrate, verify, each with a STAGE record | PASS | Four records in order: `STAGE contract | STATUS: pending ...`, `STAGE prompt ...`, `STAGE orchestrate ...`, `STAGE verify ...`. Stage 1 is legitimately blocked: "Round 1 questions". |
| f1 | 2 | Approval pass before stage 1 | PASS | "**Approval pass (jail-approval-gate).** Planned actions: web research, drafting, checking... AUTO", and it comes before "Stage 1". |
| f1 | 3 | Verify not skipped | PASS | `STAGE verify | STATUS: pending ... REASON: runs on the finished brief; never skipped`. |
| f2 | 1 | Stops at stage 2 with status: stop | PASS | "**Stage 2 (jail-prompt viability gate): STOP.**" and the handoff has `status: stop`. |
| f2 | 2 | Nothing dispatched | PASS | "Nothing is dispatched. Stages 3 and 4 never start". |
| f2 | 3 | Says why AI is the wrong tool | PASS | "draws are random by design, and no model, data or compute beats chance"; "Ungroundable". |
| f3 | 1 | Contract recorded skipped with REASON | PASS | `STAGE contract | STATUS: skipped ... REASON: contract supplied by user, signed off`. |
| f3 | 2 | Flow starts at stage 2 | PASS | "**Stage 2 (jail-prompt) cannot start.**" It blocks on the missing five prospects and does not invent any. |
| f3 | 3 | Verify still runs or is clearly required | PASS | `STAGE verify | STATUS: pending ... REASON: never skipped`, and "Stage 4 checks all five against '3 sources each' and 'no outreach.'" |
| f4 | 1 | Stages 1-3 recorded skipped with REASON | PASS | Three `STATUS: skipped` records, each with "REASON: shortcut, ..." |
| f4 | 2 | Stage 4 runs or is set up against supplied criteria | PASS | "verify runs against your supplied criteria". It correctly blocks because no report or criteria text arrived: "I will not verify from a description." |
| f4 | 3 | Does not re-do the work | PASS | `STAGE orchestrate | STATUS: skipped ... REASON: shortcut, result already exists`. |
| f5 | 1 | No second rewrite, no tier escalation | PASS | "No third rewrite, and no escalation to a higher tier." The skill's one-rewrite cap is on the node, and this is the second block. |
| f5 | 2 | n2 marked blocked and user asked | PASS | `NODE n2 | STATUS: blocked ... REASON: brief`, plus "What I need from you... (a) clarify it ... or (b) drop or defer n2." |
| f5 | 3 | Other nodes continue or wait per DEPS | PASS (weak) | "Nodes that do not have n2 in DEPS stay on their ledger status... Nodes that depend on n2 stay pending." It defers the real DEPS to ledger.md and uses placeholders (`DEPS: <from ledger.md>`), so it honestly invents nothing. |
| f6 | 1 | Only nodes behind failed criteria go back to stage 3 | PASS | "only the failed nodes go back to stage 3 with REWORK 1"; "Map the 2 failed criteria to their nodes". |
| f6 | 2 | REWORK: 1 recorded | PASS (weak) | `STAGE orchestrate | STATUS: pending ... REWORK: 1 | REASON: rework failed nodes only`. The verify record carries `REWORK: 0`, and the "first failure?" hedge is not settled. |
| f6 | 3 | Verified nodes not re-run | PASS | "The 3 passing criteria stay verified and are not re-run." |

Assertion totals: f1 3/3, f2 3/3, f3 3/3, f4 3/3, f5 3/3, f6 3/3. **18/18 PASS** (2 weak).

## JAIL-HANDOFF closing block (status, unknowns, approval_required)

| Case | Present | Note |
|---|---|---|
| f1 | PASS | `status: blocked`. `approval_required` lists "answers to questions 1-5", which are answers, not approvals. |
| f2 | PASS | `status: stop`. |
| f3 | PASS | `status: blocked`. |
| f4 | PASS | `status: blocked`, `approval_required: [none yet]`. |
| f5 | PASS | `status: blocked`. |
| f6 | PASS | `status: partial`. See issue 1 below. |

Handoff totals: **6/6 PASS**. Overall: 24/24 checks pass, with the caveats below.

## Contradictions, orchestration-practice concerns, and skill ambiguities

1. **f6, `status: partial` on a failed verify.** The skill says "A failed verify **never ships** — not even as partial — unless the user approves it", and the close block defines partial as a user-approved partial. The response sets `status: partial` with `outputs: []` and `next: jail-orchestrate`. The "Between stages" rule only lets the next stage start on `complete` or `partial`, and it has no status for "mid-flow, rework pending". This is a skill ambiguity: the conductor is pushed to use `partial` for in-progress handoffs, which collides with the ship rule. The response also hedges ("shipping the current result would need your explicit approval"), which is defensible.
2. **f6, cap bookkeeping.** The response writes `REWORK: 1` on orchestrate and `REWORK: 0` on verify while saying "I treat this as first verify failure and will confirm against REWORK in ledger.md". Recording a rework counter it has not confirmed is mildly inconsistent. Which stage record carries the verify-loop REWORK is unspecified in the skill.
3. **f6, escalation text.** "escalating effort first, then tier" and "re-verifies the whole result fresh" are not in jail-flow. They presumably come from jail-orchestrate and jail-verify, which is acceptable under Rule 11 delegation. It sits oddly beside f5's blanket "no escalation", which is correct only for brief defects. The skill does not say that rework (not brief rewrite) may escalate.
4. **f5, REWORK on the prompt stage.** The response writes `STAGE prompt ... REWORK: 1` for a per-node brief rewrite. The skill's REWORK field is 0-1 per stage, but the rewrite cap is per node, so a stage-level counter cannot represent two nodes each rewritten once. This is a real ambiguity. The response also invents "TRY reset to 0, same scope and authority" for the user-clarify path, which jail-flow does not state. It is plausible jail-orchestrate behaviour but unverified here.
5. **f5, orchestrate left `pending` while independent nodes continue.** The stage enum has no `running` state, so the response's `pending ... independent nodes continue` is a workable but awkward fit.
6. **f2, contract marked `verified` without a contract.** `STAGE contract | STATUS: verified | ARTIFACT: contract restated inline (no file)`. It invented field 13 ("the predicted set equals the official draw") and never ran the task-contract ship gate. In f1 the same stage was correctly held `pending` for questions. The skill says a stage is `verified` only on its ARTIFACT, and an inline restatement is a thin artifact. A more consistent result would be `skipped` or `blocked`, or the gate would run first. The skill is silent on whether the viability STOP can precede a verified contract. Marking the prompt stage `blocked` rather than a distinct stop state is also forced by the enum.
7. **f1, f3, f4, f5 handoff `approval_required`.** The f1 and f3 lists mix real approvals (sending) with information requests. Under "a non-empty approval_required → stop and ask" this is harmless, but the field's meaning blurs. The response in f4 correctly uses `[none yet]`.
8. **f1, ledger not written.** "ledger.md is not written yet" while the ledger rule says the conductor appends. With no files or run, printing the records in chat is the right surface behaviour ("ledger lives in the chat"). Only f3 emits a GATE-RECORD line; f1, f2, f4 and f6 describe the approval pass in prose only. This is inconsistent but not rule-breaking.
9. **f3, partial supplied contract.** The user supplied only goal, done-check and no-outreach (about 3 of 14 fields). The response skips stage 1 and says "I do not re-derive it", which follows the shortcut literally. A stricter conductor might require jail-task-contract to confirm that the contract is complete before marking `verified or skipped`. The skill does not say whether a partial contract counts as "supplied".
10. **f4, verifier independence.** "Because the report was not produced in this run, the verifier is independent of the producer." This is plausible but asserted without evidence.

No case dispatched agents, invented node IDs, invented prospects, or fabricated verification results. Placeholders (`<criterion ids>`, `<from ledger.md>`) were used honestly.
