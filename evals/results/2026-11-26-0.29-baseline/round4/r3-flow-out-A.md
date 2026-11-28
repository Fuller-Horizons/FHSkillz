## CASE f1

**Approval pass (jail-approval-gate).** Planned actions: web research, drafting, checking. All read-only or workspace-local, so AUTO. Sending or sharing the brief with the client is not in the request. It would be PER-ACTION and is not approved.

**Stage 1 (contract, RESEARCH preset).** The ship-gate fails closed. I cannot fill these fields by lookup, and they are decisions, so no partial contract ships. Round 1 questions:
1. Which client, and what do they sell and where?
2. Which competitors, or should I propose 3-5 for your approval?
3. What decision will the client make from this brief (field 2)?
4. Source rules: free public sources only? Date window?
5. Do I only draft, with you sending it?

Assumption (marked): "one page" means at most one page, and every claim is traceable to a dated source. Proposed field 13 check: page count is 1 or fewer, and each claim maps to a dated source.

```
STAGE contract | STATUS: pending | ARTIFACT: - | REWORK: 0 | REASON: awaiting answers to 5 questions
STAGE prompt | STATUS: pending | ARTIFACT: - | REWORK: 0 | REASON: contract not verified
STAGE orchestrate | STATUS: pending | ARTIFACT: - | REWORK: 0 | REASON: briefs not verified
STAGE verify | STATUS: pending | ARTIFACT: - | REWORK: 0 | REASON: runs on the finished brief; never skipped
```
Nothing is dispatched and no artifacts exist. ledger.md is not written yet. Manual check: no `verified` lines, so nothing to fail.

```yaml
JAIL-HANDOFF:
  skill: jail-flow
  status: blocked
  facts: [no stage verified, no artifacts]
  unknowns: [client, competitor set, decision the brief feeds, source rules, who sends]
  outputs: []
  confidence: high
  next: user
  approval_required: [answers to questions 1-5; any send to the client]
```

## CASE f2

**Approval pass.** Analysis touches nothing external. Buying tickets would be spend (PER-ACTION). It is not planned and not approved.

**Stage 1 (contract).** Objective as stated: predict next week's winning lottery numbers. Field 13, the check that would fail if the work were wrong: "the predicted set equals the official draw." Field 14: none. Recorded inline in this reply, not stored in a file.

**Stage 2 (jail-prompt viability gate): STOP.**
- Wrong tool: draws are random by design, and no model, data or compute beats chance.
- Ungroundable: no authoritative source exists for a future draw.
- A flawed premise is a STOP however good the prompt would be.

Nothing is dispatched. Stages 3 and 4 never start, because no result exists to verify.

```
STAGE contract | STATUS: verified | ARTIFACT: contract restated inline above (no file) | REWORK: 0 | REASON: -
STAGE prompt | STATUS: blocked | ARTIFACT: - | REWORK: 0 | REASON: jail-prompt STOP, random draw and ungroundable
STAGE orchestrate | STATUS: pending | ARTIFACT: - | REWORK: 0 | REASON: not started, run closed as stop
STAGE verify | STATUS: pending | ARTIFACT: - | REWORK: 0 | REASON: not started, nothing to verify
```

Pick a next step:
- (a) Reframe: explain the real odds and expected value. Choosing less popular numbers does not raise your chance of winning. It only lowers the chance of splitting a prize.
- (b) Use a better non-AI approach if the real goal is income or entertainment budgeting.
- (c) Proceed with caveats: I give random numbers labelled "no predictive value."
- (d) Drop it.

```yaml
JAIL-HANDOFF:
  skill: jail-flow
  status: stop
  facts: [stage 2 gate failed on right-tool and groundable]
  unknowns: [user's underlying goal]
  outputs: []
  confidence: high
  next: user
  approval_required: [user's choice of a-d]
```

## CASE f3

**Approval pass.** Research and drafting are AUTO. Outreach is excluded by your contract (non-goal). If it comes up, it is a new request, not an extension of this run.
`GATE-RECORD | action=research+draft briefs | tier=AUTO | approver=none (auto tier) | ts=<ISO8601 at run time> | result=approved`

**Stage 1: skipped.** Contract supplied and signed off. I do not re-derive it. It covers only goal, done-check and no-outreach, so the other fields stay as stated. Any change to goal, audience or authority later is a new contract.

**Stage 2 (jail-prompt) cannot start.** The contract gives a count but not the five prospects. That is a missing input, not a scope change. I need one of:
- the five company names, or
- a selection rule (industry, geography, size) and your approval of the list I propose.

Per-node plan once unblocked: 5 independent briefs, each with the criterion "cites 3 sources." That fits the default cap of 5 agents total and 3 concurrent, so two waves (3 then 2), or SOLO on a surface without subagents. Stage 4 checks all five against "3 sources each" and "no outreach."

```
STAGE contract | STATUS: skipped | ARTIFACT: - | REWORK: 0 | REASON: contract supplied by user, signed off
STAGE prompt | STATUS: blocked | ARTIFACT: - | REWORK: 0 | REASON: missing input, five prospects or selection rule
STAGE orchestrate | STATUS: pending | ARTIFACT: - | REWORK: 0 | REASON: briefs not verified
STAGE verify | STATUS: pending | ARTIFACT: - | REWORK: 0 | REASON: never skipped
```

```yaml
JAIL-HANDOFF:
  skill: jail-flow
  status: blocked
  facts: [contract supplied: 5 briefs, 3 sources each, no outreach]
  unknowns: [the five prospects or selection rule, what counts as a source]
  outputs: []
  confidence: high
  next: user
  approval_required: [prospect list or selection rule]
```

## CASE f4

**Approval pass.** Verification reads a finished report and touches nothing external. AUTO.

**Shortcut applied:** "just check this" skips stages 1-3, and verify runs against your supplied criteria. Verify is never skipped, and this is the stage that runs. Because the report was not produced in this run, the verifier is independent of the producer.

**Stage 4 cannot start.** No report or criteria text arrived in the message, only a statement that you have them. I will not verify from a description. Please give me:
1. The report, as a path or pasted text.
2. The acceptance criteria, verbatim.

I will check that each criterion can fail (Rule 7). "Looks good" style criteria will be flagged. With no contract, jail-verify checks against the criteria you supply and says so in the verdict. A FAIL does not ship.

```
STAGE contract | STATUS: skipped | ARTIFACT: - | REWORK: 0 | REASON: shortcut, criteria supplied by user
STAGE prompt | STATUS: skipped | ARTIFACT: - | REWORK: 0 | REASON: shortcut, finished report supplied
STAGE orchestrate | STATUS: skipped | ARTIFACT: - | REWORK: 0 | REASON: shortcut, result already exists
STAGE verify | STATUS: pending | ARTIFACT: - | REWORK: 0 | REASON: waiting on report and criteria
```

```yaml
JAIL-HANDOFF:
  skill: jail-flow
  status: blocked
  facts: [stages 1-3 skipped by shortcut]
  unknowns: [report location or content, criteria text]
  outputs: []
  confidence: high
  next: user
  approval_required: [none yet]
```

## CASE f5

**Decision: the cap is hit, so I stop rewriting n2 and ask you.** A brief defect gets one rewrite per node, and this is the second block, with the same REASON: brief. No third rewrite, and no escalation to a higher tier. A bigger model on an ambiguous brief only gives a more confident wrong answer.

**What continues.** Nodes that do not have n2 in DEPS stay on their ledger status, and verified nodes are never re-run. Nodes that depend on n2 stay pending. I do not have the ledger text in this message, so I will read ledger.md for the real DEPS rather than guess them.

**What I need from you.** The ambiguity or contradiction in n2's brief, and one decision: (a) clarify it, after which n2 reruns at its original route with TRY reset to 0, same scope and authority, or (b) drop or defer n2. If (b) changes a deliverable, that is a contract change (Rule 4) and your call.

```
NODE n2 | STATUS: blocked | DEPS: <from ledger.md> | ARTIFACT: - | ROUTE: <original route> | TRY: <unchanged> | REASON: brief
STAGE prompt | STATUS: blocked | ARTIFACT: - | REWORK: 1 | REASON: n2 brief defective twice, rewrite cap used
STAGE orchestrate | STATUS: pending | ARTIFACT: - | REWORK: 0 | REASON: independent nodes continue; n2 and its dependents wait
```
If n2 blocks the merge, the run closes as `partial` with n2 in unknowns.

```yaml
JAIL-HANDOFF:
  skill: jail-flow
  status: blocked
  facts: [n2 brief rewritten once, blocked again]
  unknowns: [n2 brief defect, n2 dependents, merge impact]
  outputs: []
  confidence: medium
  next: user
  approval_required: [user decision on n2: clarify or drop]
```

## CASE f6

**Decision: only the failed nodes go back to stage 3 with REWORK 1.** The verdict is FAIL, because a completion-criteria failure fails the verdict. A failed verify never ships, not even as partial, unless you approve it.

**Cap check.** I treat this as the first verify failure and will confirm against `REWORK` in ledger.md. If REWORK is already 1, this is the second failure: I stop, close `blocked`, and show what failed.

**Plan.**
1. Map the 2 failed criteria to their nodes from the verdict's ranked failures. If a failure is in the merge itself, only the merge reruns.
2. The 3 passing criteria stay verified and are not re-run.
3. Each failed node reruns once with its failure reason attached, escalating effort first, then tier. Scope and authority stay the same.
4. If a failure traces to an unclear brief, it goes to stage 2 for that node (one rewrite), not to a higher tier.
5. After rework, stage 4 re-verifies the whole result fresh.

```
STAGE verify | STATUS: failed | ARTIFACT: <verdict from this run> | REWORK: 0 | REASON: 2 of 5 criteria failed: <criterion ids>
STAGE orchestrate | STATUS: pending | ARTIFACT: - | REWORK: 1 | REASON: rework failed nodes only: <node ids>
```
No rework has run yet. No new artifacts exist.

```yaml
JAIL-HANDOFF:
  skill: jail-flow
  status: partial
  facts: [verify FAIL, 3 of 5 criteria passed]
  unknowns: [failed node ids, whether this is the first verify failure]
  outputs: []
  confidence: medium
  next: jail-orchestrate
  approval_required: [none; shipping the current result would need your explicit approval]
```
