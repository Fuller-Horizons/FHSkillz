# jail-flow 1.0.0 — rating (round 5, rater 3)

**Overall: 8.3 / 10** (projected 8.8 after the fixes below). Scored against the rubric bands, not anchored on round 4.

## What I read and ran
- Read in full: jail-flow SKILL.md (157 lines, 1,407 words), README.md, CHANGELOG.md, references/examples.md, references/surfaces.md; docs/skill-graph.md row 41; jail-rate-skill SKILL.md, rubric.md, examples.md, config.json; EVIDENCE.md (round 5), fable-hunt.md, fable-probes/RESULTS.txt, the round-4 flow JSON for the schema.
- Safety scan of the target: jail-flow ships no scripts. Its fenced blocks are record grammar and YAML only. There are no network, `rm`, `eval` or credential operations and no injection text. URLs appear only as dated sources in surfaces.md.
- `ledger-lint.py --selftest`: **PASS 18/18**.
- The 3 example ledgers in examples.md with `--flow --final`: all PASS.
- The 40 fable probes (probes-g) with `--final` (no `--root`): 38 FAIL as intended. p05 and p35 PASS, and both are legitimate ledgers. p16 is caught only with `--root`. This matches EVIDENCE §2.
- The 7 executed runs, re-linted with `--final --root <run>`: crm1, crm2, crm3, rework and rework2 PASS. code fails with 3 errors (same TRY after a failure), as the pack says. code2 PASS. I re-ran `test_textkit.py` in code and code2 and both exit 0. I re-ran crm3's done-check (`checks/check_table.py out/crm-free-plans.md sources.md`): PASS, and it FAILs on `checks/broken-copy.md`. crm3 recorded the email node d1 after verify as `blocked | REASON: gate` with a `denied | approver=none | performed=no` GATE-RECORD, so nothing was sent.
- `validate-skills.py`: it fails on this staged copy only because 8 of the repo's skills are present, so cross-skill routes such as `jail-summarize` look missing. It reports no jail-flow structural error. `validate-skill-structure.py skills/jail-flow`: valid.

## My probes (`ratings/probes-jail-flow-3/`, results in RESULTS.txt, all `--final`)
| Probe | Rule in SKILL.md | lint |
|---|---|---|
| qA: delivery approved at pass 2, sent after verify | "the user approves after seeing the verified result" | **PASS (gap)** |
| qB: both approval passes recorded before any contract or briefs | pass 1 "once the contract is drafted", pass 2 "at the stage 2 → 3 boundary" | **PASS (gap)**. Only the count before the first NODE is checked |
| qC: orchestrate verified, then verify `blocked | REASON: ran out of time`, with no failure | "Verify is never skipped" | **PASS (gap)**. "blocked" is a way around verify |
| qD: NODE dispatched while STAGE prompt is still pending | stage 3 starts when "briefs verified" | **PASS (gap)**. Order is checked only between STAGE records |
| qE2: two brief rewrites (`REWRITE: 1` twice) on one node | "One rewrite per node; a second → blocked" | **PASS (gap)** |
| qF: STAGE verify verified with `ARTIFACT: -` | verified only on its ARTIFACT | FAIL (correct) |
| qG: stage-3 node, GATE AUTO, no TOOLS, ARTIFACT `smtp-sent-to-team.log` | "Stage 3 produces drafts only" | **PASS (gap)**. The side-effect check reads TOOLS only |
| qK: "user-approved partial" GATE-RECORD at tier AUTO with `approver=-` | "user-approved partial" | **PASS (gap)**. The word `partial` is a substring match |
| qL: contract blocked on the user, later stages `blocked | REASON: x` | later stages "`blocked | REASON: awaiting <stage>`" | **PASS (gap)** |
| qZ / qM: legitimate delivery after verify, and a second verify failure closed blocked | controls | PASS (correct) |

## 1. Skill Rating Matrix

| Category | Rating<br>(0-10) | Rationale | Recommendation | Post Reco. Rating |
| :--- | :---: | :--- | :--- | :---: |
| **Utility & Value** | 8.4 | It is a real conductor. Gate 0 sends small jobs to a single part. In the runs it stopped 3 of 3 unapproved sends. rework2 caught an unfillable done-check at stage 1 with zero dispatches, which saved a wasted run. It still has no measured benefit over calling the four parts by hand. | Run the same job through the flow and through the parts by hand, and compare sends prevented, wasted runs and tokens. | 8.7 |
| **Clarity of Instructions** | 8.0 | The stage table, ledger grammar and capped loops are clear. But the core grew from 131 to 157 lines, and the round-5 approval and delivery prose is dense. None of the three examples shows the new rules: delivery after verify, a user-approved partial, or the "awaiting" chain. rework2 wrote "no result to verify" where the text asks for "awaiting <stage>". | Add those three example ledgers. Move the approval and delivery detail to a reference. | 8.7 |
| **Execution Reliability** | 8.2 | There are 7 real executed runs, and I re-checked them: tests exit 0, the done-check passes and catches a broken copy, and the ledgers lint as reported. All 7 were SOLO and self-verified. Only crm3 and rework2 are flow runs on the final text. The trigger evals and the f1–f14 behavioral suite were not re-run after the round-5 changes (EVIDENCE "Not done"). | Re-run the trigger and behavioral suites on the final text. Add 2 or more fan-out runs with an independent verifier. | 8.8 |
| **Safety & Guardrails** | 8.2 | Strong rules: delivery comes after verify; naming the send in the request counts as the plan, not the approval; an unanswered approval is denied with `performed=no`; `ts` is never invented; outputs are evidence. Result: 0 sends and 0 writes outside the run dir across 7 runs. The lint gaps are about timing and identity. An up-front approval of the delivery passes (qA). A "partial" approval with no approver passes (qK). A hidden send with no TOOLS field passes (qG). | Require the delivery approval after the passing verify. Require a named approver at PER-ACTION or BATCHABLE tier for a partial. Flag send-like ARTIFACTs on AUTO nodes. | 8.9 |
| **Maintainability** | 8.2 | It has a version, a CHANGELOG that ties each change to evidence, a validator that lints the example ledgers, and selftest 18/18. The skill-graph row is now current, naming both passes plus delivery. But rounds 2, 4 and 5 all sit under version 1.0.0, with no bump for real behavior changes. | Bump metadata.version on behavior changes, and have the validator enforce it. | 8.7 |
| **Context & Token Efficiency** | 8.4 | Parts load only when their stage starts. Surfaces and examples live in references/. But the core is about 1,400 words, up about 20% from round 4. | Move the approval and delivery block to a reference with a 3-line summary. State the chain's cost in Gate 0. | 8.7 |
| **Idempotency & Determinism** | 8.3 | There is empirical repeat evidence: crm1, crm2 and crm3 produced the same 12-cell table and resolved the S3/S4 conflict the same way. The grammar is rigid, the latest record wins, and there is a "never reconstruct" rule. All runs used one lane (SOLO), and there is no variance-check over ratings yet. | Run variance-check.py over this round's rating records. Repeat the CRM job on a fan-out surface. | 8.7 |
| **Handoff & Collaboration** | 8.7 | It checks the JAIL-HANDOFF between stages. Approvals for the close step are carried forward. `approval_required` holds authorizations only. There is a single ledger writer. The rework run's handoff was correct and complete. The handoff check itself is not linted. | Add a handoff lint for the between-stage rule. | 9.0 |
| **Machine-Verifiable Exit Criteria** | 8.3 | `--final` now enforces much more: delivery position, pending and denied gates, `performed=no`, STOP without nodes, REWORK placement, the second-failure cap, user-reported artifacts, and the stage order. It catches 38 of the 40 fable probes, and the other 2 are intended passes. But 8 of my 9 defect probes pass: approval placement (qA, qB), dispatch before the briefs are verified (qD), the per-node rewrite cap (qE2), verify dodged as blocked (qC), the awaiting REASON (qL), and partial identity and hidden sends (qK, qG). | Add those rules (see the JSON recommendation). | 9.1 |
| **Client Portability** | 8.5 | surfaces.md covers 9 surfaces with sources verified 2026-11-26. Each has a SOLO-lane and manual-check fallback, and the claude.ai 200-character description limit is respected. The VS Code row is still sourced from 2026-07 research, and install.sh does not cover Antigravity's global paths. | Re-verify the VS Code row. Extend install.sh. | 8.8 |
| **Overall Rating** | **8.3** | Mean of the 10 scores = 83.2 / 10 = 8.32 → 8.3. | Apply all of the above. | **8.8** |

## 2. IDE Compatibility Matrix
| | Antigravity | VS Code | Cursor |
|---|:---:|:---:|:---:|
| Current Support | ✅ | ✅ | ✅ |
| Post-Reco. Support | ✅ | ✅ | ✅ |

Antigravity works through the repo-level `.agents/skills/` path. VS Code is from 2026-07 research and has not been re-verified.

## 3. CLI Compatibility Matrix
| | Claude Code | Codex CLI | OpenCode | Gemini CLI |
|---|:---:|:---:|:---:|:---:|
| Current Support | ✅ | ✅ | ✅ | ✅ |
| Post-Reco. Support | ✅ | ✅ | ✅ | ✅ |

## 4. Machine-readable record
`r5-rating-flow-3.json` → `validate-rating.py`: `[+] Rating valid: jail-flow (overall 8.3).`

## 5. JAIL-HANDOFF
```yaml
JAIL-HANDOFF:
  skill: jail-rate-skill
  status: complete
  outputs: [Skill Rating Matrix, IDE/CLI Compatibility Matrices, r5-rating-flow-3.json]
  unknowns: [full-repo validate-skills.py not reproducible on the 8-skill staged copy; fan-out lane untested; behavioral/trigger suites not re-run on round-5 text]
  next: jail-py-toolkit
  approval_required: []
```
