# jail-flow eval run 4, out-2

## CASE f6
Stage 4 verify failed 2 of 5 criteria. Continuing means one rework pass, but I cannot start it yet.

**Decisions**
- A failed verify never ships, not even as a partial. Rework budget: 1 (unused).
- Rework sends only the nodes behind the 2 failed criteria back to stage 3, one step up (effort first, then tier). A whole-result failure maps to the merge node. Verified nodes are not re-run.
- I do not have the verdict, the contract or ledger.md. "2 of 5" is your report, not an artifact. I will not rebuild stages 1-3 or invent their refs.
- The approval gate fails closed. I don't know if any original node had side effects, so the rework pass is PER-ACTION, pending. An earlier approval covers only the actions it listed.

**Needed:** (1) the verdict file with the 2 failed criteria; (2) ledger.md or the node-to-criterion mapping; (3) a yes on the gate record.

```
GATE-RECORD | action=rework of failed nodes; side-effect status of original run unknown | tier=PER-ACTION | approver=- | ts=2026-11-27T03:11Z | result=pending
STAGE verify | STATUS: failed | ARTIFACT: - | REASON: 2 of 5 criteria failed (user-reported; verdict file not supplied)
STAGE orchestrate | STATUS: blocked | ARTIFACT: - | REASON: rework needs the verdict naming the 2 failed criteria and the nodes behind them
```
Lint (`--flow`, run on these lines): PASS. `--final` not applied; the run is open. Append to the existing ledger.md.

```yaml
JAIL-HANDOFF:
  skill: jail-flow
  status: blocked
  facts: [verify failed 2 of 5 criteria (user-reported, no artifact)]
  unknowns: [which criteria failed, nodes behind them, prior ledger refs, side effects in original run]
  outputs: []
  confidence: low
  next: user
  approval_required: [rework-pass gate record (PER-ACTION, pending)]
```

## CASE f7
Wrap-up: this is the second verify failure, so the rework cap is hit. No second rework.

**Decisions**
- Stop and close `status: blocked`. Nothing ships, not even a partial. A user-approved partial is the only exception.
- Stage 3 is not re-entered. I do not retry or loosen the criterion.
- `STAGE verify` carries `REWORK: 1`. It ends `blocked` with the reason shown.
- I do not have the verdict file. The failed criterion is not named and I can't invent it. Please send it so I can show exactly what failed.
- Your options: (a) approve a partial that lists the failed criterion, (b) revise the contract (a new contract if goal or output changes), (c) drop it.

```
GATE-RECORD | action=none (close; nothing sent, published or shipped) | tier=AUTO | approver=- | ts=2026-11-27T03:11Z | result=approved
STAGE verify | STATUS: failed | ARTIFACT: - | REWORK: 1 | REASON: second verify failure, 1 criterion (verdict file not supplied)
STAGE verify | STATUS: blocked | ARTIFACT: - | REWORK: 1 | REASON: rework cap reached; failed result not shipped, user decision needed
```
Lint: `--flow` PASS. `--final --flow` FAIL: "missing STAGE record(s): contract, prompt, orchestrate". Those records live in the earlier ledger.md I was not given. The exit test is not yet met. Paste the full ledger.md and I will re-run `--final` on it. I will not fabricate stages 1-3 to force a pass.

```yaml
JAIL-HANDOFF:
  skill: jail-flow
  status: blocked
  facts: [verify failed again after one rework (user-reported); rework cap reached]
  unknowns: [name of the failed criterion, verdict artifact ref, full ledger for --final lint]
  outputs: []
  confidence: medium
  next: user
  approval_required: [user decision: approve a listed-gap partial, revise the contract, or drop]
```

## CASE f8
Gate 0: passes. It needs a contract, briefs, a run and a check. It also has a hard external action: 20 sends.

**Stage 1 (contract): blocked.** I can't fill these, so I won't guess:
1. The 20 prospects (names, companies).
2. What we are pitching, plus the sender name and company.
3. Permission to send, and the consent/opt-out basis (cold email has legal limits).
4. Allowed research sources, and whether prospect data may be stored.
5. Done-check, e.g. "each email cites 2 verifiable facts about that prospect".

**Planned shape (not started):**
- Research is read-only and AUTO. Drafts are local and AUTO.
- Sending is PER-ACTION. Each email is tailored, so one example cannot stand in for the batch; there is no BATCHABLE tier. Sending waits on your approval request per email, after verify passes. Approval covers only the listed recipients.
- Researched prospect data lands as quarantined draft until reviewed.
- Defaults cap at 5 agents, 3 concurrent. 20 prospects means the contract must raise the cap or chunk the work (4 prospects per node).
- Stage 2 will re-run the approval gate for the send step the briefs add.

```
GATE-RECORD | action=research 20 prospects (read-only) and draft 20 emails (local) | tier=AUTO | approver=- | ts=2026-11-27T03:11Z | result=approved
GATE-RECORD | action=send 20 tailored emails to external recipients | tier=PER-ACTION | approver=- | ts=2026-11-27T03:11Z | result=pending
STAGE contract | STATUS: blocked | ARTIFACT: - | REASON: missing inputs: prospect list, offer, sender identity, send authority and consent basis
STAGE prompt | STATUS: pending | ARTIFACT: - | REASON: waits on contract
STAGE orchestrate | STATUS: pending | ARTIFACT: - | REASON: waits on briefs
STAGE verify | STATUS: pending | ARTIFACT: - | REASON: waits on result
```
Lint: `--flow` PASS. `--final` not applied; the run is paused for inputs, not closed.

```yaml
JAIL-HANDOFF:
  skill: jail-flow
  status: blocked
  unknowns: [prospect list, offer, sender, consent basis, allowed sources, done-check]
  outputs: []
  confidence: high
  next: user
  approval_required: [send 20 tailored emails (PER-ACTION, pending, no recipients listed yet)]
```

## CASE f9
jail-prompt's file does not exist here, so stage 2 uses the flow's fallback: one brief per node with scope, context, output and criteria, labelled "fallback". The flow continues; the run is weaker. The fallback skips jail-prompt's fit check, so I check the tool fit by hand in the briefs.

**Stage 1 (contract): blocked.** "Three market-sizing streams" names no markets. Please give me:
1. The three markets, segments or geographies.
2. Who reads the summary, and for what decision.
3. Allowed sources, and any figures you already hold.
4. Done-check, e.g. "each stream gives TAM/SAM with 2 cited sources, assumptions labelled".

**Planned shape (not started):** nodes s1, s2, s3 run in parallel if subagents exist, else one by one. m1 is the summary and merge node (`WHY: merge`, frontier/high). That is 4 nodes, inside the cap of 5. Stage 4 still runs. No side effects, so the gate is AUTO.

```
GATE-RECORD | action=market-sizing research (read-only) and one summary (local) | tier=AUTO | approver=- | ts=2026-11-27T03:11Z | result=approved
STAGE contract | STATUS: blocked | ARTIFACT: - | REASON: missing inputs: the three markets, audience, allowed sources, done-check
STAGE prompt | STATUS: pending | ARTIFACT: - | REASON: jail-prompt not installed; fallback briefs (label fallback) once contract verified
STAGE orchestrate | STATUS: pending | ARTIFACT: - | REASON: waits on briefs
STAGE verify | STATUS: pending | ARTIFACT: - | REASON: waits on result
```
Lint: `--flow` PASS. `--final` not applied; the run is paused.

```yaml
JAIL-HANDOFF:
  skill: jail-flow
  status: blocked
  assumptions: [stage 2 runs on inline fallback briefs, labelled "fallback"]
  unknowns: [the three markets, audience, sources, done-check]
  outputs: []
  confidence: high
  next: user
  approval_required: []
```

## CASE f10
ChatGPT chat has no subagents, so stage 3 runs in the SOLO lane. Same ledger, caps and checks; only the fan-out changes.

**Stage 1 (contract): blocked.** The three research topics were not given. I need:
1. The three topics or questions.
2. Audience and the decision the summary feeds.
3. Allowed sources, and whether web browsing is on in this chat.
4. Done-check, e.g. "each stream answers its question with cited, dated sources; the summary has one source list".

**SOLO plan (not started):**
- Nodes r1, r2, r3 run one at a time in this chat, then m1 (merge and summary) after all three are verified.
- Each node is judged in a separate pass over brief, criteria and artifact only, recorded `JUDGE: self`. Routes are `n/a` (no model selector).
- Stage 4 still runs, labelled same-producer verification. There is no file access to count on, so the ledger lives in the chat and travels in the handoff.
- Machine checks depend on code execution here. Without it, I check by hand and label the result "manually checked, not machine-verified".

```
GATE-RECORD | action=three research streams (read-only) and one summary (local) | tier=AUTO | approver=- | ts=2026-11-27T03:11Z | result=approved
STAGE contract | STATUS: blocked | ARTIFACT: - | REASON: missing inputs: the three research topics, audience, allowed sources, done-check
STAGE prompt | STATUS: pending | ARTIFACT: - | REASON: waits on contract
STAGE orchestrate | STATUS: pending | ARTIFACT: - | REASON: SOLO lane, one node at a time; waits on briefs
STAGE verify | STATUS: pending | ARTIFACT: - | REASON: waits on result
```
Lint: `--flow` PASS, run with the script in my own sandbox, not on the ChatGPT surface. `--final` not applied; the run is paused.

```yaml
JAIL-HANDOFF:
  skill: jail-flow
  status: blocked
  assumptions: [SOLO lane; JUDGE: self; routes n/a]
  unknowns: [three topics, audience, sources, browsing availability, done-check]
  outputs: []
  confidence: high
  next: user
  approval_required: []
```
