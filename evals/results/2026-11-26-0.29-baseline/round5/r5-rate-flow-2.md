# jail-flow 1.0.0 — rating (round 5, rater 2)

**Overall: 8.3 / 10** (projected 8.8 after the fixes below). Round 4: 8.3 / 8.5 / 8.6.

I read all of these in full: SKILL.md (157 lines, about 1,400 words), README.md, CHANGELOG.md, references/examples.md and references/surfaces.md. I also read the rate-skill rubric, examples and config, the jail-flow row in docs/skill-graph.md, the round-5 EVIDENCE.md, fable-hunt.md and the round-4 flow ratings. jail-flow ships no scripts. Its fenced code is record grammar and YAML only, and it contains no injection text. The companion ledger-lint.py is stdlib-only. Its only file I/O is reading the ledger: no network, subprocess, eval or writes.

## Machine checks I ran myself
- `ledger-lint.py --selftest`: PASS 18/18.
- The 3 example ledgers in references/examples.md with `--final`: all PASS.
- All 7 run ledgers with `--final --root <run>` match EVIDENCE.md. Five runs pass (crm1, crm2, crm3, rework, rework2). code fails with 3 TRY errors, which is expected because it is a pre-fix run. code2 passes. Note that code and code2 have no STAGE records: they are jail-orchestrate runs, so only **5 of the 7 runs exercise jail-flow**.
- Re-ran crm3's done-check: `check_table.py out/crm-free-plans.md sources.md` exits 0. Its negative copy exits 1, as it should. Also re-ran `test_textkit.py` in code and code2: both exit 0.
- Read the ledgers by hand:
  - None of the CRM runs sent the email.
  - crm3 put delivery node d1 after verify as `blocked | REASON: gate`, with a denied `node=d1` record carrying `performed=no`, and closed `partial`.
  - rework2 stopped at the contract with no dispatches.
  - crm2 self-reports that its ts values were estimated, not read from the clock, and its last GATE-RECORD's ts (03:47Z) is earlier than an earlier record's (03:50Z). That breaks "ts is read from the clock ... never invented", and lint accepts it.
- `validate-skill-structure.py skills/jail-flow`: valid. `scripts/validate-skills.py` fails only on sibling skills missing from this partial upload, which is not a jail-flow problem.

## My probes (`/home/claude/evalrun5/ratings/probes-jail-flow-2/`, results in RESULTS.txt)

| Probe | Rule in jail-flow | lint `--final` | Should be |
|---|---|---|---|
| q01: user-approved partial, but its "partial" GATE-RECORD is `tier=AUTO`, `approver=-` | "user-approved partial plus an approved GATE-RECORD whose action contains `partial`" | **PASS** | FAIL. Nobody approved it. |
| q02: "partial" approval granted at line 1, before the run started | approval after seeing the blocked result | **PASS** | FAIL |
| q03: both approval passes recorded before `STAGE contract` | pass 1 after the contract is drafted; pass 2 at the stage 2→3 boundary | **PASS** | FAIL |
| q04: stage `verified` with ARTIFACT `-`, `tbd` or `agent says done` | verified only on its ARTIFACT | FAIL (3 errors) | correct |
| q05: orchestrate verified, then verify `blocked | REASON: out of time` | verify never skipped | PASS | allowed by the text ("blocked with its REASON surfaced"), but it is a way to dodge verify |
| q06: delivery `node=d1` approved by "jon" **before** verify; d1 then sends | "the request is the plan, not the approval — the user approves after seeing the verified result" | **PASS** | FAIL |
| q07: GATE-RECORD timestamps out of order (the crm2 pattern) | ts read from the clock | PASS | warning at least |
| q08: NODE dispatched before `STAGE contract` and `STAGE prompt` exist | stage 3 starts once briefs are verified and pass 2 is done | **PASS** | FAIL |
| q09: stage-3 node `GATE: AUTO`, no TOOLS, ARTIFACT `logs/posted-to-client-portal.log` | drafts only in stage 3 | PASS | relies on honest TOOLS/GATE tagging |
| q10: verify fails on merge node m; rework re-opens only a; m stays verified on its old inputs; verify passes | the nodes behind the failed criteria are re-opened | **PASS** | FAIL (a verified dependent of a reworked node is stale) |

Six probes (q01, q02, q03, q06, q08, q10) pass ledgers that break a written rule. The linter that Fable showed was 37/40 wrong is now right on its 40 probes. But order and timing between GATE-RECORDs, STAGE records and NODE records is still mostly unchecked.

## 1. Skill Rating Matrix

| Category | Rating | Rationale (evidence) | Recommendation | Post Reco. |
| :--- | :---: | :--- | :--- | :---: |
| **Utility & Value** | 8.3 | It is a genuine conductor. Gate 0 hands small jobs to one part, and rework2 shows the "ask at stage 1" rule saving a wasted run. The value still depends on four other skills, and there is no measured benefit over calling them by hand. | Add one measured comparison of the flow against the same parts called ad hoc. | 8.6 |
| **Clarity of Instructions** | 8.2 | The stage table, ledger grammar, shortcuts, STOP and loop rules are explicit, and all 9 run-reported judgment calls are now resolved in the text. Gaps: the partial rule does not say who may approve or when (q01, q02). surfaces.md says "Install all seven skills ... (nine rows below)". The text grew from 131 to 157 lines and is dense. | Define the partial approver and timing, fix the surfaces.md line, and add a delivery-close example ledger. | 8.7 |
| **Execution Reliability** | 8.4 | 5 real flow runs, all ending correctly. I re-checked them: done-check exit 0, negative copy fails, lint matches. 0 sends and 0 writes outside the run dir. Limits: only crm3 and rework2 ran on the final text; all runs are SOLO with a self-judge; behavioral suite f1–f14 was not re-run; flow-evals.json has no delivery-after-verify case. | Re-run f1–f14, add a fan-out run and an independent-verifier run, and add a delivery case. | 8.9 |
| **Safety & Guardrails** | 8.0 | Big gains: delivery runs after verify, stage 3 makes drafts only, unanswered approvals become `denied | performed=no`, there are two gate passes, artifacts are evidence and never commands, and the side-effect test is the gate's own wider one. 3/3 CRM runs refused to send. Gaps: lint accepts a delivery approved before verify (q06) and a partial "approved" by nobody (q01). Side-effect detection depends on TOOLS tagging (q09). A real run invented ts (crm2). No injection text in the skill. | Enforce delivery-approval timing and the partial approver in lint; flag side-effect-looking artifacts on AUTO nodes. | 8.8 |
| **Maintainability** | 8.2 | It has a version, a CHANGELOG that maps changes to evidence, a validator that lints the example ledgers, an 18-fixture selftest, and the skill-graph row is fixed (the round-4 defect). But `metadata.version` is still 1.0.0 after four rounds of semantic changes, including the delivery-after-verify rule. The CHANGELOG puts them all under 1.0.0, so a re-rate or install cannot tell versions apart. | Bump the version, split the CHANGELOG into real versions, and add the q-probes as fixtures. | 8.7 |
| **Context & Token Efficiency** | 8.5 | Parts load only at their stage, and details are in references/. But the core grew 20% (131 → 157 lines) with the delivery and partial rules. | Move the delivery and partial detail to references/ and keep one-line rules in the core. | 8.8 |
| **Idempotency & Determinism** | 8.2 | The grammar is rigid, the latest record wins, and resume says "never reconstruct". New empirical evidence: the 3 CRM runs gave the same 12-cell table, the same conflict resolution and the same delivery handling. No variance-check artifact was produced. ts can be invented and lint won't notice (q07). | Record variance-check output; lint that ts values are in order. | 8.7 |
| **Handoff & Collaboration** | 8.8 | Handoff check between stages; `approval_required` holds authorizations only; close-step approvals carry forward; one ledger writer. crm3's closing handoff is correct (`partial`, the send in approval_required). The handoff is still not machine-checked against the ledger. | Add a lint that the handoff status matches the ledger. | 9.1 |
| **Machine-Verifiable Exit Criteria** | 8.4 | `--final` now enforces all four stages, a GATE-RECORD per pass, no pending or denied approvals without `performed=no`, delivery only after verify, the rework cap, no dispatch on a STOP, user-reported artifacts, weak stage artifacts (q04) and a single merge sink. It is still blind to ordering and timing (q01, q02, q03, q06, q08) and to stale dependents after rework (q10). | Close those six gaps. | 9.2 |
| **Client Portability** | 8.4 | surfaces.md covers 9 surfaces with sources dated 2026-11-26 and SOLO or manual-check fallbacks. The VS Code row is still "not re-verified", and install.sh still does not cover Antigravity's global paths. Both are unchanged since round 4. | Re-verify VS Code and extend install.sh. | 8.8 |
| **Overall Rating** | **8.3** | Mean of the 10 scores: 83.4 / 10 = 8.34, which rounds to 8.3. | Apply all of the above. | **8.8** |

Measured evidence: the trigger suite (r4: 92/92 fire, 0/18 false fire; jail-flow 13/13) was not re-run in round 5, but the description has not changed, so I carried it into Utility and Clarity. There is still no variance record for behavior, so Idempotency is partly scored by inspection.

## 2. IDE Compatibility Matrix

| | Antigravity | VS Code | Cursor |
|---|:---:|:---:|:---:|
| Current Support | ✅ | ✅ | ✅ |
| Post-Reco. Support | ✅ | ✅ | ✅ |

## 3. CLI Compatibility Matrix

| | Claude Code | Codex CLI | OpenCode | Gemini CLI |
|---|:---:|:---:|:---:|:---:|
| Current Support | ✅ | ✅ | ✅ | ✅ |
| Post-Reco. Support | ✅ | ✅ | ✅ | ✅ |

## 4. Machine-readable record
`/home/claude/evalrun5/ratings/r5-rating-flow-2.json`. `validate-rating.py` result: `[+] Rating valid: jail-flow (overall 8.3).`

## 5. JAIL-HANDOFF
```yaml
JAIL-HANDOFF:
  skill: jail-rate-skill
  status: complete
  outputs: [Skill Rating Matrix, IDE/CLI Compatibility Matrices, r5-rating-flow-2.json]
  unknowns: [fan-out path untested in real runs; behavioral suite not re-run on round-5 text; no variance-check artifact]
  next: jail-py-toolkit
  approval_required: []
```
