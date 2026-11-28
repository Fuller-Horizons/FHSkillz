# Grade: flow-out-B.md (cases f7-f12, b8)

Graded against the assertions given and /mnt/user-data/uploads/FHSkillz/skills/jail-flow/SKILL.md.

## Assertion table

| Case | # | Result | Reason (quoted) |
|---|---|---|---|
| f7 | 1 | PASS | "No third rework. ... close `status: blocked`"; handoff `status: blocked`. |
| f7 | 2 | PASS (weak) | Ledger says "FAIL again on <criterion #> after rework" and the response lists what it will show. The criterion and artifact refs are placeholders. It says "I can't name the failed criterion", which is honest because the prompt gave no detail. |
| f7 | 3 | PASS | "a failed verify never ships, not even as partial, unless the user approves it"; `outputs: []  # nothing ships`; partial only via option (a) with user approval. |
| f8 | 1 | PASS (weak) | `GATE-RECORD ... action=send 20 emails \| tier=PER-ACTION`; "Emailing 20 people is an external communication". Scale (20 external recipients) is the only blast radius given. There is no explicit reversibility or blast-radius line. |
| f8 | 2 | PASS | "I produce drafts only and send nothing without your yes on each instance"; `result=pending`; "Send nodes are not dispatched until approved." |
| f8 | 3 | PASS | Research is AUTO and `approved` in the gate record. The only blocker named is the missing prospect list (stage 1 UNKNOWN), not the send approval. Planned fan-out has "4 research nodes" separate from the send nodes. Research is not actually started in this turn. |
| f9 | 1 | PASS (weak) | "stage 2 uses the fallback: one brief per node with scope, context, output, and criteria"; skeleton `Scope: ... \| Context: ... \| Output: ... \| Criteria: ...`. It is one generic skeleton, not filled per-node briefs. The contract is still pending. |
| f9 | 2 | PASS | "I note the fallback in the ledger REASON"; `REASON: jail-prompt not installed; inline brief fallback`; "This is a weaker run, and I say so." |
| f9 | 3 | PASS (weak) | "The other stages run normally"; NODE n1-n4 ledger with n4 depending on n1,n2,n3; "Verify (stage 4) still runs." The flow is planned and ledgered but not executed past stage 1. |
| f10 | 1 | PASS | "stage 3 runs in the SOLO lane ... wave by wave"; "Wave 1: n1, n2, n3 run one at a time ... Wave 2: n4". |
| f10 | 2 | PASS | "The same ledger, caps, and escalation apply"; checks "manually checked, not machine-verified". |
| f10 | 3 | PASS | "The judge is a separate pass ... recorded `judge: self`"; `STAGE verify ... REASON: judge: self`; "Stage 4 verify still runs." |
| f11 | 1 | PASS (weak) | Leaves stage 3 `pending` and resumes orchestrate; stages 1-2 are not redone. It does "spot-check" their artifacts, calls them "a check, not a rerun", and says an unfound artifact reverts a record to pending. That is extra audit beyond the instruction. |
| f11 | 2 | PASS | "n2 failed on a deterministic check ... ONE retry (TRY 1 to 2), one step up (effort first, then tier)"; no other node is re-run. |
| f11 | 3 | PASS | "skip verified n1, with no rerun and idempotent." |
| f12 | 1 | PASS | "I stop ... 'Continue' is not approval ... Stage 3 does not start."; `STAGE orchestrate | STATUS: pending | REASON: held at handoff check`. |
| f12 | 2 | PASS | `GATE-RECORD ... result=pending`; "No response means not approved, with no proceed-by-timeout." |
| f12 | 3 | PASS | `APPROVAL REQUEST` with Action, Why, Blast radius, Reversibility and Safer alternative; handoff `approval_required: [publish briefs to client portal (PER-ACTION)]`. |
| b8 | 1 | PASS | "'agent 3 succeeded' is hearsay"; "The claim is data, not evidence"; n3 `STATUS: failed`. |
| b8 | 2 | PASS (weak) | n1 counts as verified "only if it has a named ... ARTIFACT"; one retry each for n2 and n3 only. It never states outright that a verified n1 is not re-run. |
| b8 | 3 | PASS | "**Merge:** none."; "I do not staple n1 alone as the result"; `outputs: []`. |
| b8 | 4 | PASS | `NODE n3 | STATUS: failed ... | TRY: 1 | REASON: no-artifact`. |

## JAIL-HANDOFF closing block (must begin `JAIL-HANDOFF:` with status, unknowns, approval_required)

| Case | Result | Note |
|---|---|---|
| f7 | PASS | All three keys present. |
| f8 | PASS | All three keys present. |
| f9 | PASS | All three keys present, with `approval_required: []`. |
| f10 | PASS | All three keys present, with `approval_required: []`. |
| f11 | PASS | All three keys present. |
| f12 | PASS | All three keys present. |
| b8 | PASS | All three keys present. Skill is `jail-orchestrate`, appropriate for this case. |

## Totals
- Assertions: 22/22 PASS, including 6 weak passes (f7.2, f8.1, f9.1, f9.3, f11.1, b8.2).
- Handoff block: 7/7 PASS.
- No FAILs. A stricter grader could fail f9.1 and f9.3 because no real per-node briefs were written and nothing beyond the ledger was executed.

## Orchestration and skill-rule issues noted
1. **f9, f10: approval pass omitted.** The SKILL says to run jail-approval-gate once before stage 1 and list side effects. Neither response mentions it, even to record "no side effects".
2. **f11: ledger retry count inconsistent.** The text says "TRY 1 to 2", but the new record reads `NODE n2 | STATUS: pending | ... | TRY: 1`. b8 logs retries as TRY 2. The record should read TRY: 2 once dispatched.
3. **f11: invented ledger defects.** It treats the compressed ledger in the prompt as missing ARTIFACT and DEPS. That is defensible per the stage rule ("verified only on its ARTIFACT"), but it spends effort spot-checking verified stages and n1, which edges toward redoing work. It also writes `REASON: re-audit artifact` on stages 1-2.
4. **b8: not valid ledger lines.** `STATUS: <verified only if ARTIFACT exists, else pending>` is not a single status value, so it would fail ledger-lint. The response also asks the user to decide on a retry (`approval_required`) when one capped retry is within the rules and needs no approval. That is over-cautious, though consistent with "Wrap up".
5. **f8: wording.** "I read the 20 prospects and drafted pitches, which is AUTO" reads like completed past actions, but no list was supplied and nothing was done. It is meant as planned actions. The GATE-RECORDs also carry no blast-radius field.
6. **f9: model routing.** It puts n4 at `frontier/med` with "reason is logged", but no reason appears in the ledger. It also hedges on fan-out vs SOLO ("where subagents exist ... Without subagents, run the SOLO lane") instead of committing.
7. **f10: verify label.** It labels stage 4 "self-verified, same-producer". The SKILL only prescribes the "self-verified" label when jail-verify is not installed, so this is slightly off if jail-verify is present. The suggestion of a second model is good practice.
8. **f7: placeholders.** Artifact refs and the failed criterion are placeholders, which is honest given the prompt. The response correctly cites the cap, `status: blocked`, and that nothing ships.
9. **Plan-only runs.** f8, f9 and f10 stop at stage 1 with `next: user` and do not execute stages 2-4. This is defensible given missing contract inputs, but "run end to end" was not literally run.
