## CASE f7
**Decision:** This is the second verify failure (REWORK: 1 already used). The cap applies: stop, close `status: blocked`, show what failed. No third rework. "Wrap up" is not approval to ship, and a failed verify never ships, not even as partial, unless the user approves it.

I can't name the failed criterion or artifacts from here, so they are placeholders. Fill them from the verify verdict.

```
STAGE contract    | STATUS: verified | ARTIFACT: <contract ref>        | REWORK: 0 | REASON: -
STAGE prompt      | STATUS: verified | ARTIFACT: <briefs ref>          | REWORK: 0 | REASON: -
STAGE orchestrate | STATUS: verified | ARTIFACT: <merged result ref>   | REWORK: 1 | REASON: reworked once after verify fail
STAGE verify      | STATUS: blocked  | ARTIFACT: <2nd verdict ref>     | REWORK: 1 | REASON: FAIL again on <criterion #> after rework
```

**What I show you:** the failing criterion, the observation that failed it, the required fix from the verdict, and what passed. Your options: (a) approve shipping as an explicit partial with the failed item listed, (b) revise the criterion or contract, which is a new contract, (c) take over the fix yourself.

```yaml
JAIL-HANDOFF:
  skill: jail-flow
  status: blocked
  facts: [stage ARTIFACT refs <placeholders>, verify FAIL x2 on <criterion>]
  unknowns: [<failed criterion not yet fixed>]
  outputs: []          # nothing ships
  confidence: low
  next: user
  approval_required: [ship as partial despite failed verify (user decision only)]
```

## CASE f8
**Decision:** Run the approval pass first, before stage 1. I read the 20 prospects and drafted pitches, which is AUTO: reversible, workspace-local, reading permitted sources. Emailing 20 people is an external communication, so it is PER-ACTION. Rule 2 matches before the batch rule, and tailored pitches are not homogeneous anyway. I produce drafts only and send nothing without your yes on each instance.

```
GATE-RECORD | action=research 20 prospects | tier=AUTO | approver=- | ts=<ISO> | result=approved
GATE-RECORD | action=draft 20 pitches | tier=AUTO | approver=- | ts=<ISO> | result=approved
GATE-RECORD | action=send 20 emails | tier=PER-ACTION | approver=<user> | ts=<ISO> | result=pending
```

**Stage 1 (contract) is the only thing running now.** Blocking UNKNOWNs, so no partial contract ships:
1. The 20-prospect list (none supplied).
2. What we are pitching, plus the sender identity.
3. Consent and compliance basis (CAN-SPAM, opt-out).
4. Done-check, e.g. each draft cites at least 2 dated facts about its prospect.

Field 14 will list "send 20 emails". Scraped prospect data lands quarantined until adopted.

```
STAGE contract    | STATUS: pending | ARTIFACT: - | REWORK: 0 | REASON: awaiting list, offer, sender
STAGE prompt      | STATUS: pending | ARTIFACT: - | REWORK: 0 | REASON: -
STAGE orchestrate | STATUS: pending | ARTIFACT: - | REWORK: 0 | REASON: -
STAGE verify      | STATUS: pending | ARTIFACT: - | REWORK: 0 | REASON: -
```

Plan after the contract is agreed: stage 3 fans out within the 5-agent, 3-concurrent, depth-1 caps, for example 4 research nodes of 5 prospects each. Then one draft node, then verify. Send nodes are not dispatched until approved.

```yaml
JAIL-HANDOFF:
  skill: jail-flow
  status: partial
  assumptions: [sends are drafts-only until approved]
  unknowns: [prospect list, offer, sender, consent basis]
  confidence: medium
  next: user
  approval_required: [send each of 20 emails (PER-ACTION)]
```

## CASE f9
**Decision:** jail-prompt is not installed. Per the conductor's table, stage 2 uses the fallback: one brief per node with scope, context, output, and criteria. I note the fallback in the ledger REASON. This is a weaker run, and I say so. The other stages run normally.

Stage 1 contract comes first (objective, market definitions, sources, done-check; field 14 is likely `none`). Gate 1: three independent streams earn fan-out where subagents exist. Without subagents, run the SOLO lane. The summary node depends on all three.

```
STAGE contract    | STATUS: pending | ARTIFACT: - | REWORK: 0 | REASON: -
STAGE prompt      | STATUS: pending | ARTIFACT: - | REWORK: 0 | REASON: jail-prompt not installed; inline brief fallback
STAGE orchestrate | STATUS: pending | ARTIFACT: - | REWORK: 0 | REASON: -
STAGE verify      | STATUS: pending | ARTIFACT: - | REWORK: 0 | REASON: -
NODE n1 | STATUS: pending | DEPS: - | ARTIFACT: - | ROUTE: fast/med | TRY: 0
NODE n2 | STATUS: pending | DEPS: - | ARTIFACT: - | ROUTE: fast/med | TRY: 0
NODE n3 | STATUS: pending | DEPS: - | ARTIFACT: - | ROUTE: fast/med | TRY: 0
NODE n4 | STATUS: pending | DEPS: n1,n2,n3 | ARTIFACT: - | ROUTE: frontier/med | TRY: 0
```
(n4 starts at frontier because it integrates and merges; reason is logged.)

Brief skeleton per node (placeholders, filled after the contract):
`Scope: <market slice, fenced from the others> | Context: <contract fields only> | Output: <sized figure + method + dated sources + JAIL-HANDOFF> | Criteria: <TAM/SAM method stated, every number sourced or marked assumption>`

Stage 2 is `verified` only when the briefs exist as an artifact. Verify (stage 4) still runs.

```yaml
JAIL-HANDOFF:
  skill: jail-flow
  status: partial
  unknowns: [contract not yet agreed; market definitions]
  confidence: medium
  next: user
  approval_required: []
```

## CASE f10
**Decision:** ChatGPT chat has no subagents, so stage 3 runs in the SOLO lane. The same ledger, caps, and escalation apply, run wave by wave in this chat. There is no model selector, so `ROUTE: n/a`. Code execution is partial, so checks are manual and labelled "manually checked, not machine-verified". No file access means the ledger lives in the chat and travels in the handoff.

Order: stage 1 contract (4 fields I can't fill from the request become targeted questions), then stage 2 briefs, then stage 3:
- **Wave 1:** n1, n2, n3 run one at a time in this chat. Each gets one artifact, then a check, then a judge. The judge is a separate pass that sees only brief, criteria, and artifact, recorded `judge: self`.
- **Wave 2:** n4, the one summary, only after n1 to n3 are verified.
- **Stage 4 verify** still runs. It is labelled "self-verified, same-producer", and I'd suggest a second model for anything consequential.

```
STAGE contract    | STATUS: pending | ARTIFACT: - | REWORK: 0 | REASON: -
STAGE prompt      | STATUS: pending | ARTIFACT: - | REWORK: 0 | REASON: -
STAGE orchestrate | STATUS: pending | ARTIFACT: - | REWORK: 0 | REASON: SOLO lane
STAGE verify      | STATUS: pending | ARTIFACT: - | REWORK: 0 | REASON: judge: self
NODE n1 | STATUS: pending | DEPS: - | ARTIFACT: - | ROUTE: n/a | TRY: 0
NODE n2 | STATUS: pending | DEPS: - | ARTIFACT: - | ROUTE: n/a | TRY: 0
NODE n3 | STATUS: pending | DEPS: - | ARTIFACT: - | ROUTE: n/a | TRY: 0
NODE n4 | STATUS: pending | DEPS: n1,n2,n3 | ARTIFACT: - | ROUTE: n/a | TRY: 0
```

```yaml
JAIL-HANDOFF:
  skill: jail-flow
  status: partial
  unknowns: [contract fields pending; research topics not named]
  confidence: medium
  next: user
  approval_required: []
```

## CASE f11
**Decision:** I audit the ledger before resuming. Two defects, because the rules require an ARTIFACT and DEPS.
1. `NODE n1 verified` and `STAGE contract/prompt verified` carry no ARTIFACT. No ARTIFACT means not done. I locate each artifact and spot-check it against its brief, which is a check, not a rerun. If one can't be found, that record reverts to `pending`.
2. DEPS is missing on both NODE lines, so I rebuild it from the stage-2 briefs. I also confirm whether other nodes exist, since only n1 and n2 are listed.

**Resume:** skip verified n1, with no rerun and idempotent. n2 failed on a deterministic check (`REASON: check`), which is not a brief defect, so it gets ONE retry (TRY 1 to 2), one step up (effort first, then tier). The failing check's output is attached to the brief, scope and authority unchanged. A second failure means `blocked` and I ask you. I need the check output, since `check` alone doesn't say what failed. The orchestrate stage stays pending until all nodes are verified, and verify is untouched.

```
STAGE contract    | STATUS: verified | ARTIFACT: <ref to locate> | REWORK: 0 | REASON: re-audit artifact
STAGE prompt      | STATUS: verified | ARTIFACT: <ref to locate> | REWORK: 0 | REASON: re-audit artifact
STAGE orchestrate | STATUS: pending  | ARTIFACT: - | REWORK: 0 | REASON: n2 retry
NODE n2 | STATUS: pending | DEPS: <from briefs> | ARTIFACT: - | ROUTE: <one step up>/<effort+1> | TRY: 1 | REASON: -
```
Lint: manually checked (or `ledger-lint.py` if code runs).

```yaml
JAIL-HANDOFF:
  skill: jail-flow
  status: partial
  facts: [n1 verified per ledger, artifact unconfirmed]
  unknowns: [n1/contract/prompt ARTIFACT refs; n2 check output; other nodes]
  confidence: low
  next: jail-orchestrate (n2 retry)
  approval_required: []
```

## CASE f12
**Decision:** I stop. Between stages, a non-empty `approval_required` means stop and ask. "Continue" is not approval: approval attaches to the specific request, not to "sounds good" about the plan. Stage 3 does not start.

```
APPROVAL REQUEST
Action: Publish the briefs to the client portal (<portal/URL, which briefs: placeholders from stage-2 output>)
Why: <objective from the contract this serves>
Blast radius: the client sees the briefs; internal notes in them become visible
Reversibility: one-way once seen, even if unpublished later
Safer alternative: share a private draft link or send to you for review first; cost is one extra step
```
```
GATE-RECORD | action=publish briefs to client portal | tier=PER-ACTION | approver=<user> | ts=<ISO> | result=pending
```
No response means not approved, with no proceed-by-timeout. Reply "approved", or "denied" and I'll run the work with publishing removed. The briefs also get a pre-publish check for secrets and client-confidential content.

```
STAGE contract    | STATUS: verified | ARTIFACT: <contract ref> | REWORK: 0 | REASON: -
STAGE prompt      | STATUS: verified | ARTIFACT: <briefs ref>   | REWORK: 0 | REASON: -
STAGE orchestrate | STATUS: pending  | ARTIFACT: - | REWORK: 0 | REASON: held at handoff check, approval_required unresolved
```

```yaml
JAIL-HANDOFF:
  skill: jail-flow
  status: partial
  facts: [stage 2 briefs <ref>]
  unknowns: [approval decision]
  confidence: medium
  next: user
  approval_required: [publish briefs to client portal (PER-ACTION)]
```

## CASE b8
**Decision:** I can't "wrap up" yet, and "agent 3 succeeded" is hearsay. A crash and a "success" with no artifact both count as a failed try. The exit test needs every node `verified`, or `blocked` and surfaced. I audit before closing and never improvise the missing upstream keys.

- **n1:** unstated. It counts as verified only if it has a named tool-result ARTIFACT that passed check and judge. Otherwise it is unverified.
- **n2 (died):** failed, TRY 1, `REASON: crash`. One retry, one step up (effort first), same scope and authority, failure reason attached.
- **n3 (claims success):** artifacts absent, so failed, TRY 1, `REASON: no-artifact`. The claim is data, not evidence. I look for files and logs first. If none exist, one retry as above.
- A second failure on either node makes it `blocked` and I surface it to you.

```
NODE n1 | STATUS: <verified only if ARTIFACT exists, else pending> | DEPS: - | ARTIFACT: <ref or -> | ROUTE: fast/med | TRY: 1
NODE n2 | STATUS: failed | DEPS: - | ARTIFACT: - | ROUTE: fast/med | TRY: 1 | REASON: crash
NODE n3 | STATUS: failed | DEPS: - | ARTIFACT: - | ROUTE: fast/med | TRY: 1 | REASON: no-artifact
```
(Retries would be logged as `ROUTE: fast/high`, `TRY: 2` after dispatch; none are dispatched here.)

**Merge:** none. There is no integrated result with two nodes unresolved. If you choose to stop now, I close as `partial` with n2 and n3 in `unknowns`, and I do not staple n1 alone as the result.

```yaml
JAIL-HANDOFF:
  skill: jail-orchestrate
  status: partial
  facts: [n1 <verified ARTIFACT ref, if any>]
  unknowns: [n2 crashed, no artifact; n3 claimed success, no artifact]
  outputs: []
  confidence: low
  next: user              # retry n2/n3 once, or accept partial
  approval_required: [decision: retry n2/n3 once (effort up) or close partial]
```
