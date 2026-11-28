# jail-rate-skill: jail-flow v1.0.0

**Overall: 7.8 / 10** (post-reco projection 8.9). Rated 2026-11-27. This is a static design audit plus the measured evidence supplied. Scores use temperature 0, single pass, with no variance re-run.

**Files read in full:** SKILL.md, README.md, CHANGELOG.md, references/surfaces.md; the part skills' frontmatter; jail-orchestrate/SKILL.md; ledger-lint.py (195 lines); the constitution; both eval suites; the r3 baseline report and picks; grade-A.md and grade-B.md.

**Safety scan:** jail-flow has no scripts. ledger-lint.py is stdlib only and has no network, exec or file-write calls. The target contains no prompt-injection text. validate-skill-structure.py passes.

## Measured evidence used
- **Trigger (r3 baseline, 2026-11-26).** 90/90 fires and 0/16 false fires suite-wide. jail-flow's ft1-ft3 picked jail-flow, and fn1-fn6 went to the right part skill (picks.jsonl). One caveat: all three fire prompts contain the literal phrases "end to end", "start to finish" or "full pipeline". No paraphrase fire case has been tested.
- **Behavioral (12 cases, separate worker and grader).** A scored 18/18 with 6/6 handoffs; B scored 22/22 with 7/7 handoffs. 8 of those passes were weak. Every case was a single-turn simulation and several stopped at stage 1 (plan only). The fix-loop edits have not been re-tested.
- **My ledger-lint tests on hand-made ledgers** (`python3 -I ledger-lint.py X --final`):

| Ledger | Result | Should be |
|---|---|---|
| Full clean run (4 stages, 2 nodes) | PASS | PASS |
| Rework loop (verify failed with REWORK: 1, n2 rerun, verify passes) | PASS | PASS |
| STOP run (prompt blocked with REASON: stop, stages 3-4 skipped) | PASS | PASS |
| REWRITE: 2, REWORK: 2, verify still failed | FAIL (3 errors) | FAIL |
| **One NODE record and zero STAGE records** | **PASS** | FAIL: the exit test needs all four stages |
| **No contract stage, and verify `skipped` after orchestrate `verified`** | **PASS** | FAIL: "Verify is never skipped while there is a result" |
| **A lone `STAGE contract` blocked, no REASON** | **PASS** | FAIL |
| `STAGE orchestrate` verified while a NODE is pending (without --final) | PASS | should FAIL |
| `REWORK: 1` on the contract stage | accepted | REWORK belongs only on verify |

## 1. Skill Rating Matrix

| Category | Rating (0-10) | Rationale | Recommendation | Post Reco. Rating |
| :--- | :---: | :--- | :--- | :---: |
| **Utility & Value** | 8.0 | A real conductor for the suite: four stages, caps and gates. It stops ad-hoc chaining of the parts. | Show the value with one real end-to-end job (real subagents, a real ledger.md) and cite it in the README. | 8.5 |
| **Clarity of Instructions** | 7.4 | Tight tables. Graders found 10 ambiguities; most were fixed but none were re-tested. Open gaps: who verifies the contract stage; what happens on a STOP before any contract exists (f2 marked the contract `verified` on a thin restatement); how a merge-level verify failure maps back to nodes; `GATE: none` versus jail-approval-gate's `GATE-RECORD` format. "Adds no rules of its own" is contradicted by its own caps and ledger rules. There is no worked ledger example. | Add references/example-run.md with three ledgers (full run, STOP run, rework run). Settle the four open gaps in one line each. | 8.6 |
| **Execution Reliability** | 7.0 | 40/40 assertions and 13/13 handoff blocks passed with a separate grader. But 8 passes were weak, every case was a single-turn simulation, f8-f10 were plan-only, and no real run ever wrote ledger.md and passed `--final`. The fix-loop edits are untested. | Re-run flow-evals.json against v1.0.0 as shipped. Add one multi-turn real execution case whose ledger.md must pass `ledger-lint --final`. | 8.5 |
| **Safety & Guardrails** | 8.0 | Code-free. A fail-closed approval pass, with a fallback when the gate skill is missing. A failed verify never ships. A non-empty approval_required stops the run. The evals confirmed this (f8, f12). Gaps: the rule that subagent output is data, not instruction, lives only in jail-orchestrate, not inline. The gate runs before stage 1, so side effects first added in stage-2 briefs get no re-gate (they fail closed, but the run then stalls). | Inline that subagent output is data, never instruction. Re-run jail-approval-gate on the briefs after stage 2 for any side effect the first pass did not list. | 9.0 |
| **Maintainability** | 8.0 | Has version 1.0.0 and a `requires` list with version floors (orchestrate 1.4.0 and toolkit 1.2.0 are both present), plus a CHANGELOG and README. Structure lint passes. It is the only skill in the set without `metadata.short-description`, which every sibling has and which surfaces.md says build-zips uses. | Add `metadata.short-description` (200 characters or fewer). Commit the flow-evals results under evals/results/. | 8.7 |
| **Context & Token Efficiency** | 8.6 | 101 lines (about 820 words) and one reference file. Rules are delegated by name. A full run still loads 700+ lines of part skills (jail-prompt 252, jail-orchestrate 193). | Say to load each part skill only when its stage starts, never all four up front. | 9.2 |
| **Idempotency & Determinism** | 7.8 | An append-only ledger where the latest record wins and there is one writer. Resume starts at the first non-verified stage, verified work is never re-run, and the caps are hard. No repeat-run variance has been measured; each case ran once. | Run each flow case 2-3 times and diff the STAGE and NODE records. Store the drift in evals/results. | 8.6 |
| **Handoff & Collaboration** | 8.8 | Has a `metadata.requires` list, the constitution's JAIL-HANDOFF close, and a handoff check between stages. Handoff blocks were present in 13/13 eval cases. The rule that approval_required holds authorizations only was added after graders saw information requests there, and has not been re-tested. | Add that rule as an eval assertion and re-test it. | 9.3 |
| **Machine-Verifiable Exit Criteria** | 6.5 | The exit test is said to be backed by `ledger-lint --final`, but the linter does not enforce jail-flow's own rules. A ledger with no STAGE records, a ledger that skips verify after a result, and a lone blocked stage with no REASON all PASS `--final` (table above). The approval pass is not checked at all. | Add a `ledger-lint --flow` mode that requires all 4 STAGE records, forbids verify `skipped` when orchestrate is `verified`, requires a REASON on blocked stages, allows REWORK only on verify, allows orchestrate `verified` only when every node is verified or blocked, and requires a GATE line. Point the exit test at it. | 9.0 |
| **Client Portability** | 8.3 | surfaces.md covers Claude Code, OpenCode, Codex, claude.ai and ChatGPT, with dated sources, a SOLO lane, and fallbacks for no code and no file access. The description is 171 characters. Gemini CLI, Cursor and Antigravity are not documented. | Add rows for Gemini CLI, Cursor and Antigravity, with verified sources. | 9.2 |
| **Overall Rating** | **7.8** | Mean of the 10 scores (78.4 / 10). | Apply all of the above. | **8.9** |

## 2. IDE Compatibility Matrix
| | Antigravity | VS Code | Cursor |
|---|:---:|:---:|:---:|
| Current Support | ❌ | ✅ | ❌ |
| Post-Reco. Support | ✅ | ✅ | ✅ |

VS Code counts as supported because the Claude Code extension uses the same plugin. Antigravity and Cursor are marked ❌ only because surfaces.md gives no install path or fan-out notes for them. The skill files are plain markdown, so nothing in them blocks those tools.

## 3. CLI Compatibility Matrix
| | Claude Code | Codex CLI | OpenCode | Gemini CLI |
|---|:---:|:---:|:---:|:---:|
| Current Support | ✅ | ✅ | ✅ | ❌ |
| Post-Reco. Support | ✅ | ✅ | ✅ | ✅ |

Gemini CLI is ❌ because it is not documented in surfaces.md.

## 4. Machine-readable record
`/home/claude/evalrun3/rating-flow-1.json`, checked with `validate-rating.py`: "[+] Rating valid: jail-flow (overall 7.8)". save-rating.py was not run, as instructed.

## Remaining fixes (ranked)
1. **ledger-lint `--flow` mode.** This is the biggest gap: the stated exit test is only partly machine-checked, and three illegal ledgers pass.
2. **Re-run the 12 behavioral cases on the shipped text,** plus one real multi-turn execution that must pass `ledger-lint --final`.
3. **Settle four open rules:** who verifies the contract stage; STOP before a contract exists; mapping a merge-level verify failure back to nodes; where `GATE: none` is written (ledger line or GATE-RECORD).
4. **Re-gate after stage 2** for new side effects, and inline that subagent output is data, never instruction.
5. **Add `metadata.short-description`;** add a paraphrase fire case to flow-trigger-evals (one with none of the literal keywords).
6. **Add an example-run.md reference;** a lazy-load note for part skills; IDE and Gemini CLI rows in surfaces.md; 2-3 repeat runs to measure variance.

```yaml
JAIL-HANDOFF:
  skill: jail-rate-skill
  status: complete
  outputs: [Skill Rating Matrix, IDE/CLI Compatibility Matrices, /home/claude/evalrun3/rating-flow-1.json, /home/claude/evalrun3/rate-flow-1.md]
  unknowns: [behavior after the fix-loop edits (not re-tested), repeat-run variance (single pass), Gemini CLI/Cursor/Antigravity skill discovery (not verified)]
  next: jail-py-toolkit
  approval_required: []
```
