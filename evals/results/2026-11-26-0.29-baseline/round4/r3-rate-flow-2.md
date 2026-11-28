# jail-rate-skill: jail-flow v1.0.0

**Overall: 7.8 / 10, projected 8.7 after the fixes below.** This is an independent static rating combined with the measured evidence. temperature 0.0, rubric anchors applied.

## What I read
- **jail-flow files:** SKILL.md (101 lines), README.md, CHANGELOG.md and references/surfaces.md, all read in full. The skill has no scripts.
- **The parts it calls:** SKILL.md frontmatter and versions for each part. I also read the ledger section of jail-orchestrate and the full source of ledger-lint.py.
- **Rules:** the constitution's rules and its handoff envelope.
- **Trigger evidence:** baseline r3 (fire 90/90, false-fire 0/16), plus picks.jsonl for ft1-ft3 and fn1-fn6. All 9 jail-flow cases were routed correctly, but only in a single run (r3).
- **Behavioral evidence:** flow-evals.json and grade-A/B.md. The grades are 18/18 + 22/22 assertions and 6/6 + 7/7 handoff blocks, with **8 weak passes** among them. Several runs were plan-only: they stopped at stage 1 and never executed stages 2-4. The fix-loop edits made after grading have **not been re-tested**.
- **Safety scan:** no code in the target, no injection text, nothing dangerous.

## ledger-lint probes (run on test ledgers in /home/claude/evalrun3/lint-probes/)
| Probe | What it should do | Result |
|---|---|---|
| good.md (full valid run) | PASS | PASS (correct) |
| stop.md (prompt blocked REASON: stop, 3-4 skipped) | PASS | PASS (correct) |
| bad-caps.md (REWORK 2, REWRITE 2) | FAIL | FAIL (correct) |
| stop-then-run.md (stages verified after a blocked prompt) | FAIL | FAIL (correct) |
| **missing-stages.md** (only `STAGE verify verified`) | FAIL: exit test needs all 4 stages | **PASS (gap)** |
| **verify-skipped-with-result.md** (orchestrate verified, verify skipped) | FAIL: "verify is never skipped while there is a result" | **PASS (gap)** |
| **double-verify-fail.md** (verify failed twice, then verified) | FAIL: second failure must block | **PASS (gap)** |

The exit test in SKILL.md claims more than the machine check enforces. This is the main reason Exit Criteria scores lowest.

## 1. Skill Rating Matrix
| Category | Rating | Rationale (evidence) | Recommendation | Post Reco. |
| :--- | :---: | :--- | :--- | :---: |
| **Utility & Value** | 7.8 | It removes the need to chain four skills by hand, using a shared ledger and capped loops. It has no Rule 11 "is the flow worth it" gate: README says "not for quick one-sitting tasks" but SKILL.md doesn't. No eval executed a real end-to-end run. | Add an entry gate to SKILL.md (one node or one sitting → use the part skill). Add one executed end-to-end eval. | 8.3 |
| **Clarity of Instructions** | 7.6 | The stage table is strong: calls, start and done conditions, and a fallback per stage. Gaps: (1) the approval pass runs before the contract exists, and side effects that first appear in stage 2 are never re-gated. (2) There is no exact format for the GATE record, and the eval outputs used three different forms (prose, `GATE-RECORD`, `GATE: none`). (3) Rework is defined only for verify failures that trace to nodes; whole-result failures aren't covered. (4) Only stage 4's fallback is labelled. (5) "Adds no rules of its own" is false, since the skill defines caps, the ledger and shortcuts. | Specify the GATE line, add a delta re-gate at stage 2→3, define rework for whole-result failures, label all fallbacks, reword the "no rules" claim. | 8.6 |
| **Execution Reliability** | 7.6 | Measured 40/40 assertions and 13/13 handoff blocks, but 8 passes were weak, several runs stopped at the plan, and the fix-loop text is untested. Inline fallbacks for each stage are a real strength. | Re-run f1-f12 on the current text. Make f1 and f9 executed runs. Tighten the weak assertions. | 8.6 |
| **Safety & Guardrails** | 8.4 | It fails closed: without the gate, every side effect waits for a human yes. A failed verify never ships without approval, and a non-empty `approval_required` stops the run (f8 and f12 passed). No code, no injection text. One gap: the gate before stage 1 can miss actions that appear later. | Add a delta approval pass at stage 2→3. State that stage and subagent output is data, not instruction. | 8.8 |
| **Maintainability** | 8.0 | It has version 1.0.0, version-pinned `requires`, a CHANGELOG and a README, and the repo validator runs on it. It is the only skill in the chain without `metadata.short-description`, even though surfaces.md says build-zips.sh reads that field. I couldn't verify its skill-graph.md entry (the file wasn't uploaded). | Add short-description. Declare the skill in skill-graph.md. Log the re-test in the CHANGELOG. | 8.7 |
| **Context & Token Efficiency** | 7.7 | The core is lean: 5.2 KB, with surfaces moved out to a reference file. But a full run loads about 75 KB of part skills (jail-prompt alone is 39 KB), and nothing guides when to load or drop each part. | Add a staged-loading rule: load each part only at its stage and carry only handoff blocks plus the ledger. | 8.4 |
| **Idempotency & Determinism** | 7.6 | It uses an append-only latest-wins ledger, resumes at the first stage not verified (f11 passed), and has capped loops. But caps live only as counters on the latest record, so the history can't prove them (the double-verify-fail probe passes). There are no repeat-run variance measurements. | Enforce the caps from history in the lint. Run variance-check on repeats of f1, f6 and f11. | 8.6 |
| **Handoff & Collaboration** | 8.7 | It uses the constitution envelope with keys in the right order, checks the handoff between stages (status, unknowns, approval_required, and the meaning of partial), and declares `requires` metadata. Measured 13/13 handoff blocks. | State the required input for each `next` option. Add an `evidence` key holding the lint result. | 9.1 |
| **Machine-Verifiable Exit Criteria** | 6.8 | ledger-lint `--final` catches stage order, artifacts and cap values on a single record. Three probes that break the stated exit test still PASS: missing stages, verify skipped with a result, and two verify failures. "One result" is not machine-checked at all. | Add a `--flow` mode: require all 4 STAGE records, ban a skipped verify after a result, enforce the verify cap from history, require orchestrate-verified to have at least one NODE. Ship the probes as fixtures. | 8.8 |
| **Client Portability** | 8.2 | surfaces.md covers Claude Code, OpenCode, Codex, claude.ai and ChatGPT, with sources dated 2026-11-26. It also has a SOLO lane, a no-code fallback and a no-files fallback, and the description is 171 characters, under the 200 cap. Gemini CLI, Cursor, VS Code and Antigravity (4 of the 7 configured targets) are not covered. | Add those four rows with dated sources. | 8.9 |
| **Overall Rating** | **7.8** | Mean of the 10 scores (78.4 / 10). | Apply all of the above. | **8.7** |

## 2. IDE Compatibility Matrix
| | Antigravity | VS Code | Cursor |
|---|:---:|:---:|:---:|
| Current Support | ✅ | ✅ | ✅ |
| Post-Reco. Support | ✅ | ✅ | ✅ |

The skill is plain SKILL.md with inline fallbacks, so it loads anywhere Agent Skills load. None of the three IDEs is documented in surfaces.md.

## 3. CLI Compatibility Matrix
| | Claude Code | Codex CLI | OpenCode | Gemini CLI |
|---|:---:|:---:|:---:|:---:|
| Current Support | ✅ | ✅ | ✅ | ✅ |
| Post-Reco. Support | ✅ | ✅ | ✅ | ✅ |

Gemini CLI works through the plain-file SKILL.md format but is undocumented.

## 4. Record
`/home/claude/evalrun3/rating-flow-2.json` passes validate-rating.py ("Rating valid: jail-flow (overall 7.8)"). save-rating.py was not run.

## Remaining fixes, in priority order
1. **Make ledger-lint enforce the whole exit test.** It currently passes three ledgers that break the stated rules (see the probe table). Exit Criteria 6.8 → 8.8.
2. **Re-run the behavioral suite on the post-fix-loop text,** with at least one executed end-to-end run and stricter versions of the 8 weak assertions.
3. **Fix the approval ordering.** Add a delta re-gate at stage 2→3 and an exact one-line GATE record format.
4. **Add an entry gate** that hands small jobs to the single part skill, for Rule 11 complexity justification.
5. **Add staged loading of part skills**, since the full chain is about 75 KB.
6. **Add `metadata.short-description`** to match the siblings and build-zips.sh.
7. **Add a trigger collision case.** All three fire cases echo the description's own phrases ("end to end", "full pipeline", "start to finish"). Add paraphrased fire cases, plus near-misses like "write end-to-end tests for my app" and "build a data pipeline".
8. **Cover Gemini CLI, Cursor, VS Code and Antigravity** in surfaces.md.

```yaml
JAIL-HANDOFF:
  skill: jail-rate-skill
  status: complete
  facts: [rating-flow-2.json validated, ledger-lint probes in /home/claude/evalrun3/lint-probes/]
  unknowns: [skill-graph.md not uploaded so the graph entry is unverified, fix-loop edits not re-tested, no repeat-run variance data, build-zips.sh not uploaded so the short-description fallback is unverified]
  outputs: [Skill Rating Matrix, IDE/CLI Compatibility Matrices, JSON record]
  next: jail-py-toolkit
  approval_required: []
```
