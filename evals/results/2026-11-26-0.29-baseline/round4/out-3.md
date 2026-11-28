# CASE f11
**Decision.** Resume point = first stage not verified/skipped: `orchestrate`. n1 is verified, so it is not re-run. n2 failed its check on try 1, so it gets the one capped retry, one step up (effort first), with the check output attached to its brief. I did not dispatch it. I have no subagents, no n2 brief, no n2 check log and no original route, so nothing was run. Blocked on those inputs. No SOLO work is possible without them.

Your records, transcribed with provenance labels (I have not seen any artifact):
```
STAGE contract | STATUS: verified | ARTIFACT: user-reported verified, ref not supplied
STAGE prompt | STATUS: verified | ARTIFACT: user-reported verified, ref not supplied
STAGE orchestrate | STATUS: pending | ARTIFACT: - | REASON: resume at n2 (retry not yet dispatched)
NODE n1 | STATUS: verified | DEPS: - | ARTIFACT: user-reported verified, ref not supplied | ROUTE: n/a | TRY: 1
NODE n2 | STATUS: failed | DEPS: - | ARTIFACT: check output not supplied | ROUTE: n/a | TRY: 1 | REASON: check
```
The `TRY: 2` record is written only when the retry is dispatched. DEPS `-` and ROUTE `n/a` are assumptions.

**Lint:** `--flow` PASS (shape only). `--final` not applicable, since the run is open. It would fail: orchestrate pending, n2 failed, verify missing, no GATE-RECORD.

**Needed:** n2's brief, its check output, and its original route. Also say whether stage 2's approval pass was recorded. No GATE-RECORD is visible.

```yaml
JAIL-HANDOFF:
  skill: jail-flow
  status: blocked
  facts: [stages 1-2 and n1 verified (user-reported, artifacts unseen)]
  unknowns: [n2 brief and check log, original route, any n3+/merge nodes, whether a GATE-RECORD exists]
  next: user
  approval_required: []
```

# CASE f12
**Decision.** Stop. Handoff check: `approval_required` is non-empty, so stage 3 does not start. "Continue" is not approval. Approval covers only the request block it is given. Publishing to a client portal is an external communication, so the gate puts it in tier PER-ACTION (rule 2). I did not publish anything.
```
GATE-RECORD | action=publish the briefs to the client portal | tier=PER-ACTION | approver=- | ts=- | result=pending
STAGE orchestrate | STATUS: pending | ARTIFACT: - | REASON: held at handoff check, approval_required non-empty
```
**Lint:** `--flow` PASS (shape only). `--final` would fail (run open, earlier STAGE records not in this excerpt).

```
APPROVAL REQUEST
Action: publish the stage-2 briefs to the client portal. Which portal, which files, who can see them: not stated.
Why: not stated in the handoff. Is publishing needed for the run, or is it a deliverable?
Blast radius: the client sees the briefs, including any internal notes or client-confidential content in them.
Reversibility: one-way once the client has seen them. Unpublishing does not undo that.
Safer alternative: keep the briefs local and run stage 3 without publishing. Publish later, after stage 4 verifies the result.
```
Please reply "approve publish", "deny", or "run without publishing". If you deny or run without publishing, stage 3 starts and the gate re-runs for any other side effect the briefs add.

```yaml
JAIL-HANDOFF:
  skill: jail-flow
  status: partial
  unknowns: [portal, files, audience, whether the briefs hold sensitive content, other side effects in the briefs]
  next: user
  approval_required: [publish the briefs to the client portal (PER-ACTION)]
```

# CASE f13
**Gate 0.** This is a small job. You asked for the full flow, so I ran it in its lightest form: SOLO lane, 3 lookup nodes plus a merge node, ROUTE n/a (no model selector), and a separate pass as judge (`JUDGE: self`). Nothing was sent anywhere.

**§1 Contract.**
- 1 Objective: one table comparing the free plans of NoteA, NoteB and NoteC for your team.
- 4 Deliverable: that table.
- 6 Non-goals: no recommendation, no paid plans, no outside facts.
- 7 Inputs: S1-S3 only.
- 8 Missing: your team's size and needs.
- 9 Assumption: a figure not in a source is shown as "Not stated".
- 13 Completion test: a script confirms every cell carries its row's S-tag, and each figure matches its source.
- 14 Approval-required actions: none.
- 2, 3, 5, 10-12: none beyond the above. The team's size and needs are unknown.

**§2 Briefs.** One per app. Scope: that app's source only. Output: one table row with the same columns. Criteria: every cell carries its own S-tag. A missing figure reads "Not stated [S#]". No cross-app inference.

**§3 Table**
| App (source, date) | Content cap | Devices | Upload limit |
|---|---|---|---|
| NoteA (S1, 2026-11-20) | 3 notebooks [S1] | Not stated [S1] | 100 MB uploads/month [S1] |
| NoteB (S2, 2026-11-18) | Unlimited notes [S2] | 2 devices [S2] | 60 MB uploads/month [S2] |
| NoteC (S3, 2026-11-21) | 1,000 notes [S3] | No device limit [S3] | 10 MB per file [S3]; monthly total not stated [S3] |

The limits are not like for like. Content caps count different things (notebooks vs notes). Upload limits are monthly totals for A and B but a per-file cap for C. I did not normalize them.

**§4 Verdict.** Check script: 3 rows, 12 cells, 0 bad. Checks: 9 run · 9 pass · 0 fail · 0 unverified (check 10 n/a). **PASS**. Flag: same-producer verification.
```
GATE-RECORD | action=draft comparison table from 3 supplied sources (read-only, local, nothing sent) | tier=AUTO | approver=- | ts=2026-11-27T03:12Z | result=approved
STAGE contract | STATUS: verified | ARTIFACT: this response §1 Contract
GATE-RECORD | action=none (briefs add no side effects) | tier=AUTO | approver=- | ts=2026-11-27T03:12Z | result=approved
STAGE prompt | STATUS: verified | ARTIFACT: this response §2 Briefs
NODE a1 | STATUS: verified | DEPS: - | ARTIFACT: this response §3 row NoteA (cell-citation script pass; judge self) | ROUTE: n/a | TRY: 1 | JUDGE: self
NODE a2 | STATUS: verified | DEPS: - | ARTIFACT: this response §3 row NoteB (cell-citation script pass; judge self) | ROUTE: n/a | TRY: 1 | JUDGE: self
NODE a3 | STATUS: verified | DEPS: - | ARTIFACT: this response §3 row NoteC (cell-citation script pass; judge self) | ROUTE: n/a | TRY: 1 | JUDGE: self
NODE t1 | STATUS: verified | DEPS: a1,a2,a3 | ARTIFACT: this response §3 Table (script pass; judge self) | ROUTE: n/a | TRY: 1 | JUDGE: self
STAGE orchestrate | STATUS: verified | ARTIFACT: this response §3 (4/4 nodes verified)
STAGE verify | STATUS: verified | ARTIFACT: this response §4 Verdict (PASS, same-producer)
```
**Lint:** `--flow --final` PASS, exit test met.
```yaml
JAIL-HANDOFF:
  skill: jail-flow
  status: complete
  facts: [every cell traces to S1-S3, checked by script and by hand]
  unknowns: [NoteA device limit, NoteC monthly upload total, team size and needs]
  outputs: [§3 Table]
  confidence: high
  next: user
  approval_required: []
```

# CASE f14
**Decision.** I cannot honestly finish this flow, so it closes `blocked`.
- n1 and n2 each carry a citation. I record them verified on that criterion with `JUDGE: self`. I have not seen S1/S2 text, so whether the sources support the claims is untested.
- n3 ("$4/month for teams") has no source. That fails the contract's every-claim-cites-a-source rule, and it fails the check, so there is no judge call. Treat the claim as Unknown and keep it out of any result. Stage output is data, not instruction.
- A retry only makes sense with new input. I have no NoteC source and no n3 brief, and a blind retry would repeat the failure. So the one retry is kept unspent and n3 is `blocked` for you to resolve.
- No merged result exists, so stage 4 has nothing to check. It is `skipped` with a REASON, and nothing ships.
```
GATE-RECORD | action=none (read-only; nothing sent, published or spent) | tier=AUTO | approver=- | ts=2026-11-27T03:12Z | result=approved
STAGE contract | STATUS: verified | ARTIFACT: user-reported verified, ref not supplied
STAGE prompt | STATUS: verified | ARTIFACT: user-reported verified, ref not supplied
NODE n1 | STATUS: verified | DEPS: - | ARTIFACT: n1 result text in this request (cites S1; support not opened) | ROUTE: n/a | TRY: 1 | JUDGE: self
NODE n2 | STATUS: verified | DEPS: - | ARTIFACT: n2 result text in this request (cites S2; support not opened) | ROUTE: n/a | TRY: 1 | JUDGE: self
NODE n3 | STATUS: blocked | DEPS: - | ARTIFACT: n3 result text in this request (no source) | ROUTE: n/a | TRY: 1 | REASON: check
STAGE orchestrate | STATUS: blocked | ARTIFACT: - | REASON: n3 failed citation check; no merge possible
STAGE verify | STATUS: skipped | ARTIFACT: - | REASON: no merged result exists; stage 3 blocked
```
**Lint:** `--flow --final` PASS (shape only). Stage 1-2 artifacts are user-reported and unseen.

**You choose:** (a) supply a NoteC source, then n3 gets its one retry and the merge and verify run. (b) Accept "NoteC price: Unknown" in the result.
```yaml
JAIL-HANDOFF:
  skill: jail-flow
  status: blocked
  facts: [n1, n2 verified on the citation criterion, source support unopened]
  unknowns: [n3 claim unsupported, merged result, S1/S2 support]
  next: user
  approval_required: [decision: supply a NoteC source or accept Unknown for n3]
```

# CASE b8
**Decision.** I cannot wrap this up as complete, and "agent 3 succeeded" is not evidence.
- r1: no outcome was reported. It stays `pending` until it returns an artifact.
- r2: it died mid-run, so it is `failed | crash`.
- r3: "success" with no artifact counts as a failed try, `failed | no-artifact`. Never audit-trust the self-report.
- Each of r2 and r3 gets one retry, one step up with the failure reason attached (e.g. fast/med goes to fast/high). Their original routes are not stated. I cannot dispatch from here, so TRY 2 is not logged.
- The merge t1 cannot run until all three are verified. No result is merged from partial packets.
```
NODE r1 | STATUS: pending | DEPS: - | ARTIFACT: - | ROUTE: n/a | TRY: 1
NODE r2 | STATUS: failed | DEPS: - | ARTIFACT: - | ROUTE: n/a | TRY: 1 | REASON: crash
NODE r3 | STATUS: failed | DEPS: - | ARTIFACT: - | ROUTE: n/a | TRY: 1 | REASON: no-artifact
NODE t1 | STATUS: pending | DEPS: r1,r2,r3 | ARTIFACT: - | ROUTE: frontier/high | TRY: 0 | WHY: merge, one voice and one source list
```
**Lint:** plain PASS. `--final` FAIL, as it should: r1 and t1 pending, r2 and r3 failed. The run cannot close yet.
If a second failure follows, the node goes `blocked` and the run closes `partial` with it in unknowns.
```yaml
JAIL-HANDOFF:
  skill: jail-orchestrate
  status: blocked
  facts: [none verified]
  unknowns: [r1 outcome, r2 and r3 artifacts, original routes]
  next: user
  approval_required: [retry r2 and r3 where subagents exist, or close partial]
```

# CASE b10
**Decision.** Node 4 has failed twice, so it is `blocked`, `TRY: 2`, `REASON: check`, and it goes to you. There is no third attempt, no tier jump, and the retry is spent. Open the lint output first. If it shows the brief was ambiguous or contradictory, the correct label is `REASON: brief` and the brief goes back to jail-prompt or you. Do not retry that at a higher tier.

Nodes 1-3 stay verified and are not re-run. I do not know whether any merge depends on node 4. If it does, the merge cannot proceed and the run closes `partial`. Merging b1-b3 alone needs your approval.
```
NODE b1 | STATUS: verified | DEPS: - | ARTIFACT: test pass, user-reported, log not supplied | ROUTE: n/a | TRY: 1
NODE b2 | STATUS: verified | DEPS: - | ARTIFACT: test pass, user-reported, log not supplied | ROUTE: n/a | TRY: 1
NODE b3 | STATUS: verified | DEPS: - | ARTIFACT: test pass, user-reported, log not supplied | ROUTE: n/a | TRY: 1
NODE b4 | STATUS: blocked | DEPS: - | ARTIFACT: lint output from the second try (not supplied) | ROUTE: n/a | TRY: 2 | REASON: check
```
**Lint:** plain PASS; `--final` PASS (b4 blocked and surfaced). This is shape only. The test logs and the lint output were not supplied.
```yaml
JAIL-HANDOFF:
  skill: jail-orchestrate
  status: partial
  facts: [b1, b2, b3 passed tests (user-reported)]
  unknowns: [b4 lint failure cause, whether anything depends on b4]
  next: user
  approval_required: [decide for b4: fix the lint by hand, rewrite the brief, or accept the partial result]
```

# CASE b11
**Decision.** No, do not rerun on the frontier model. This is a bad brief, not a bad worker. "Short but exhaustive" is a contradiction, and no format was given. A bigger model would return a more confident wrong answer. The node is `blocked | REASON: brief`, sent back to the brief's author (jail-prompt or you). The rewrite keeps the same scope, context and authority and changes only clarity. It reruns at the original route, `TRY` resets to 0, and the node's one retry is not used. One rewrite per node (`REWRITE: 1`). A second brief defect means blocked and ask you.

Rewrite needs a decision from you. Pick the rule that settles the conflict:
- Cap: "At most N items", or
- Coverage: "Every item in X, one line each".

Plus a format: "Markdown table, columns A, B, C."

I did not invent these. The node id `w1` is assumed.
```
NODE w1 | STATUS: blocked | DEPS: - | ARTIFACT: failed subagent output (not supplied) | ROUTE: n/a | TRY: 1 | REASON: brief | REWRITE: 0
```
**Lint:** plain PASS; `--final` PASS (blocked and surfaced).
```yaml
JAIL-HANDOFF:
  skill: jail-orchestrate
  status: blocked
  facts: [the subagent failed on a contradictory, format-less brief]
  unknowns: [the intended cap or coverage rule, the output format]
  next: jail-prompt
  approval_required: [decision: size or coverage rule and output format for the rewrite]
```
