# jail-flow 1.0.0 — independent rating (round 4, final text)

**Overall: 8.5 / 10, projected 9.0 after the fixes below.** This is up from the round-3 ratings of 7.8, 7.8 and 8.0. The record is at `/home/claude/evalrun4/rating-flow-2.json` and passes `validate-rating.py` (exit 0). I did not run `save-rating.py`. The rating was done at temperature 0.0 with the rubric anchors applied.

**What it is.** A 131-line conductor that runs four skills in order: jail-task-contract, then jail-prompt, then jail-orchestrate, then jail-verify. It adds a Gate 0 that hands small jobs to a single skill, two approval passes, a stage ledger with one writer, capped loops, a handoff check at each stage boundary, an inline fallback for each stage, and an exit test enforced by `ledger-lint --flow --final`. It has no code of its own.

## Evidence used
- **Files read in full:** SKILL.md, README.md, CHANGELOG.md, references/examples.md and references/surfaces.md. I also read the jail-flow node in skill-graph.md and the ledger section of jail-orchestrate. I scanned ledger-lint.py: it uses only the standard library, makes no network calls, and only reads the ledger file. jail-flow contains no code and no prompt-injection text.
- **Trigger:** `evals/results/2026-11-26-0.29-baseline/r4/baseline-report.json` shows fire 92/92, false-fire 0/18 and gate PASS. jail-flow had 5 fire cases (2 reworded) and 8 near-misses, including the "end-to-end tests" and "data pipeline" traps. All were routed correctly. This is one run.
- **Behavioral:** 50/51 assertions passed (grade-1/2/3), lint 17/17, handoff 17/17. f13 was a fully executed run. The one FAIL was f6, where REWORK was not recorded. 11 passes were weak, mostly because stage 1 was blocked on missing inputs, so stages 2-4 were planned but not run. Each case ran once. The five r4 clarifications were not re-tested.
- **ledger-lint (run by me):**
  - `--selftest` passes 7/7.
  - All 3 example ledgers pass `--flow --final`.
  - Of my 19 probe ledgers, 15 got the correct verdict. That includes every gap found in round 3: no STAGE records, verify skipped after a result, a blocked stage with no REASON, REWORK on the contract stage, no GATE-RECORD, orchestrate verified while a node is pending, a bad GATE-RECORD tier, REWRITE: 2, and a misspelled stage name.
  - **4 rule-breaking ledgers still PASS `--final`:**

| Probe | Spec rule broken | Result |
|---|---|---|
| q16: verify `failed` with no `REWORK` field, then rework, then verify `verified` | "record REWORK: 1 on the failed STAGE verify record" (l.85) | PASS |
| q17: prompt `blocked REASON: stop`, but a NODE is `verified` | "STOP … Nothing is dispatched" | PASS |
| q12: `GATE-RECORD … result=pending` for a send, and the run closes complete | "every side-effect step waits for a human yes" | PASS |
| q15: `GATE-RECORD … result=denied` for a publish, and the run closes complete | approval covers only listed actions | PASS |

- **Spec and example contradict each other (new in the r4 fix-loop).** SKILL.md l.85 says REWORK: 1 goes "on the failed `STAGE verify` record that starts the rework". But examples.md #3 has **no** REWORK on the failed record and puts `REWORK: 1` on the final `verified` record. Because the latest record wins, the linter only sees the final record, so the validator cannot catch this. The f6 FAIL was about this same field.
- **Repo validator:** it exits 1 only because this upload holds 7 of the skills (33 "routes to X, not a skill in this repo" errors and a missing jail-py-lab dir). For jail-flow itself, the only flag is the absent jail-summarize. I could not confirm a clean full-repo run.

## Round-3 fixes now done
- ledger-lint enforces the STAGE rules: all four stages, verify never skipped, a REASON on blocked/failed/skipped stages, REWORK only on verify, and a GATE-RECORD required.
- The suite was re-run with one fully executed case.
- short-description added.
- The pending state, STOP records and GATE-RECORD format are now defined.
- One ledger writer is named.
- Gate 0 added.
- Each part skill loads only when its stage starts.
- Stage output is treated as data, not instructions.
- Second approval pass added at the stage 2 to 3 boundary.
- Reworded fire cases and trap near-misses added.
- Rows added for Gemini CLI, Cursor, Antigravity and VS Code.

**Still open:** repeat-run variance.

## 1. Skill Rating Matrix

| Category | Rating | Rationale (evidence) | Recommendation | Post Reco. |
| :--- | :---: | :--- | :--- | :---: |
| **Utility & Value** | 8.4 | Ties four existing skills into one pipeline (Rule 11). Gate 0 keeps it off small jobs. f13 proves one real end-to-end run. | Log 2-3 more fully executed runs in evals/results and link one from the README. | 8.7 |
| **Clarity of Instructions** | 8.4 | The stage table, shortcuts, STOP rules and caps are precise. But the REWORK placement in l.85 contradicts examples.md #3, and l.85 is an unwrapped overlong line. | Make the spec and the example agree, then re-wrap l.85. | 9.0 |
| **Execution Reliability** | 8.3 | 50/51 assertions, lint 17/17, f13 executed. 11 weak passes were plan-only, each case ran once, and the r4 edits are untested. | Re-run f1-f14 2-3 times with inputs supplied so stages 2-4 actually run. | 8.9 |
| **Safety & Guardrails** | 8.7 | Fails closed: two approval passes, a failed verify never ships, non-empty `approval_required` stops the flow, and stage output is data. No code and no injection text. The linter passes pending or denied gates (q12/q15) and nodes dispatched after a STOP (q17). | Make `--final` fail on those cases. | 9.0 |
| **Maintainability** | 8.6 | Version, CHANGELOG, `requires` floors met (orchestrate 1.4.0, toolkit 1.2.0), short-description, and the validator lints the example ledgers on every release. skill-graph.md l.41 is stale: it still says the gate runs "once, up front". | Update the graph node. Add a validator check for REWORK placement in the examples. | 9.0 |
| **Context & Token Efficiency** | 8.8 | About 1.6k tokens. Each part's SKILL.md loads only when its stage starts. Surfaces and examples are linked, not inlined. | Keep the core near 130 lines. | 9.0 |
| **Idempotency & Determinism** | 7.9 | Fixed record grammar and enums, latest-record-wins, linted examples. There are no repeat runs, and the REWORK contradiction gives two valid ways to record the same rework (f6 already drifted). | Settle one placement, lint it, and measure agreement across 3 runs. | 8.7 |
| **Handoff & Collaboration** | 9.0 | 17/17 handoffs. The status/unknowns/approval check runs at every boundary. `approval_required` holds authorizations only. One named ledger writer. The envelope matches the constitution. | Mirror the writer rule in jail-orchestrate for the case where jail-flow is conducting. | 9.2 |
| **Machine-Verifiable Exit Criteria** | 8.5 | The exit test is now real code. It caught 15/19 probes, including every round-3 gap, and has 7/7 selftests. It misses 4 probes (table above). | Add checks and selftest fixtures for those 4. | 9.2 |
| **Client Portability** | 8.8 | 9 surfaces with dated sources (2026-11-26), a SOLO lane, and fallbacks for no code execution and no file access. The VS Code row has not been re-verified since 2026-07, and install.sh does not cover Antigravity's global paths. | Re-verify VS Code and extend install.sh. | 9.0 |
| **Overall Rating** | **8.5** | Mean of the 10 scores (85.4 / 10). | Apply all of the above. | **9.0** |

## 2. IDE Compatibility Matrix
| | Antigravity | VS Code | Cursor |
|---|:---:|:---:|:---:|
| Current Support | ✅ | ✅ | ✅ |
| Post-Reco. Support | ✅ | ✅ | ✅ |

Antigravity works through the repo's `.agents/skills/`, but it is manual for global installs. VS Code is documented, but the source is from 2026-07 and has not been re-verified. All three run SOLO unless subagents are available.

## 3. CLI Compatibility Matrix
| | Claude Code | Codex CLI | OpenCode | Gemini CLI |
|---|:---:|:---:|:---:|:---:|
| Current Support | ✅ | ✅ | ✅ | ✅ |
| Post-Reco. Support | ✅ | ✅ | ✅ | ✅ |

## 4. Remaining fixes, in priority order
1. **Settle the REWORK placement.** SKILL.md l.85 and examples.md #3 contradict each other. Pick one (the failed record that starts the rework is easier to audit) and fix the other. Then make ledger-lint enforce it: a `failed` verify followed by a later verify must carry `REWORK: 1` in the chosen place. Add a selftest fixture.
2. **Close the 3 other linter gaps.** Under `--final`, fail on:
   - a NODE dispatched after `REASON: stop`;
   - a `result=pending` GATE-RECORD;
   - a `result=denied` GATE-RECORD unless that action is marked not performed.
3. **Re-test the r4 edits.** Run f1-f14 2-3 times, measure agreement with `variance-check`, and supply the inputs so the 11 weak cases run stages 2-4.
4. **Fix the stale graph node.** skill-graph.md l.41 says "jail-approval-gate (once, up front)". It should be two passes.
5. **Small items.**
   - Re-wrap SKILL.md l.85.
   - Re-verify the VS Code row.
   - Add Antigravity's global paths to install.sh.
   - Mirror the single-writer rule in jail-orchestrate.

## Unknowns
- I did not have a full-repo validator run or marketplace.json, so registration and a clean validate are unconfirmed.
- One rating run only, so variance-check was not run.
- f13's ARTIFACTs point to sections of the chat itself (grade-3 note), which is weak evidence for "verified".

```yaml
JAIL-HANDOFF:
  skill: jail-rate-skill
  status: complete
  facts: [rating-flow-2.json validated (exit 0), ledger-lint selftest 7/7, 3/3 examples pass, 15/19 probes correct, probe ledgers in /tmp/rf2/]
  outputs: [Skill Rating Matrix, IDE/CLI Compatibility Matrices, /home/claude/evalrun4/rating-flow-2.json]
  unknowns: [full-repo validator run, marketplace.json registration, repeat-run variance, r4 edits untested]
  confidence: medium
  next: jail-py-toolkit
  approval_required: []
```
