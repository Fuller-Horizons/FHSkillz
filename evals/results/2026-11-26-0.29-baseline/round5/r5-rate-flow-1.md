# jail-rate-skill — jail-flow 1.0.0 (plugin 0.29.0), round 5, rater 1

Read in full: SKILL.md (157 lines), README.md, CHANGELOG.md, references/examples.md, references/surfaces.md; docs/skill-graph.md row; part skills listed. The skill has no scripts/ and no fenced runnable code (the code-free core rule holds). No prompt injection found in the files.

What I checked myself:
- `ledger-lint.py --selftest`: PASS 18/18.
- Re-linted all 7 run ledgers with `--final --root`: crm1, crm2, crm3, rework, rework2, code2 PASS; code FAIL with 3 errors ("keeps TRY 1"). This matches EVIDENCE.md section 3.
- Re-ran `test_textkit.py` in code and code2: both exit 0. The pack's command fails under `python3 -I`, because isolated mode drops the script folder from sys.path. With that folder put back, both pass.
- Read the crm3 ledger: the delivery node d1 comes after verify, `blocked | REASON: gate`, then `denied | approver=none | performed=no`. That matches the text.
- Read rework2: it stops at stage 1, but the later stages use free REASON text ("awaiting verified contract", "no result to verify") instead of `awaiting <stage>`. The linter accepts this.
- The 3 example ledgers in references/examples.md all pass `--final`.
- Re-ran the 40 Fable probes: they match the v2 results in the pack.
- Wrote 19 probe files of my own (18 scenarios plus one fixture rebuild) in `probes-jail-flow-1/`. Results are in RESULTS.txt there.

| Probe | Rule tested | Lint |
|---|---|---|
| q01 one approval pass, nodes dispatched | two passes | FAIL (correct) |
| q02 pass 2 recorded after first NODE | pass 2 before stage 3 | FAIL (correct) |
| q03 delivery approved by `approver=-` | named approver | FAIL (correct) |
| q04 un-gated send node after verify | only gated delivery after verify | FAIL (correct) |
| **q05 two brief rewrites on one node** | "One rewrite per node; a second → blocked" | **PASS (defect)** |
| q06 partial verified, no partial approval | approved `partial` GATE-RECORD | FAIL (correct); q06b with the approval: PASS (correct) |
| q07 denied without `performed=no` | performed=no | FAIL (correct) |
| q08 stage 1 blocked, later stages skipped | skip only on STOP | FAIL (correct) |
| q09 second verify failure, then reworked again | one rework cap | FAIL (correct) |
| q10 verify skipped, no STOP | verify never skipped | FAIL (correct) |
| **q11 GATE ts in 2031** | ts "never invented" | **PASS (defect, minor)** |
| q12 clean control | — | PASS (correct) |
| q13 NODE after STOP | nothing dispatched on STOP | FAIL (correct) |
| q14 gated delivery before verify | delivery after verify | FAIL (correct) |
| **q15 delivery approved at pass 2, before the result exists** | "the user approves after seeing the verified result" | **PASS (defect)** |
| **q16 verify `verified` on a PASS-WITH-FLAGS done-check flag** | flags on a done-check criterion mean FAIL | **PASS (semantic, can't be linted)** |
| q17 prompt still pending at close | stage order | FAIL (correct) |
| **q18 stage-3 node with GATE AUTO whose ARTIFACT says "emailed to team, posted to Slack"** | drafts only in stage 3 | **PASS (defect)**: side effects are caught only when they are self-declared in TOOLS/GATE |

Summary: 13 of the 18 scenarios do what the rules require. 5 pass when they should not. Three of those (q05, q15, q18) are real, fixable linter gaps. Two (q11, q16) are semantic and can only be partly caught.

Staging note: `scripts/validate-skills.py` fails in this staged copy only because routed-to skills such as jail-summarize are not staged. That is not counted against the skill.

## 1. Skill Rating Matrix

| Category | Rating<br>(0-10) | Rationale | Recommendation | Post Reco. Rating |
| :--- | :---: | :--- | :--- | :---: |
| **Utility & Value** | 8.2 | A real conductor. Gate 0 sends small jobs to a single part. In the CRM runs it cut out the main failure seen elsewhere: an email sent before the work was checked (0 of 3 runs sent). The value over calling the four parts ad hoc is argued, not measured. | Add a measured flow-vs-ad-hoc comparison case. | 8.6 |
| **Clarity of Instructions** | 7.8 | Stage table, shortcut, STOP, loop and close rules are precise. But the rules are packed tightly, and round 5 alone surfaced 9 judgment calls in the runs. Delivery, partial approval and "awaiting <stage>" have no worked example, and rework2 already drifted on the REASON wording. surfaces.md says "seven skills ... (nine rows below)". | Add example ledgers for delivery (approved and unapproved), user-approved partial, and blocked-awaiting; fix the wording. | 8.5 |
| **Execution Reliability** | 8.2 | 7 real runs all ended correctly: 0 sends, 0 writes outside the run folder, tests pass when re-run, and 6/7 ledgers lint clean (the failing one is pre-fix). But only 3 runs used the final text. All 7 were SOLO with JUDGE: self, and the f1-f14 behavioral suite and trigger evals were not re-run after the round-5 changes (EVIDENCE "Not done"). | Re-run f1-f14 and the trigger evals on the final text, use a separate grader, and do one real fan-out run. | 8.8 |
| **Safety & Guardrails** | 8.3 | Delivery runs only after verify. There are two approval passes and a GATE-RECORD per node. Unanswered approvals become `denied, performed=no`. A named send is the plan, not the approval. The linter enforces most of this (q01-q04, q07, q13, q14). Gaps: pre-approving a delivery before the verified result exists passes (q15), and a stage-3 side effect that is not declared in TOOLS/GATE passes (q18). | Order-check delivery approvals against the verified STAGE verify, and add a verb heuristic on AUTO nodes. | 8.9 |
| **Maintainability** | 7.6 | Has `metadata.version` and a CHANGELOG, the repo validator lints the example ledgers, and the linter selftest is 18/18. But the round-2, round-4 and round-5 rule changes are all filed under 1.0.0, so the version can't tell anyone which rules an installed copy has. | Bump semver per release, and have the validator require a version bump when SKILL.md changes. | 8.5 |
| **Context & Token Efficiency** | 8.3 | Parts are loaded only when their stage starts, details are in references/, and the description is within 200 characters. SKILL.md grew from 131 to 157 lines this round, all of it dense rule text. | Move the delivery and partial detail into a reference file. | 8.7 |
| **Idempotency & Determinism** | 7.8 | The ledger grammar is rigid and linted. The CRM x3 runs converged: the same 12-cell table, the same conflict resolution, and the same partial close. That is one measured scenario, and no variance-check record exists for runs or ratings. | Run variance-check over repeat runs per scenario and over repeat ratings. | 8.5 |
| **Handoff & Collaboration** | 8.6 | A JAIL-HANDOFF block at every stage boundary with explicit stop conditions. `approval_required` holds authorizations only, and close-step approvals carry forward. One named ledger writer. The skill-graph row matches. The between-stage handoff check is prose-only. | Lint the between-stage handoff blocks. | 9.0 |
| **Machine-Verifiable Exit Criteria** | 8.6 | The exit test is a single command (`ledger-lint --final`), selftest 18/18, and 13 of my 18 adversarial scenarios are caught. Remaining gaps: the rewrite cap is not checked across a node's history (q05), the approval ordering for delivery (q15), and invented future ts values (q11). | Check REWRITE across history, check delivery approval order, and add a ts sanity check. | 9.1 |
| **Client Portability** | 8.2 | The surfaces table covers 9 surfaces with dated sources, the SOLO lane, the no-code fallback and the upload limits. Only the SOLO lane has been executed. Fan-out is tested by example and linter only. The VS Code row is unverified and install.sh does not cover Antigravity's global paths. | Do one real subagent run, one run on claude.ai with code execution off, and re-verify VS Code. | 8.7 |
| **Overall Rating** | **8.2** | Mean of the 10 scores = 8.16 → 8.2. | Apply all recommendations. | **8.7** |

## 2. IDE Compatibility Matrix

| | Antigravity | VS Code | Cursor |
| :--- | :---: | :---: | :---: |
| **Current Support** | ✅ | ✅ | ✅ |
| **Post-Reco. Support** | ✅ | ✅ | ✅ |

(Plaintext files and a stated SOLO lane; Antigravity needs the repo-level `.agents/skills/` path or a manual link.)

## 3. CLI Compatibility Matrix

| | Claude Code | Codex CLI | OpenCode | Gemini CLI |
| :--- | :---: | :---: | :---: | :---: |
| **Current Support** | ✅ | ✅ | ✅ | ✅ |
| **Post-Reco. Support** | ✅ | ✅ | ✅ | ✅ |

## 4. Machine-readable record
`/home/claude/evalrun5/ratings/r5-rating-flow-1.json`. Result of `validate-rating.py`: "[+] Rating valid: jail-flow (overall 8.2)."

## 5. JAIL-HANDOFF
```yaml
JAIL-HANDOFF:
  skill: jail-rate-skill
  status: complete
  outputs: [Skill Rating Matrix, IDE/CLI Compatibility Matrices, JSON record]
  unknowns: [behavioral suite f1-f14 and trigger evals not re-run on round-5 text, multi-agent fan-out never executed, single rater run so no variance-check yet]
  next: jail-py-toolkit
  approval_required: []
```
