# jail-rate-skill — jail-orchestrate v1.4.0 (final text, plugin 0.29.0, round 4)

**Overall: 8.8 / 10** (87.9 / 10 = 8.79). Earlier scores: 7.3 → 7.7 → 7.9 → 8.4 → 8.6 / 8.7 / 8.6 → **8.8**. If the fixes below are made, the projected score is **9.0** (90.2 / 10).

## What was read and run
- **Files read:** SKILL.md (193 lines, 11,072 B, read in full), README.md (59), CHANGELOG.md (32), references/ledger.md (41), routing.md (31), slicing.md (10), example-parallel.md (48). Every file is under 300 lines, so nothing needed summarizing.
- **Safety scan:** clean. There is no code in the folder. A grep for curl, rm -rf, eval/exec and injection phrases found nothing.
- **`ledger-lint.py --selftest`:** PASS 7/7.
- **`example-parallel.md --final`:** PASS (4 nodes, exit test met). `README.md --final` also passes (3 nodes).
- **Seeded probes** (in /home/claude/evalrun4/probes-orch/):
  - Correctly rejected: a frontier start with no WHY, TRY 3, REWRITE 2, REASON on a verified node, a bad ROUTE, verifying a node before its dependency, a pending node at --final, and a missing artifact under `--root`.
  - **Wrongly accepted:**
    - a verified node with **no JUDGE**;
    - `failed | REASON: check` with `ARTIFACT: -`;
    - a prose ARTIFACT ("the agent says done"). This one is a limit the docs state.
- **variance-check.py on the three earlier rating records:** PASS. No category moved more than 0.1.
- **Measured evidence:**
  - r4 trigger baseline: fire 92/92, false-fire 0/18. This is aggregate only; there are no per-skill counts.
  - out-3/grade-3: b8/b10/b11 got 9/9 (b10 #3 weak), lints 3/3, handoffs 3/3. f13 was a full run with orchestrate as stage 3, and it passes `--flow --final`.
  - Totals across the round: 50/51, lint 17/17, handoff 17/17.
- **Repo validator caveat:** in this partial upload it flags routes to jail-research, jail-plan and jail-handoff as missing. Those skills simply weren't uploaded. This is an environment artifact, not a defect in the skill.

## Earlier fixes: status
| Fix | Status |
|---|---|
| Move the grammar and gotchas to references/ledger.md | **Done.** But the core only shrank from 11.4 KB to 11.1 KB, because new rules were added inline. |
| Cap brief rewrites (`REWRITE: 1`) | **Done.** Documented and linted. |
| `WHY` on frontier starts, `REASON: gate`, `JUDGE` field | **Done.** WHY and gate are linted. JUDGE is checked against its allowed values but not required (see probe). |
| GATE required on side-effect nodes | **Done in the text.** No machine check. |
| Routing table matches the ladder; frontier/high retries on the same route; who does the merge | **Done.** The merge is its own node, `WHY: merge`. |
| Log a mid-run node as crashed on resume | **Done.** |
| `--root` artifact-existence check; the lint's limit stated in SKILL.md | **Done.** |
| README and example pass the lint, and the repo validator lints them | **Done.** |
| `metadata.requires` | **Done.** |
| Gemini CLI / Cursor / Antigravity on the surface map | **Done.** |
| Re-run b8 on the final text | **Done** in r4 (3/3). The five r4 fix-loop clarifications came after that run and have **not been re-tested**. |
| Measure variance | **Done** for the rating (PASS, 0.1 or less). Not done for the skill's own behavior. |
| Refresh the CHANGELOG evidence line | **Still stale.** It still cites r3 90/90 and the series ending at 8.4. |

## 1. Skill Rating Matrix
| Category | Rating | Rationale (one-line evidence) | Recommendation | Post |
| :--- | :---: | :--- | :--- | :---: |
| **Utility & Value** | 8.8 | r4 92/92 fire and 0/18 false-fire; stage 3 of every jail-flow case; f13 was a full executed run that passed. | Publish per-skill trigger counts; add near-misses for jail-council and jail-plan. | 9.0 |
| **Clarity of Instructions** | 8.8 | Last round's three contradictions are fixed. Still open: the GATE values (`batch`) don't match the gate skill's tier name (`BATCHABLE`) and NEVER has no value; the b10 grader caught a relabel-to-`brief` loophole; the record template shows REASON as if it were always present. | Align the GATE values and define NEVER as "never dispatched"; allow reclassifying to `brief` only with a quoted contradiction from the brief. | 9.1 |
| **Execution Reliability** | 9.0 | b8/b10/b11 9/9, lints 3/3, and f13 passes `--flow --final`. The post-r4 clarifications are untested (the b11 prose said TRY resets but the record wrote `TRY: 1`). | Re-run b10/b11 on the final text and assert the emitted ledgers pass the lint. | 9.2 |
| **Safety & Guardrails** | 8.9 | Approval gate before dispatch with a fallback that waits for a human; GATE required on side-effect nodes; `REASON: gate`; least-privilege TOOLS; no credentials in briefs; subagent output treated as data; one writer; escalation never widens authority. NEVER isn't represented and GATE isn't linted. | Represent the NEVER tier; lint for a missing GATE when TOOLS includes a side-effect tool. | 9.1 |
| **Maintainability** | 8.8 | Semver; README, CHANGELOG and metadata all say 1.4.0; `requires` declared; the repo validator runs the lint selftest and lints the examples; routing table is dated. The evidence line is stale. | Update "Validated by" to the r4 numbers. | 9.0 |
| **Context & Token Efficiency** | 7.9 | 193 lines / 11.1 KB load on every run, barely smaller than before. The WHY rule appears 3 times and the side-effect list twice. | Remove the repeats; move the brief-rewrite and escalation sub-rules to ledger.md. | 8.4 |
| **Idempotency & Determinism** | 8.7 | Rewrites are bounded and linted; resume rules are explicit; latest record wins; verified nodes are never re-run; rating variance is measured (PASS, 0.1 or less). The skill's own run-to-run variance is unmeasured. | Run b8 two or three times and diff the per-node ledgers. | 8.9 |
| **Handoff & Collaboration** | 9.1 | Handoffs 17/17 across r4; the ledger is shared with jail-flow and jail-handoff; jail-prompt briefs are used unrewritten; brief defects return to their author; `requires` declared. | With no file access, put the full ledger in `facts`. | 9.2 |
| **Machine-Verifiable Exit Criteria** | 9.0 | The lint enforces WHY, REWRITE, TRY, ROUTE, where REASON may appear, dependency order, `--root` and `--final`. It does not require JUDGE on verified nodes or an artifact on failed checks (probes). | Add both lint rules; drop "skipped" from the NODE-level `--final` message. | 9.3 |
| **Client Portability** | 8.9 | Plain markdown; every configured IDE and CLI has a stated lane; `ROUTE: n/a`; tiers kept separate from model families. | Add a classify-by-subagent-test rule for surfaces not on the map. | 9.0 |
| **Overall** | **8.8** | 87.9 / 10 = 8.79 | Apply all of the above. | **9.0** |

## 2. IDE Compatibility Matrix
| | Antigravity | VS Code | Cursor |
|---|:---:|:---:|:---:|
| Current Support | ✅ | ✅ | ✅ |
| Post-Reco. Support | ✅ | ✅ | ✅ |

## 3. CLI Compatibility Matrix
| | Claude Code | Codex CLI | OpenCode | Gemini CLI |
|---|:---:|:---:|:---:|:---:|
| Current Support | ✅ | ✅ | ✅ | ✅ (SOLO lane) |
| Post-Reco. Support | ✅ | ✅ | ✅ | ✅ |

## 4. Remaining fixes (ranked)
1. **Lint gaps (Exit Criteria).** In ledger-lint (jail-py-toolkit):
   - require `JUDGE` on every verified NODE (SKILL.md L99 and ledger.md's manual check already require it);
   - require a non-`-` ARTIFACT on `failed | REASON: check` (SKILL.md L125 says the check output is the artifact);
   - optionally require GATE when TOOLS names a side-effect tool.
2. **Shrink the core (Context).** Remove the repeated WHY rule (L78, L98, routing.md L19) and the repeated side-effect list (L56, L100). Move the details of step 4 (bad brief) and step 3 (escalate) to ledger.md. Target is about 160 lines.
3. **GATE vocabulary (Clarity/Safety).** GATE uses `auto|batch|per-action`, while jail-approval-gate and GATE-RECORD use `AUTO|BATCHABLE|PER-ACTION|NEVER`. Unify the names, and state that a NEVER node is never dispatched (`blocked | REASON: gate`).
4. **Close the relabel loophole (Clarity, from the b10 grader).** A node that failed a deterministic check may be reclassified to `REASON: brief` only if the record quotes the contradictory brief text.
5. **Re-test the r4 clarifications (Reliability).** Re-run b10 and b11 to cover the unspent retry when the user must supply input, and the `TRY: 0` reset after a brief fix.
6. **CHANGELOG evidence line (Maintainability).** Replace the r3 and 8.4-series citations with r4: 92/92 and 0/18, 21/21 on out-3, ratings 8.6/8.7/8.6.
7. **Small items:**
   - name an unlisted-surface rule (Portability);
   - put the full ledger in `facts` when there is no file access (Handoff);
   - add a behavioral variance run (Determinism);
   - add per-skill trigger counts (Utility).

## 5. Machine-readable record
`/home/claude/evalrun4/rating-orch-2.json` passed validate-rating.py ("Rating valid: jail-orchestrate (overall 8.8)"). I did not run save-rating.py, as instructed.

```yaml
JAIL-HANDOFF:
  skill: jail-rate-skill
  status: complete
  outputs: [Skill Rating Matrix, IDE/CLI Compatibility Matrices, /home/claude/evalrun4/rating-orch-2.json]
  unknowns: [behavior of the post-r4 clarifications (untested), per-skill trigger counts (r4 report is aggregate only), behavioral variance of the skill]
  next: jail-py-toolkit
  approval_required: []
```
