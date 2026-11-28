# jail-rate-skill: jail-orchestrate v1.4.0 (final text, plugin 0.29.0), rater run 1 of round 4

**Overall: 8.8 / 10** (87.5 / 10). Previous ratings: 7.3 → 7.7 → 7.9 → 8.4 → (8.6, 8.7, 8.6) → **8.8**. Projected after the fixes below: **9.0** (90.3 / 10).

## Evidence used
- **Files read in full:** SKILL.md (193 lines / 11,072 B), README.md, CHANGELOG.md, references/ledger.md, routing.md, slicing.md and example-parallel.md (all under 60 lines). The folder has no scripts. A grep for dangerous operations found nothing. The folder contains no injection text.
- **Trigger accuracy (measured):** evals/results/2026-11-26-0.29-baseline/r4: 92/92 fire, 0/18 false-fire, 0 failures, on the current description (653 characters).
- **Behavior (measured, worker and grader were separate subagents):** grade-3.md covers b8, b10 and b11. All 9 assertions passed; one was weak (b10 #3). All three ledgers pass ledger-lint, and all three handoffs are valid. Orchestrate is stage 3 of every jail-flow case: 50/51 overall, lint 17/17, handoff 17/17. f13 is a full executed run that passes `--flow --final`. The five r4 one-line clarifications were applied after grading and have not been re-tested. Two of them are in this skill.
- **Checker runs (this rating):**
  - `ledger-lint.py --selftest` → PASS 7/7.
  - `example-parallel.md --final` → PASS (4 nodes, exit test met).
  - The README NODE lines, extracted, pass `--final`.
  - `--root` correctly fails a missing artifact path.
  - I wrote 17 seeded probe ledgers (/tmp/ll). The lint correctly rejects: a frontier start with no WHY, TRY 3, a node verified before its dependency, failed or blocked with no REASON, REWRITE 2, a bad GATE value, a bad JUDGE value, and pending or failed nodes at `--final`.
  - The lint **wrongly passes**: (a) a verified node with no JUDGE; (b) verified at `TRY: 0`; (c) fast/low → frontier/high in a single retry (skips the ladder); (d) a brief-fix rerun on a different route than the original; (e) `ARTIFACT: agent says done` without `--root`. SKILL.md does admit (e): "checks shape, not truth".
- **Repo validator:** it lints `references/example*.md` ledgers and the lint selftest. It does **not** lint README NODE lines, even though the CHANGELOG says it does. The validator fails on this upload for other reasons: the snapshot holds 7 skills, so routes to jail-research and jail-plan don't resolve. That is a snapshot artifact and is not held against this skill.

## Prior fixes: status
| Prior fix (evalrun3 rate-orch-1/2/3) | Status |
|---|---|
| README DEPS so the example lints | **Done** (passes --final) |
| WHY / REASON gate / JUDGE fields | **Done** (ledger.md table) |
| REWRITE cap 1, second defect → blocked | **Done** (L147-148) |
| Crash-on-resume logged first | **Done** (L103-104) |
| Routing table matches the one-step ladder; frontier/high retries on same route | **Done** |
| Merge owner named, recorded as a node | **Done** (L158-160) |
| Example shows judge on every verified node | **Done** |
| GATE required on side-effect nodes | **Done in text**; not machine-checkable |
| `--root` artifact existence; lint limit stated | **Done** |
| Frontier-reason lint | **Done** |
| metadata.requires | **Done** |
| Gemini CLI / Antigravity / Cursor on surface map | **Done** |
| Re-run b8/f11 on final text | **Done** (r4); r4 clarifications untested |
| Move grammar + gotchas to references | **Done**, but the core did not shrink (193 lines both before and after) |
| CHANGELOG evidence refresh | **Partly done**: the "Validated by" line still cites r3 and 8.4 |
| Variance-check on repeat ratings | **Not done** |

## 1. Skill Rating Matrix
| Category | Rating | Rationale | Recommendation | Post Reco. |
| :--- | :---: | :--- | :--- | :---: |
| **Utility & Value** | 8.8 | Covers the parallel and SOLO lanes, routing, check→judge→escalate, evidence merge, and two worked examples. Measured r4: 92/92 fire, 0/18 false-fire. f13 shows a real executed run. | Widen the near-miss set (jail-flow, jail-plan, jail-council). | 9.0 |
| **Clarity of Instructions** | 8.8 | The four contradictions from round 3 are fixed. Still open: (1) "latest record wins" does not say whether it replaces the whole record or merges fields, and the example's final records drop GATE/TOOLS; (2) Rule 4 lets a failed deterministic check be relabelled `REASON: brief`, which gives a free extra try (the b10 grader flagged this loophole); (3) TRY ≥ 1 on verified is unstated. Lines 141-148 are hard to read. | State whole-record replacement and repeat fields. Allow a brief-defect relabel only when the contradictory brief text is quoted. Require TRY ≥ 1 on verified. | 9.1 |
| **Execution Reliability** | 9.0 | b8/b10/b11 pass 9/9 (1 weak). Lint 17/17 and handoff 17/17 across the flow. A full executed run (f13) passes the lint. Two post-grade clarifications (retry unspent when user input is missing; TRY 0 restart) have not been re-tested. | Re-run b10 and f14 on the final text. | 9.2 |
| **Safety & Guardrails** | 8.9 | The approval gate runs before dispatch, with a fallback where a human must say yes. Also: least-privilege TOOLS, no credentials in briefs, subagent output treated as data, single writer, escalation never widens authority, and blocking with the retry unspent instead of retrying blind. The folder is clean. Gap: "GATE on side-effect nodes" can't be enforced, because nothing in the record marks a node as side-effecting. | Require GATE on every node (`auto` for read-only) so the lint can enforce it. Close the relabel loophole. | 9.2 |
| **Maintainability** | 8.7 | Semver, versions match, a detailed changelog, `requires` declared, and a dated routing table with a staleness note. The validator lints example ledgers and the selftest. The CHANGELOG "Validated by" line is stale (r3 90/90, ratings to 8.4). Its claim that the validator lints the README ledger lines is false: it scans only `references/example*.md`. | Refresh the evidence line to r4 92/92 · 0/18 and 50/51. Lint README NODE lines, or drop the claim. | 9.0 |
| **Context & Token Efficiency** | 7.9 | Still 193 lines / 11.1 KB on every load. The grammar move was offset by new rules, so the core did not shrink. The references are small and well split (10-48 lines). | Move escalation steps 3-4 and the surface map to references and keep 2-line summaries, for a target of about 160 lines. | 8.4 |
| **Idempotency & Determinism** | 8.5 | Explicit rules: REWRITE cap, crash-first resume, append-only, latest-wins, never re-run verified, TRY counted at dispatch. Unmeasured: variance. Ambiguous: field-merge semantics could make two readers resolve different current states. | Define the merge semantics and run variance-check.py on 2-3 repeat ratings. | 8.9 |
| **Handoff & Collaboration** | 9.1 | Inline constitution block with the `next` options listed; 17/17 conforming handoffs measured. The ledger is shared with jail-handoff and jail-flow. jail-prompt briefs are used as-is. With no file access, the ledger goes in chat and in the handoff. | Add jail-verify and jail-handoff as optional entries in `metadata.requires`. | 9.2 |
| **Machine-Verifiable Exit Criteria** | 8.9 | ledger-lint passes its selftest 7/7 and caught 11/16 seeded errors. It enforces WHY, REWRITE, the enums, DEPS order, `--root` and `--final`, and the manual fallback is stated. Misses: JUDGE missing on verified, verified at TRY 0, ladder skips, a brief-fix rerun on a new route, and GATE presence. | Add those four checks, plus GATE-on-all-nodes. | 9.3 |
| **Client Portability** | 8.9 | Plain markdown. Every configured IDE/CLI target is placed in a lane (subagents / SOLO / API). `ROUTE: n/a` and the chat-ledger fallback are present, and tiers are kept apart from model families. The Codex/OpenCode subagent lane is asserted, not tested. | Mark which lanes are tested, and add a rule for classifying unlisted surfaces. | 9.0 |
| **Overall Rating** | **8.8** | 87.5 / 10 = 8.75 | Apply all of the above. | **9.0** |

## 2. IDE Compatibility Matrix
| | Antigravity | VS Code | Cursor |
|---|:-:|:-:|:-:|
| Current Support | ✅ | ✅ | ✅ |
| Post-Reco. Support | ✅ | ✅ | ✅ |

All three are supported through the SOLO lane. The skill is instruction-only plain markdown, and its ledger needs no tooling.

## 3. CLI Compatibility Matrix
| | Claude Code | Codex CLI | OpenCode | Gemini CLI |
|---|:-:|:-:|:-:|:-:|
| Current Support | ✅ | ✅ | ✅ | ✅ |
| Post-Reco. Support | ✅ | ✅ | ✅ | ✅ |

Gemini CLI uses the SOLO lane. The lint needs Python 3.8+, and a manual fallback is stated.

## 4. Remaining fixes (ranked)
1. **Harden ledger-lint (Machine-Verifiable, Safety).** Add five checks: require JUDGE on verified; reject verified at TRY 0; check that each retry's ROUTE is exactly one ladder step above the failed record's (or the same at frontier/high); check that a REWRITE rerun uses the original ROUTE; require GATE on every node. Each was confirmed with a seeded ledger in /tmp/ll.
2. **Close the check-to-brief relabel loophole (Clarity, Safety).** A node whose deterministic check failed may be marked `REASON: brief` only when the contradictory brief text is quoted in the record. This came up as a weak grade in b10.
3. **Define latest-wins semantics (Clarity, Idempotency).** Each record replaces the previous one in full, so GATE and TOOLS must be repeated. Update example-parallel.md to match.
4. **Fix the CHANGELOG (Maintainability).** Update the evidence line to r4 92/92 · 0/18 and behavioral 50/51. Also fix the false claim that the validator lints README ledger lines: either extend validate-skills.py or reword the claim.
5. **Re-test the r4 clarifications (Execution).** Re-run b10 and f14 on the final text.
6. **Shrink the core (Context).** Cut from 193 lines to about 160 by moving escalation detail and the surface map to references.
7. **Variance check and portability notes.** Run variance-check.py across this round's repeat ratings, and mark which subagent lanes are tested.

## 5. Machine-readable record
`/home/claude/evalrun4/rating-orch-1.json` passed `validate-rating.py` ("Rating valid: jail-orchestrate (overall 8.8)"). I did not run save-rating.py, as instructed.

```yaml
JAIL-HANDOFF:
  skill: jail-rate-skill
  status: complete
  outputs: [Skill Rating Matrix, IDE/CLI Compatibility Matrices, /home/claude/evalrun4/rating-orch-1.json]
  unknowns: [variance across repeat ratings not measured, r4 post-grade clarifications untested, Codex/OpenCode subagent lane not tested]
  next: jail-py-toolkit
  approval_required: []
```
