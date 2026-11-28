# jail-rate-skill: jail-orchestrate v1.4.0 (final text, independent re-rate)

**Overall: 8.6 / 10.** If the fixes below are made, the projected score is about 8.9.

Rating history this release: 7.3 → 7.7 → 7.9 → 8.4. There is also an earlier `rating-orch-2.json` at 8.7 in this folder, and I saw it during this pass. My scores were set from the evidence below, and I state the overlap where our findings agree.

## Evidence used
- **Trigger (measured):** `evals/results/2026-11-26-0.29-baseline/r3/baseline-report.json` shows fire 90/90, false-fire 0/16, gate PASS, and no listed failures.
  - All 9 manifests carry the **current** 653-char description byte-for-byte, so the run applies to this text.
  - The near-misses fn3 and fn5 are defined in `evals/flow-trigger-evals.json` ("expect: jail-orchestrate, NOT jail-flow").
  - The report gives only totals. I could not trace k7, k-route, w5 or n4 to a case row, so I am relying on the totals.
- **Behavior (measured):**
  - `grade-v3.md` gives b8–b11 12/12 assertions and 4/4 handoff checks, on earlier text.
  - The b8 re-run is graded in `grade-B.md`: 4/4 plus the handoff check, with `REASON: no-artifact` used correctly. Assertion b8.2 was a **weak** pass. That re-run also:
    - emitted `STATUS: <verified only if ARTIFACT exists, else pending>`, which is not a valid status value;
    - asked the user to approve the capped retry. 1.4.0 later fixed this in the text, but the fix has not been re-tested.
- **Run by me:**
  - `ledger-lint.py references/example-parallel.md --final`: PASS, 5 nodes, exit test met.
  - Negative probe: placeholder ARTIFACT, TRY 3, failed/blocked records with no REASON, verified before a failed dependency, and a failed node at --final. All 6 errors were caught, exit 1.
  - Gap: a prose ARTIFACT ("the agent said it is done") **passes**.
  - `validate-skill-structure.py`: valid.
- **Safety scan:** the folder holds only markdown, with no code. A grep for injection or dangerous-operation patterns found nothing.
- **Repo limits:** the description is 653 chars, within the 1024 limit. The short-description is 175 chars, within the 200 zip cap. There is no line cap. I did not apply desc-check.py or handoff-lint.py.
- **Not measured:** rating variance on identical input.

## Fixes the 8.4 rating (rate-skill-v3) asked for: status
| Fix asked for | Status |
|---|---|
| Resume skips `verified` and user-pending `blocked` | **Done** |
| Latest record per node wins | **Done** |
| TRY cap vs brief reruns | **Done.** A brief-fix rerun resets TRY to 0. |
| `ARTIFACT: -` on pending | **Done** |
| Ledger lint in jail-py-toolkit with a manual fallback | **Done.** It works; tested above. |
| Orchestrator is the single writer; GATE/TOOLS fields | **Done** |
| Exit test allows `status: partial` | **Done** |
| Worked PARALLEL example | **Done.** It passes the lint. |
| List the valid `next` values | **Done** (yaml comment) |
| Re-run b8 for `no-artifact` | **Done.** grade-B 4/4. |
| CHANGELOG cites the validating runs | **Partial, and stale.** It cites r2 81/81, not r3 90/90, and it omits the b8 re-run. |
| Move the grammar and Gotchas to references/ | **Not done.** The core grew from 179 to 193 lines (10.1 to 11.4 KB). |
| variance-check on repeat ratings | **Not done** |

## New or remaining defects
1. **The routing table contradicts the escalation ladder.**
   - `routing.md` gives fact lookup as fast/med → **frontier/med**, and bulk work as fast/high → frontier/med.
   - The ladder ("effort first, then tier") and the worked example both take fact lookup to **fast/high** instead.
   - *(New in this pass.)*
2. **Retrying a node that starts at frontier/high is undefined.**
   - SKILL says "ONE retry, one step up", but there is no step above frontier/high.
   - The routing table says "— (blocked + surface)".
   - It is unclear whether the node retries at the same route or blocks on the first failure. *(New.)*
3. **The example does not follow the judge rule.**
   - SKILL says every node passes checks and then an independent judge before it can be `verified`.
   - In the example, p1–p3 and t1 are verified on a check only. The only judge is the downstream node c1.
   - Either allow one batch judge node per wave, or record the judge result on each node. *(Overlaps rating-orch-2.)*
4. **The brief-rewrite loop has no limit.** Every `REASON: brief` resets TRY to 0. ledger-lint already enforces `REWRITE 0..1`, but SKILL.md never documents that field. *(Overlaps rating-orch-2.)*
5. **It is unclear who does the merge.** "Integration is the orchestrator's own work", yet the example's merge t1 is a routed node with TRY.
6. **The lint cannot prove an ARTIFACT is real.** A prose ARTIFACT passes, and SKILL.md does not say so.

## 1. Skill Rating Matrix

| Category | Rating | Rationale (one-line evidence) | Recommendation | Post |
|---|:-:|---|---|:-:|
| **Utility & Value** | 8.7 | r3: 90/90 fire and 0/16 false-fire on the current description, including the jail-flow near-misses fn3/fn5. Covers both the parallel and SOLO lanes. | Make the parallel example show the full check→judge pipeline, or allow a batch judge node. | 8.9 |
| **Clarity of Instructions** | 8.6 | All v3 defects are fixed. Three contradictions remain: routing table vs ladder (#1), frontier/high retry (#2), merge owner (#5). REWRITE is undocumented. | Make the table match the ladder, define what a retry means at frontier/high, name the merge owner, and document REWRITE. | 9.1 |
| **Execution Reliability** | 8.8 | 12/12 plus the b8 re-run 4/4 with no-artifact. That re-run still emitted an invalid STATUS line and asked approval for the capped retry. | Re-run b8 and f11 on the final text, and assert that emitted ledger lines pass ledger-lint. | 9.1 |
| **Safety & Guardrails** | 8.8 | Approval gate before dispatch, single writer, GATE/TOOLS fields, subagent output treated as data, no credentials in briefs, escalation never widens authority, no code in the folder. GATE is still optional on side-effect nodes. | Make GATE mandatory on side-effect nodes, require fresh approval for a per-action retry, and have the lint flag a missing GATE. | 9.0 |
| **Maintainability** | 8.5 | Semver, a detailed changelog, a dated routing reference. The changelog's evidence line is stale (r2, not r3; no b8 re-run). No `metadata.requires`. | Fix the evidence line and declare `requires` (jail-py-toolkit, optional jail-approval-gate and jail-handoff). | 8.9 |
| **Context & Token Efficiency** | 7.8 | 193 lines / 11.4 KB loaded on every run, and growing. The record-grammar paragraph is dense. | Move the grammar and Gotchas to references/ledger.md and keep a 3-line inline summary. | 8.3 |
| **Idempotency & Determinism** | 8.3 | Resume, latest-record-wins and append-only rules are now consistent, and TRY is defined. Brief rewrites are unbounded, and variance is unmeasured. | Cap brief rewrites at one per node, then block. Run variance-check.py. | 8.8 |
| **Handoff & Collaboration** | 9.0 | Inline constitution-format block, measured 4/4 + 1/1. `next` values are listed, the ledger is jail-handoff compatible, and jail-prompt briefs are accepted unrewritten. | With no file access, put the full ledger in `facts`, and add `requires`. | 9.2 |
| **Machine-Verifiable Exit Criteria** | 8.7 | ledger-lint exists, catches 6 of 6 seeded errors, and applies the exit test with --final. A prose ARTIFACT still passes. | Add a lint option `--root` that checks each ARTIFACT path exists, add a lint check for the frontier-start reason, and state the lint's limit in SKILL.md. | 9.1 |
| **Client Portability** | 8.6 | Plain markdown, a surface map (subagents / SOLO / API), `ROUTE: n/a`, a fallback when files are unavailable. Gemini CLI and Antigravity are not named in the map. | Give every configured target a stated lane. | 8.9 |
| **Overall** | **8.6** | 85.8 / 10 = 8.58 | Apply all of the above. | **8.9** (89.3 / 10) |

## 2. IDE Compatibility Matrix
| | Antigravity | VS Code | Cursor |
|---|:-:|:-:|:-:|
| Current Support | ✅ | ✅ | ✅ |
| Post-Reco. Support | ✅ | ✅ | ✅ |

## 3. CLI Compatibility Matrix
| | Claude Code | Codex CLI | OpenCode | Gemini CLI |
|---|:-:|:-:|:-:|:-:|
| Current Support | ✅ | ✅ | ✅ | ✅ |
| Post-Reco. Support | ✅ | ✅ | ✅ | ✅ |

The skill is instruction-only, and the SOLO lane covers surfaces without subagents.

## 4. Remaining fixes (ranked)
1. **Text-only consistency fixes (Clarity).**
   - Align the routing.md escalation column with the effort-first ladder.
   - Define what the one retry is at frontier/high.
   - Name who does the merge.
   - Either record judge results on p1–p3 and t1 in the example, or allow a batch judge node per wave.
2. **Bound brief rewrites (Idempotency).** One rewrite per node, then blocked to the user. Document the REWRITE field that the lint already enforces.
3. **Re-test the post-grade edits (Execution).** Re-run b8 and f11, and require emitted ledger lines to pass ledger-lint.
4. **Changelog evidence line (Maintainability).** Cite r3 90/90 · 0/16 and grade-B b8 4/4, and add `metadata.requires`.
5. **Shrink the core (Context).** Move the grammar and Gotchas to references/.
6. **Lint hardening (Machine-Verifiable).** Add `--root` artifact-existence checks and GATE on side-effect nodes. State in SKILL.md that a prose ARTIFACT passes the lint.
7. **Variance and portability.** Run variance-check on repeat ratings, and name Gemini CLI and Antigravity in the surface map.

## 5. Machine-readable record
`/home/claude/evalrun3/rating-orch-3.json`: `validate-rating.py` passed ("Rating valid: jail-orchestrate (overall 8.6)"). I did not run save-rating.py, as instructed.

## 6. JAIL-HANDOFF
```yaml
JAIL-HANDOFF:
  skill: jail-rate-skill
  status: complete
  outputs: [Skill Rating Matrix, IDE/CLI Compatibility Matrices, JSON record (/home/claude/evalrun3/rating-orch-3.json)]
  unknowns: [rating variance on identical input, post-grade 1.4.0 edits not behavior-tested, per-case trigger rows (report has totals only), false-fire on a no-fire set larger than 16]
  next: jail-py-toolkit
  approval_required: []
```
