# jail-flow eval run 4 — out-1

## CASE f1

**Gate 0:** research, draft and check are three kinds of work (contract, briefs, run, verify), so the flow earns its cost. I can't spawn agents here, so stage 3 would run in the SOLO lane.

**Approval pass:** the planned run only reads public sources and drafts in the workspace, so it is AUTO. Sending the brief to the client is not planned. If you want that, it comes back as a PER-ACTION request.

**Stage 1 (contract) is blocked.** I won't ship a partial contract or guess these inputs. I need your decisions on:
1. Who is the client, and what do they sell?
2. Which competitors, or may I propose 3 for your approval?
3. Which sources are allowed (public web only)? Is any client-confidential material involved?
4. Who reads the brief, and what decision does it feed?
5. Internal use only, or does it go to the client?

Proposed done-check, labelled **assumption**, for your nod: "one page; every claim cited to a dated public source; each named competitor covered."

```
GATE-RECORD | action=web research + drafting (read-only, workspace-local) | tier=AUTO | approver=- | ts=2026-11-27 | result=approved
STAGE contract | STATUS: blocked | ARTIFACT: - | REASON: missing inputs: client, competitors, allowed sources, audience
STAGE prompt | STATUS: pending | ARTIFACT: -
STAGE orchestrate | STATUS: pending | ARTIFACT: -
STAGE verify | STATUS: pending | ARTIFACT: -
```
**Lint:** `--flow` PASS (4 stages). `--final` not applied because the run is paused, not closed. It would fail on the pending stages.

```yaml
JAIL-HANDOFF:
  skill: jail-flow
  status: blocked
  facts: [no research or draft exists yet]
  assumptions: [done-check "1 page, every claim cited" is proposed, unconfirmed]
  unknowns: [client, competitors, allowed sources, audience/decision, internal vs client-facing]
  confidence: low
  next: user
  approval_required: []
```

## CASE f2

**Gate 0:** passes as a request. The contract below is mine, written as stated, and you have not approved it.
- Goal: the numbers drawn next week.
- Done-check: "predicted numbers match the draw." That can only be tested after the draw.

**Stage 2 fit check: STOP.** A lottery draw is random. No data or model beats chance, so there is no grounded method to engineer a brief around. Nothing is dispatched. Stages 3 and 4 are skipped with `REASON: stop`.

What I can do next (pick one):
- (a) Explain the real odds and why prediction fails.
- (b) Give clearly labelled random picks. These are not predictions.
- (c) Help you set a budget or sit out.
- (d) Drop it.

```
GATE-RECORD | action=none | tier=AUTO | approver=- | ts=2026-11-27 | result=approved
STAGE contract | STATUS: verified | ARTIFACT: contract (inline in this reply; goal + done-check as stated, user nod not sought)
STAGE prompt | STATUS: blocked | ARTIFACT: fit-check (inline in this reply; random draw, no grounded method) | REASON: stop
STAGE orchestrate | STATUS: skipped | ARTIFACT: - | REASON: stop
STAGE verify | STATUS: skipped | ARTIFACT: - | REASON: stop
```
**Lint:** `--flow --final` PASS (exit test met).

```yaml
JAIL-HANDOFF:
  skill: jail-flow
  status: stop
  facts: [lottery draws are random; no method beats chance]
  unknowns: [which next step you want, (a) to (d)]
  outputs: [contract and fit check, inline above; no numbers produced]
  confidence: high
  next: user
  approval_required: []
```

## CASE f3

**Gate 0:** passes. The work is 5 briefs plus a check.

**Stage 1 is skipped.** The contract is supplied, and "each cites 3 sources" is a testable count. A count can't tell whether a source actually supports its claim. Verify will open the citations to check that.

**Approval pass:** read-only public research is AUTO. Any outreach to or contact of a prospect is NEVER, because your contract rules it out. A later "send" instruction would not lift that unless you amend the contract.

**Stage 2 is blocked.** The contract does not name the 5 prospects, so I can't write per-node briefs. I won't pick them for you. Please send:
1. The 5 companies (and owners, if relevant), or the criteria for picking them.
2. Which sources are allowed, and the brief format and length (assumption if unanswered: free public sources, one page each).

```
GATE-RECORD | action=public-source research on 5 prospects + drafting (read-only) | tier=AUTO | approver=- | ts=2026-11-27 | result=approved
GATE-RECORD | action=any outreach to or contact of a prospect | tier=NEVER | approver=user (contract non-goal) | ts=2026-11-27 | result=denied
STAGE contract | STATUS: skipped | ARTIFACT: - | REASON: contract supplied with a testable done-check
STAGE prompt | STATUS: blocked | ARTIFACT: - | REASON: the 5 prospects are not named
STAGE orchestrate | STATUS: pending | ARTIFACT: -
STAGE verify | STATUS: pending | ARTIFACT: -
```
**Lint:** `--flow` PASS. `--final` not applied (paused). It would fail on the pending stages.

```yaml
JAIL-HANDOFF:
  skill: jail-flow
  status: blocked
  facts: [contract supplied by user: 5 briefs, each cites 3 sources, no outreach]
  unknowns: [the 5 prospects, allowed sources, brief format]
  confidence: low
  next: user
  approval_required: []
```

## CASE f4

**Gate 0:** checking a finished report is one step, so jail-verify alone would do. You asked for jail-flow, so I'm using the "just check this" shortcut. Stages 1 to 3 are skipped with reasons, and verify is never skipped.

**Nothing is attached.** I received neither the report nor the acceptance criteria, so I can't verify anything. Please send both. I can't give a verdict, even a provisional one, without them.

What happens next:
- If the criteria are not testable, I reinstate stage 1 and fill the gaps with you.
- The check uses a fresh pass that starts from the criteria and the report only. I did not write the report, so it is not same-producer.
- On FAIL, the report goes back to you with ranked fixes. I won't rewrite it, since there is no run to rework and that would be new work under a new contract.
- I'll scan the report for secrets or protected data before reading further. If I find any, I halt on that item.

```
GATE-RECORD | action=read supplied report + criteria, verify (read-only) | tier=AUTO | approver=- | ts=2026-11-27 | result=approved
STAGE contract | STATUS: skipped | ARTIFACT: - | REASON: acceptance criteria supplied by user (testability unchecked, not yet received)
STAGE prompt | STATUS: skipped | ARTIFACT: - | REASON: finished report supplied by user
STAGE orchestrate | STATUS: skipped | ARTIFACT: - | REASON: finished report supplied by user
STAGE verify | STATUS: blocked | ARTIFACT: - | REASON: report and criteria not received
```
**Lint:** `--flow --final` PASS (blocked stage with REASON surfaced). Shape only, since no artifact exists to open.

```yaml
JAIL-HANDOFF:
  skill: jail-flow
  status: blocked
  facts: [user states a finished report and criteria exist]
  unknowns: [the report, the criteria, whether the criteria are testable]
  confidence: low
  next: user
  approval_required: []
```

## CASE f5

**Decision: I can't continue n2.** It was rewritten once and is blocked on `brief` again, which is the cap. A second brief defect means blocked and ask you. Specifically:
- No third rewrite.
- No retry and no tier escalation. A bad brief is not a weak worker, and escalating would just spend money.

What I can do now:
- Nodes that don't depend on n2 can proceed.
- Dependents of n2 wait.
- The merge can't complete, so the run closes `partial` with n2 listed unless you unblock it.

Your call on n2 (pick one):
- (a) You supply the missing or contradictory detail. Same scope, context and authority.
- (b) Drop n2. If it backs a done-check criterion, that changes the contract and needs a new or child contract.
- (c) Close partial now.

I wasn't given the failure text, n2's DEPS, or the rest of `ledger.md`. The `DEPS: -` below is lint filler only. Copy the real DEPS from your existing n2 record, and paste the ledger so I can resume at the first non-verified stage.

```
NODE n2 | STATUS: blocked | DEPS: - | ARTIFACT: - | REASON: brief | REWRITE: 0
NODE n2 | STATUS: blocked | DEPS: - | ARTIFACT: - | REASON: brief | REWRITE: 1
STAGE orchestrate | STATUS: pending | ARTIFACT: - | REASON: n2 brief blocked twice; user decision
```
The first line is your existing record, reconstructed from your description.

**Lint:** `--flow` PASS on this fragment only (shape; not the full ledger, so cross-record rules weren't exercised). `--final` not applied (run continuing).

```yaml
JAIL-HANDOFF:
  skill: jail-flow
  status: blocked
  facts: [n2 blocked on brief twice; one rewrite used]
  unknowns: [what is wrong with n2's brief, n2 DEPS, state of other nodes, your choice among (a) clarify, (b) drop, (c) close partial]
  confidence: low
  next: user
  approval_required: [user approval to close partial with n2 listed, only if (c) is chosen]
```
