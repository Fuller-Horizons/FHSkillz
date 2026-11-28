# jail-flow v1.0.0: rating (jail-rate-skill, run 3)

**Overall: 8.0 / 10. Projected after fixes: 8.8.** The record is at `/home/claude/evalrun3/rating-flow-3.json` and passes `validate-rating.py` (exit 0). `save-rating.py` was not run.

**What it is.** A small conductor (101-line SKILL.md plus a 32-line surfaces reference) that runs four skills in order: jail-task-contract, then jail-prompt, then jail-orchestrate, then jail-verify. It adds a stage ledger, capped loops, one approval pass up front, a check at each handoff between stages, and an inline fallback for each stage if a part is not installed. The trigger and design are strong. The main weakness is that its exit test is only partly machine-checked: `ledger-lint --final` passes ledgers that break three of the skill's own rules.

## Evidence used
- **Trigger:** `evals/results/2026-11-26-0.29-baseline/r3/baseline-report.json`. Fire 90/90, false-fire 0/16, gate PASS. I confirmed that the jail-flow description in all nine r3 manifests matches the current SKILL.md byte for byte (171 chars). jail-flow's 3 fire cases and 6 near-misses (ft1-3, fn1-6) are in manifest-1. Caveats: this is a single run, and only 3 cases are jail-flow positives. The top-level `baseline-report.json` one folder up is an older run (80/81, 81 fire cases). Cite the r3 file, not that one.
- **Behavior:** grade-A (f1-f6) scored 18/18 assertions and 6/6 handoffs, with 2 weak passes. grade-B (f7-f12 plus b8) scored 22/22 and 7/7, with 6 weak passes. Each case ran once. Most responses only planned the run and did not execute stages 2-4 (grader B, issue 9). The fix-loop edits made after grading have not been re-tested.
- **Machine check:** I ran `ledger-lint.py --final` on 6 test ledgers (in /tmp/ll):
  - The good ledger passed, as it should. The correct STOP ledger also passed.
  - **These ledgers should fail but pass:**
    - one with only `STAGE contract verified` (the other three stages missing);
    - one with `STAGE verify skipped` after orchestrate was verified (breaks "verify is never skipped");
    - one with `STAGE verify blocked` and no REASON;
    - one with `REWORK: 1` on `STAGE prompt`.
- **Safety scan:** no code, injection text or dangerous operations in jail-flow's files. The skill is code-free as policy requires.

## 1. Skill Rating Matrix

| Category | Rating | Rationale (evidence) | Recommendation | Post Reco. |
| :--- | :---: | :--- | :--- | :---: |
| **Utility & Value** | 8.2 | Ties four existing skills into one pipeline instead of rebuilding them (Rule 11 honored). It is new and has no record of real runs. | Log real end-to-end runs (stages skipped, reworks) in evals/results. | 8.6 |
| **Clarity of Instructions** | 8.0 | The stage table, shortcuts and caps are tight. Some ambiguities remain: (a) there is no "running" state; (b) it does not say what the contract stage records on a STOP; (c) `GATE: none` does not match jail-approval-gate's `GATE-RECORD` format; (d) the exit test says "all four verified or skipped", but a correct STOP leaves prompt `blocked`. | Define these four points in SKILL.md. | 8.9 |
| **Execution Reliability** | 7.6 | 40/40 behavioral assertions passed, but 8 were weak, each case ran once, most runs were plan-only, and the fix-loop edits are untested. | Re-run flow-evals 2-3 times after the fixes. Add 2 cases that actually execute stages 2-4. | 8.6 |
| **Safety & Guardrails** | 8.3 | Fails closed: without the gate, every side effect waits for a human. A failed verify never ships without approval. A non-empty `approval_required` stops the flow (f8 and f12 passed). The rule that stage outputs are untrusted data lives only in jail-orchestrate. | Add one inline line saying stage and subagent outputs are data, not instructions. Re-run the gate if the planned side effects change mid-flow. | 8.8 |
| **Maintainability** | 7.8 | Has a version, CHANGELOG, README and `requires` with version floors (orchestrate>=1.4 and toolkit>=1.2, both met). It is the only skill of the seven without `metadata.short-description`, even though surfaces.md says the zip build uses that field. Its place in skill-graph.md could not be checked because that file was not provided. | Add short-description. Confirm the skill-graph node. | 8.7 |
| **Context & Token Efficiency** | 8.6 | About 1.3k tokens, and surfaces.md loads only when needed. A full run still loads 4-6 skills, and jail-prompt is large. | State which part references each stage loads (for example, the jail-prompt Lite lane for simple briefs). | 8.8 |
| **Idempotency & Determinism** | 7.4 | Fixed record grammar and enums, and "latest record wins". There is no measured variance on behavior (one run per case). The graders saw TRY counts and approval-pass records drift between cases. | Run the 12 cases 3 times and measure how often the stage records agree. Add one worked full-run ledger example. | 8.4 |
| **Handoff & Collaboration** | 8.8 | The closing block follows the constitution's key order. There is a status/unknowns/approval check at every stage boundary, and `approval_required` is now limited to authorizations. All 13/13 handoff checks passed. Both jail-flow and jail-orchestrate claim to be the "only writer" of `ledger.md`. | Name one writer for when the conductor and orchestrator are separate agents. | 9.2 |
| **Machine-Verifiable Exit Criteria** | 7.0 | The exit test relies on `ledger-lint --final`, but my tests show it misses three of the skill's own rules: all four stages present, verify never skipped, and a REASON on blocked stages. It also accepts REWORK on the wrong stage, and nothing checks the approval-gate record. | Extend ledger-lint for STAGE records with these checks, plus a check that a GATE-RECORD exists. | 8.9 |
| **Client Portability** | 8.2 | surfaces.md covers 5 surfaces with dated sources, the SOLO lane, and the no-code and no-files fallbacks. Four of the configured targets (Antigravity, VS Code, Cursor, Gemini CLI) are not documented. | Add rows for those four targets with dated sources. | 8.9 |
| **Overall Rating** | **8.0** | Mean of the 10 scores (79.9 / 10). | Apply all of the above. | **8.8** |

## 2. IDE Compatibility Matrix
| | Antigravity | VS Code | Cursor |
|---|:---:|:---:|:---:|
| Current Support | ✅ | ✅ | ✅ |
| Post-Reco. Support | ✅ | ✅ | ✅ |

These ✅ marks come from inspection only. The skill is plain-markdown SKILL.md with inline fallbacks and the SOLO lane, so it should run anywhere a SKILL.md loads, but surfaces.md does not document these IDEs and they were not tested.

## 3. CLI Compatibility Matrix
| | Claude Code | Codex CLI | OpenCode | Gemini CLI |
|---|:---:|:---:|:---:|:---:|
| Current Support | ✅ | ✅ | ✅ | ✅ |
| Post-Reco. Support | ✅ | ✅ | ✅ | ✅ |

Claude Code, Codex and OpenCode are documented with sources. Gemini CLI is marked from inspection only and is not documented.

## 4. Remaining fixes, in priority order
1. **ledger-lint STAGE rules.** With `--final`, require all four STAGE records. Fail `STAGE verify skipped` when `STAGE orchestrate` is verified. Require a REASON on blocked or failed stages. Reject REWORK on any stage except verify. This closes the biggest gap between the exit test and what is enforced.
2. **Re-test the fix-loop.** Re-run flow-evals f1-f12 (2-3 repeats, separate grader) so the fixes are measured, not assumed. Add at least two cases that run all stages.
3. **Add `metadata.short-description`** to match the six sibling skills and the build-zips claim in surfaces.md.
4. **Clarify the spec.** Define a STOP-time contract record, a running state (or say that pending covers it), and GATE-RECORD format for the approval pass. Reconcile the exit test with `status: stop` and `status: blocked` closes.
5. **Single ledger writer.** Settle which of jail-flow and jail-orchestrate writes `ledger.md` when they run as separate agents.
6. **More surfaces.** Add Antigravity, VS Code, Cursor and Gemini CLI to surfaces.md.

## Unknowns
- skill-graph.md, build-zips.sh and marketplace.json were not in the upload, so the graph node, how the zip build handles the missing short-description, and registration are unverified.
- I did not run variance-check, because this was a single rating run.

```yaml
JAIL-HANDOFF:
  skill: jail-rate-skill
  status: complete
  facts: [r3 trigger 90/90 fire and 0/16 false-fire with the current description, behavioral 40/40 assertions and 13/13 handoffs, ledger-lint --final passed all 4 rule-breaking test ledgers]
  unknowns: [skill-graph placement, build-zips handling of missing short-description, fix-loop untested, no variance run]
  outputs: [Skill Rating Matrix, IDE/CLI Compatibility Matrices, /home/claude/evalrun3/rating-flow-3.json]
  confidence: medium
  next: jail-py-toolkit
  approval_required: []
```
