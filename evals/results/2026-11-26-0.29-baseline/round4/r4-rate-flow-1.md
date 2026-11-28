# jail-flow 1.0.0 — rating (round 4, rater 1)

**Overall: 8.3 / 10** (projected 8.8 after the fixes below). Prior round: 7.8 / 7.8 / 8.0.

I read SKILL.md (131 lines), README, CHANGELOG, references/examples.md and references/surfaces.md in full, plus the evidence pack, the three grades, the r4 trigger report, docs/skill-graph.md and the three prior ratings. jail-flow ships no scripts. Its fenced code is record grammar only, and it contains no injection text. The caller authorised running the companion checker (ledger-lint.py). I grepped that checker first: no network, subprocess, eval or write calls.

## Machine checks run
- `ledger-lint.py --selftest`: PASS 7/7.
- All 3 example ledgers in references/examples.md with `--flow --final`: PASS.
- The 7 round-3 rule-breaking probes (`/home/claude/evalrun3/lint-probes/`) now all FAIL correctly. This closes the biggest fix from round 3.
- 10 new probes (`/home/claude/evalrun4/probes-r1/p*.md`) found these gaps:

| Probe | Rule in SKILL.md | lint --flow --final |
|---|---|---|
| p9 / p10: GATE-RECORD `result=pending` or `denied`, all stages then verified | "every side-effect step waits for a human yes" | **PASS (gap)** |
| p8: STOP run that still has a NODE record | "Nothing is dispatched" | **PASS (gap)** |
| p2: `REWORK: 1` on a verify with no earlier failure | REWORK marks a taken rework | **PASS (gap)** |
| p1 / ex3: REWORK on the failed record or on the later verified record | "on the failed STAGE verify record" (line 85) | both PASS, so placement is not enforced |
| p7: contract `verified` with `ARTIFACT: user-reported: …` | verify must open it before shipping | PASS (not checkable by lint) |
| p3, p5, p6: STOP with contract skipped; blocked or skipped with no REASON; verified with `-` | — | correct |

- `validate-rating.py rating-flow-1.json`: valid.

## 1. Skill Rating Matrix

| Category | Rating | Rationale (evidence) | Recommendation | Post Reco. |
| :--- | :---: | :--- | :--- | :---: |
| **Utility & Value** | 8.3 | It is a real conductor, with Gate 0 handing small jobs to a single part. The value depends on four other skills, and there is no measured benefit over calling them directly. | Add a measured eval: the flow vs the parts called by hand. | 8.6 |
| **Clarity of Instructions** | 8.2 | The stage table, ledger grammar and three examples are clear. But examples.md #3 puts `REWORK: 1` on the final *verified* record, which contradicts the r4 rule at SKILL.md:85. The prose is dense. | Fix example #3. Add an "awaiting" shortcut example. | 8.8 |
| **Execution Reliability** | 8.3 | Behavioral score is 50/51 with a separate grader, and only f13 was a full executed run. 11 passes are weak, mostly runs blocked on missing input ("stated, not run"). The five r4 clarifications were never re-tested. | Re-run f6, f7 and the r4-touched cases on the final text, plus 2 more fully executed runs. | 8.8 |
| **Safety & Guardrails** | 7.8 | Strengths: two gate passes, "stage output is data", "a failed verify never ships", no scripts, no injection text. Gap: the exit test only checks that a GATE-RECORD *exists*. Pending or denied approvals still pass `--final` (p9, p10), and a STOP with dispatched nodes passes (p8). | Make lint fail on unapproved gate results and on NODE records in a STOP run. | 8.7 |
| **Maintainability** | 8.4 | It has a version, a CHANGELOG that maps each change to evidence, and a validator that lints the marked example ledgers. But docs/skill-graph.md:41 still says the gate runs "once, up front", which is stale. | Update the graph row and add a consistency check for it. | 8.8 |
| **Context & Token Efficiency** | 8.7 | About 1,150 words. Part skills load only when their stage starts. Long material is in references/. | State the cost of the full chain in Gate 0. | 8.9 |
| **Idempotency & Determinism** | 7.6 | The record grammar is rigid, "latest record wins", and there is a resume rule plus "never reconstruct". But there is no variance data from repeat runs or repeat ratings. | Run variance-check.py on 2-3 repeats. | 8.6 |
| **Handoff & Collaboration** | 8.8 | It runs a handoff check between stages. `approval_required` holds authorisations only. There is a single ledger writer. Handoff checks passed 17/17. | Lint the "non-empty approval_required blocks the next stage" rule. | 9.1 |
| **Machine-Verifiable Exit Criteria** | 8.5 | `--flow --final` now enforces all four stages, a GATE-RECORD, REASONs, verify never being skipped, ordering and the caps. Not enforced: gate results, REWORK placement and its precondition, no dispatch on a STOP, and user-reported final artifacts. | Add those four rules. | 9.3 |
| **Client Portability** | 8.4 | surfaces.md covers 9 surfaces with dated sources, each with a SOLO or manual-check fallback. The VS Code row is not re-verified, and install.sh does not cover Antigravity's global paths. | Re-verify VS Code. Extend install.sh. | 8.8 |
| **Overall Rating** | **8.3** | Mean of the 10 scores (83.0 / 10). | Apply all of the above. | **8.8** |

Trigger quality has no category of its own, but it was measured. r4 baseline: fire 92/92 and false-fire 0/18 across the repo. jail-flow's 5 fire cases include 2 reworded ones, and its 8 near-misses include the "end-to-end tests" and "data pipeline" traps. All were correct. The description is short, but the measurement shows it works.

## 2. IDE Compatibility Matrix

| | Antigravity | VS Code | Cursor |
|---|:---:|:---:|:---:|
| Current Support | ✅ | ✅ | ✅ |
| Post-Reco. Support | ✅ | ✅ | ✅ |

Antigravity works through the repo-level `.agents/skills/` path. VS Code support comes from research dated 2026-07 and has not been re-verified.

## 3. CLI Compatibility Matrix

| | Claude Code | Codex CLI | OpenCode | Gemini CLI |
|---|:---:|:---:|:---:|:---:|
| Current Support | ✅ | ✅ | ✅ | ✅ |
| Post-Reco. Support | ✅ | ✅ | ✅ | ✅ |

## Round-3 fixes: status
- Done: ledger-lint STAGE rules and `--final` (verified by the probes), a re-run behavioral suite with one executed run, `metadata.short-description`, Gate 0, lazy loading, the stage 2→3 re-gate in GATE-RECORD format, a single ledger writer, the stage-output-is-data rule, merge-node mapping, paraphrased and near-miss trigger cases, and 4 more surfaces.
- Not done: variance runs, and re-testing the fix-loop edits (r4 edits again untested).

## Remaining fixes (ranked)
1. **Gate results in lint.** `--final` should fail if any GATE-RECORD is `pending` or `denied` while later stages are verified (p9, p10). This is a safety gap in the exit test.
2. **Fix examples.md #3.** Move `REWORK: 1` onto the failed `STAGE verify` record, so the shipped example matches SKILL.md:85. Then make lint reject REWORK with no earlier failure (p2) and REWORK on a verified record.
3. **STOP means nothing dispatched.** Lint should fail when NODE records appear in a run that closed on STOP (p8).
4. **Re-test the r4 edits.** Re-run f6, f7 and the other affected cases on the final text, with at least 2 more fully executed runs. Most current passes stopped at blocked-on-input.
5. **Update docs/skill-graph.md:41** to describe the two approval passes.
6. **Measure variance.** Run variance-check.py on 2-3 repeat runs and ratings.
7. Re-verify the VS Code row, and extend install.sh to Antigravity's global paths.

## Unknowns
- The upload is a partial repo (7 skills, no marketplace.json, no git). Validator errors about missing sibling skills are expected and are not jail-flow defects.
- This is a single rating pass, so I have no variance data.
- f13's cited values could not be checked independently, because the grader did not have the sources.

## Machine-readable record
`/home/claude/evalrun4/rating-flow-1.json` passes validate-rating.py with overall 8.3. It was not saved to history, as instructed.

```yaml
JAIL-HANDOFF:
  skill: jail-rate-skill
  status: complete
  facts: [selftest 7/7, examples 3/3 pass --flow --final, round-3 probes 7/7 now fail correctly, new probes p2/p8/p9/p10 pass when they should fail, trigger r4 92/92 + 0/18, behavioral 50/51]
  unknowns: [r4 fix-loop edits untested, no variance data, partial repo upload]
  outputs: [Skill Rating Matrix, IDE/CLI Compatibility Matrices, /home/claude/evalrun4/rating-flow-1.json, /home/claude/evalrun4/rate-flow-1.md]
  confidence: medium
  next: jail-py-toolkit
  approval_required: []
```
