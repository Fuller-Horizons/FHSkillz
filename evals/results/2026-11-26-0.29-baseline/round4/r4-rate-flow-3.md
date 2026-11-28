# jail-flow 1.0.0: independent rating (round 4, run 3)

**Overall: 8.6 / 10. Projected after fixes: 9.0.** Previous ratings were 7.8, 7.8 and 8.0, so this is a gain of 0.6.

- Record: `/home/claude/evalrun4/rating-flow-3.json`. `validate-rating.py` printed "[+] Rating valid: jail-flow (overall 8.6)" and exited 0.
- `save-rating.py` was not run.
- Method: static audit plus the measured evidence. Temperature 0, single pass, no variance re-run.

## Evidence used
- **Files read:** SKILL.md (131 lines, about 1,150 words), README, CHANGELOG, references/examples.md and references/surfaces.md. All were read in full, since none is over 300 lines.
- **Code scan:** the skill contains no code, so nothing was found or run.
- **Prompt injection:** none found in the skill text.
- **Trigger accuracy (measured):** from r4 baseline-report.json:
  - Repo-wide: 92/92 fire and 0/18 false-fire.
  - jail-flow: 5/5 fire cases (2 reworded) and 8/8 near-misses correct. This includes the "end-to-end tests" and "data pipeline" wording traps.
  - The description is 171 characters, under the 200-character upload cap.
- **Behavior (measured):** 50/51 assertions, 17/17 lints and 17/17 handoffs, graded by separate subagents.
  - 11 of the passes were weak.
  - The one fail was f6: REWORK was not recorded.
  - f13 is the only fully executed run.
  - Several cases (f1, f4, f9, f10) stopped at stage 1 on missing inputs, so stages 2-4 only exist as plans in those cases.
  - The five r4 fix-loop edits have not been re-tested.
- **ledger-lint:**
  - `--selftest` passes 7/7.
  - All 3 example ledgers in examples.md pass `--flow --final`.
- **My 10 adversarial probes:**
  - 8 FAIL, as they should. These cover: no GATE-RECORD, verify skipped after a result, REWORK on the wrong stage, verified after two verify failures, orchestrate verified with no nodes, orchestrate verified with a node blocked, orchestrate verified during a STOP, and a final ledger still on `failed`.
  - 2 PASS:
    - **reworknoflag:** verify fails, a rework runs, then verify is verified, and no `REWORK: 1` is recorded anywhere. This is a real gap. It is the same miss f6 made.
    - **userrep:** a contract with `ARTIFACT: user-reported: …` is marked verified. This is acceptable, but nothing machine-checks that verify opened it.
- **Repo validator:** it fails on this upload only because the upload holds 7 of the 27 skills (for example, "routes to 'jail-summarize', which is not a skill in this repo"). This is an artifact of the partial upload, not a defect in jail-flow.

## Prior fixes now done
All of these are now in place:
- Gate 0 (Rule 11)
- Loading each part only at its stage
- A second approval pass at the stage 2→3 boundary, in the exact `GATE-RECORD` format with `action=none`
- One named ledger writer
- Stage output treated as data
- A whole-result verify failure maps to the merge node
- A STOP marks every unfinished stage skipped
- A `--flow` lint mode that catches every probe from rounds 1-3
- Linted example ledgers
- 9 surface rows with dated sources
- `metadata.short-description`
- An executed end-to-end run (f13)
- The suite re-run on the shipped text

Still open:
- Variance runs
- Re-testing the r4 edits

## 1. Skill Rating Matrix

| Category | Rating | Rationale | Recommendation | Post Reco. |
| :--- | :---: | :--- | :--- | :---: |
| **Utility & Value** | 8.5 | A real conductor over four existing parts, with a Gate 0 that sends small jobs to the single part. Trigger is measured perfect. Only one real executed run exists. | Log 2-3 more executed runs (not ones blocked at stage 1) in evals/results. | 8.8 |
| **Clarity of Instructions** | 8.5 | Tight stage table, shortcuts, STOP and caps. The r4 fix created a contradiction: SKILL.md puts `REWORK: 1` "on the failed STAGE verify record that starts the rework", but examples.md #3 has it on the final *verified* record and not on the failed one. | Pick one placement and make the example match. | 9.0 |
| **Execution Reliability** | 8.3 | 50/51 assertions, lint 17/17, f13 fully executed. But 11 passes were weak, 4 cases never got past stage 1, f13's artifacts point back into the chat itself, and the r4 edits are untested. | Re-run on the r4 text with supplied inputs so stages 2-4 execute. Add a second executed run with real file artifacts. | 8.9 |
| **Safety & Guardrails** | 8.8 | No code. Two fail-closed approval passes. Stage output is data. A failed verify never ships. A non-empty approval_required stops the run. It never reconstructs a ledger. User-reported state is labeled. | Have the lint flag user-reported artifacts that no verify record follows. | 9.1 |
| **Maintainability** | 8.5 | Has version 1.0.0, a `requires` list with floors, CHANGELOG, short-description, and examples linted on every release. The docs/skill-graph.md row is stale: it says the gate runs "once, up front", but it now runs twice. | Update the skill-graph row. | 8.9 |
| **Context & Token Efficiency** | 8.8 | About 1.5k tokens. Parts load only at their stage. Surfaces and examples live in references. A full run still loads all four parts. | Name each part's lean lane for small jobs. | 9.1 |
| **Idempotency & Determinism** | 8.0 | Fixed record grammar. Latest record wins. Resume starts at the first open stage. No back-filling. Caps are now enforced from history (the double-fail probe is caught). No repeat-run variance has been measured. | Run variance-check on 2-3 repeats of f1, f6, f11 and f13. | 8.7 |
| **Handoff & Collaboration** | 9.0 | Uses the constitution envelope, checks handoffs between stages, limits approval_required to authorizations, declares `requires`, and names one ledger writer. 17/17 handoffs measured. | State the required input for `next: jail-summarize`. | 9.2 |
| **Machine-Verifiable Exit Criteria** | 8.7 | `--flow --final` enforces all four stages, a GATE-RECORD, the verify-never-skipped rule, REWORK on verify only, the cap from history, and node/stage consistency. Self-test passes 7/7. The reworknoflag probe still PASSES. | Fail the lint when a failed verify is followed by a verified one with no REWORK. Add it to the self-test. | 9.2 |
| **Client Portability** | 8.7 | 9 surface rows with dated sources, a SOLO lane, and fallbacks for no code and no files. The VS Code row is "not re-verified". install.sh misses Antigravity's global paths. | Re-verify VS Code and extend install.sh. | 9.0 |
| **Overall Rating** | **8.6** | Mean of the 10 scores (85.8 / 10). | Apply all of the above. | **9.0** |

## 2. IDE Compatibility Matrix

| | Antigravity | VS Code | Cursor |
| :--- | :---: | :---: | :---: |
| Current Support | ✅ | ✅ | ✅ |
| Post-Reco. Support | ✅ | ✅ | ✅ |

The skill is plaintext and instruction-only, so all three IDEs run it in the SOLO lane. Fan-out on these IDEs is not confirmed, and the VS Code row in surfaces.md is not re-verified.

## 3. CLI Compatibility Matrix

| | Claude Code | Codex CLI | OpenCode | Gemini CLI |
| :--- | :---: | :---: | :---: | :---: |
| Current Support | ✅ | ✅ | ✅ | ✅ |
| Post-Reco. Support | ✅ | ✅ | ✅ | ✅ |

## 4. Remaining fixes (ranked)
1. **Fix the REWORK contradiction** between the SKILL.md Loops section and examples.md #3. Then make ledger-lint `--flow` fail on a verify failure followed by a pass with no `REWORK: 1`. This closes the f6 miss and the reworknoflag probe by machine.
2. **Re-test the r4 fix-loop edits** on the current text. Give the stage-1-blocked cases (f1, f4, f9, f10) their inputs so stages 2-4 actually run. Add a second executed run whose ARTIFACTs are real files.
3. **Measure variance:** 2-3 repeats of f1, f6, f11 and f13, checked with variance-check. Store the result in evals/results.
4. **Update the docs/skill-graph.md row** for jail-flow. It says the gate runs "once, up front"; it now runs twice, at the start and at the stage 2→3 boundary.
5. **Small items:**
   - A lint warning for unverified user-reported artifacts
   - The required input for `next: jail-summarize`
   - The lean lanes of each part
   - Re-verifying VS Code
   - Antigravity paths in install.sh

## 5. JAIL-HANDOFF
```yaml
JAIL-HANDOFF:
  skill: jail-rate-skill
  status: complete
  outputs: [Skill Rating Matrix, IDE/CLI Compatibility Matrices, JSON record /home/claude/evalrun4/rating-flow-3.json (validated)]
  unknowns: [r4 fix-loop edits not re-tested, no repeat-run variance, VS Code discovery not re-verified, full-repo validator result (upload is a 7-skill subset)]
  next: jail-py-toolkit
  approval_required: []
```
