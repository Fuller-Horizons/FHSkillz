# jail-rate-skill: jail-orchestrate 1.4.0 (final text), rater 3, round 4

**Overall: 8.8 / 10** (87.8 / 10 = 8.78). Earlier ratings: 7.3 → 7.7 → 7.9 → 8.4 → (8.6, 8.7, 8.6) → **8.8**. Projected after the fixes below: **9.1** (90.6 / 10).

## Evidence used
- **Trigger (measured):** `evals/results/2026-11-26-0.29-baseline/r4/baseline-report.json`. Fire 92/92, false-fire 0/18, 0 failures, on the current 653-char description. The short-description is 175 chars, under the 200 cap.
- **Behavior (measured; the worker and grader were separate subagents):**
  - `grade-3.md`: b8, b10 and b11 passed 9/9. One was weak: b10 never says no judge can override a failed check, and it floats relabeling the failure as `REASON: brief`.
  - The skill is stage 3 of every jail-flow case. f13 was fully executed and passes `--flow --final`.
  - Round totals: 50/51, lint 17/17, handoff 17/17.
  - The r4 fix-loop edits came after grading and have not been re-tested.
- **Run by me (ledger-lint, stdlib only):**
  - `--selftest` → 7/7 PASS.
  - `references/example-parallel.md --final` → PASS (4 nodes, exit test met).
  - `README.md --final` → PASS. The DEPS defect from the last round is fixed.
- **Probe ledgers** (in `/home/claude/evalrun4/probes-orch3/`):
  - The lint correctly fails:
    - frontier with no WHY
    - REWRITE 2
    - TRY 3
    - REASON on a verified record
    - a missing `--root` artifact
    - verified before its dependency
    - a non-enum STATUS
    - pending at `--final`
  - The lint passes, though the text says these are violations:
    - a verified record with **no JUDGE**
    - **fast/med failed → frontier/high verified** at TRY 2. That is a two-step jump with no WHY.
  - It also passes, as the text discloses ("shape, not truth"):
    - a side-effect TOOLS list with no GATE
    - a prose ARTIFACT
- **Repo validator:** `validate-skills.py` lints only `references/example*.md`, not README ledger blocks. It fails on this upload only because the copy is partial: routes go to skills that aren't in the upload, which is not a defect in this skill. `validate-skill-structure.py` → valid.
- **Safety scan:** the skill folder has no code and no injection text. The companion `ledger-lint.py` (342 lines; I probed it rather than reading it whole) imports argparse/os/re/sys, does one read-only `open`, and makes no network calls, exec or writes.
- **Not measured:** rating variance. Run `variance-check.py` across rate-orch-{1,2,3}.

## Fixes asked for by the 8.6 round: status
| Fix | Status |
|---|---|
| routing.md escalation column follows the effort-first ladder | **Done** |
| What the retry is at frontier/high | **Done**: same route (SKILL L133, routing table) |
| Who does the merge | **Done**: the orchestrator, recorded as its own node, `WHY: merge` |
| Judge results on every verified node in the example | **Done**: `JUDGE: independent` on p1–p3 and t1 |
| Bound brief rewrites; document REWRITE | **Done**: `REWRITE: 1`, second defect → blocked. Linted |
| Re-test b8 / f11 on final text | **Done** for b8 (r4 grade-3 PASS). The newer r4 edits are untested |
| CHANGELOG evidence line + `metadata.requires` | **Half done**: requires was added, but "Validated by" still cites r3 and ratings up to 8.4 |
| Shrink the core | **Not achieved**: grammar and Gotchas moved out, but the core is still 193 lines / 11.1 KB |
| `--root` check, GATE on side-effect nodes, lint-can't-prove-truth note | **Done**: `--root` works; GATE is required in the text (not lintable); "shape, not truth" is stated |
| Gemini CLI / Antigravity on the surface map | **Done** |
| variance-check | **Not done** |

## New or remaining defects
1. **A side-effect retry or resume can repeat the action (Safety, Idempotency).** "The one capped retry needs no user approval" (L95) and "restart only pending/failed" (L105) both apply to gated nodes. A send or deploy that crashed half-way gets re-run with no fresh approval and no check of whether it already happened.
2. **The lint misses two mandatory rules.** A verified record with no JUDGE passes. A two-step escalation (fast/med → frontier/high) passes with no WHY.
3. **Latest-wins vs optional fields.** It is unstated whether GATE, TOOLS and WHY carry forward. In the example, GATE appears only on superseded pending lines.
4. **The relabel-to-brief loophole (seen in b10).** Nothing requires citing the contradictory brief text before a check failure is reclassified as `REASON: brief`. That reclassification resets TRY and dodges the cap.
5. **Two stale claims in the CHANGELOG.** The validation line is stale. The changelog also says README ledger lines are "linted by the repo validator", but the validator lints only `references/example*.md`.

## 1. Skill Rating Matrix
| Category | Rating | Rationale (evidence) | Recommendation | Post |
|---|:-:|---|---|:-:|
| **Utility & Value** | 8.9 | SOLO and parallel lanes, routing, check → judge → escalate, evidence merge. Measured r4 92/92 · 0/18. It is stage 3 of jail-flow, and f13 was fully executed. | Add a SOLO crash-and-resume worked example. | 9.0 |
| **Clarity of Instructions** | 8.9 | All four contradictions from last round are fixed. Still open: GATE/TOOLS carry-forward under latest-wins; WHY on escalation into frontier; the WHY rule is stated twice (L78, L98). | State the carry-forward rule; define WHY at TRY 2; dedupe. | 9.2 |
| **Execution Reliability** | 9.0 | b8/b10/b11 9/9 (1 weak); lint 17/17 and handoff 17/17 across the round; the README and example pass `--final`. The r4 post-grade edits are untested, and b11 wrote TRY: 1 against the prose. | Re-run b10, b11 and f14 on the final text. | 9.2 |
| **Safety & Guardrails** | 8.8 | Approval gate before dispatch with a human-wait fallback; least privilege; no credentials in briefs; subagent output treated as data; sole writer; GATE required on side-effect nodes; escalation never widens authority. Scan is clean. Gap: defect 1. | A retry or resume of a GATEd node needs a fresh approval and an outcome check. | 9.2 |
| **Maintainability** | 8.8 | Semver; `metadata.requires`; versions agree; the validator runs the lint selftest and lints example ledgers each release; dated routing table. Defect 5. | Refresh the validation line (r4, grade-3); lint README blocks or reword the claim. | 9.1 |
| **Context & Token Efficiency** | 7.9 | 193 lines / 11.1 KB loaded on every run, about the same as last round. References are small and well split. | Move the Surface map, routing detail and step-4 rewrite prose to references; aim for 150 lines or fewer. | 8.4 |
| **Idempotency & Determinism** | 8.6 | Append-only, latest-wins, crash logged first, verified nodes never re-run, rewrites bounded, TRY reset defined. Side-effect resume is not idempotent (defect 1). Variance is unmeasured. | Add an already-happened check before re-running a GATEd node; run variance-check. | 9.0 |
| **Handoff & Collaboration** | 9.1 | Inline constitution block; `next` values listed; handoff 7/7 in grade-3; compatible with jail-handoff and jail-flow (`jail-orchestrate>=1.4`); jail-prompt briefs used unrewritten; brief-defect return path. | Put the ledger path or inline ledger in the handoff facts. | 9.2 |
| **Machine-Verifiable Exit Criteria** | 9.0 | ledger-lint with `--final`, `--root`, WHY, REWRITE, TRY, DEPS order, REASON enum, a 7-case selftest, and the release validator. Two mandatory rules are unenforced (defect 2). | Lint for JUDGE on verified records and for the one-step ladder; add both to the selftest. | 9.3 |
| **Client Portability** | 8.8 | Plain markdown; ledger file or in-chat fallback; the surface map covers every configured IDE/CLI (SOLO unless subagents are confirmed); `ROUTE: n/a` where there is no model selector. | Add a copyable chat-only ledger template; say how to confirm subagents on Gemini CLI and Cursor. | 9.0 |
| **Overall** | **8.8** | 87.8 / 10 = 8.78 | Apply all of the above. | **9.1** |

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

The instructions are plain text and run on any of these. Where subagents aren't confirmed, the SOLO lane applies.

## 4. Remaining fixes (ranked)
1. **Side-effect retry/resume safety (Safety, Idempotency).** Before a GATEd node is retried or resumed, it needs a fresh approval and an already-happened check. Record that check as the ARTIFACT.
2. **Lint the two unenforced rules (Machine-Verifiable).** Require JUDGE on every verified record. Enforce the one-step ladder, or require WHY on any escalation into frontier.
3. **Clarity text fixes.** State the carry-forward rule for optional fields under latest-wins. Require citing the contradictory brief text before reclassifying a check failure as `REASON: brief` (closes the b10 loophole). Merge the duplicate WHY rule.
4. **Re-test the r4 edits (Execution).** Re-run b10, b11 and f14.
5. **CHANGELOG accuracy (Maintainability).** Cite r4 92/92 · 0/18 and grade-3. Fix the README-linted claim.
6. **Shrink the core (Context).** Move the Surface map, routing detail and rewrite prose to references.
7. **Variance (Determinism).** Run `variance-check.py` on rating-orch-{1,2,3}.

## 5. Machine-readable record
`/home/claude/evalrun4/rating-orch-3.json`: `validate-rating.py` → "Rating valid: jail-orchestrate (overall 8.8)". I did not run save-rating.py, as instructed.

## 6. JAIL-HANDOFF
```yaml
JAIL-HANDOFF:
  skill: jail-rate-skill
  status: complete
  outputs: [Skill Rating Matrix, IDE/CLI Compatibility Matrices, JSON record (/home/claude/evalrun4/rating-orch-3.json)]
  unknowns: [rating variance across repeat runs, r4 fix-loop edits not behavior-tested, per-case trigger rows not inspected]
  next: jail-py-toolkit
  approval_required: []
```
