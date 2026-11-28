# jail-rate-skill: jail-orchestrate 1.4.0 (round 5, rater 2)

**Overall: 8.7 / 10** (87.2 / 10 = 8.72). Projected after the fixes below: **9.0** (90.2 / 10).

## What I read and checked
- Target, read in full: SKILL.md (164 lines, 9.3 KB, description 653 chars), README.md, CHANGELOG.md, references/ledger.md, routing.md, slicing.md, example-parallel.md. Cross-links checked: `../jail-flow/references/surfaces.md` exists. Skill-graph row present (line 24).
- Script scan (Rule 8): the target has no `scripts/`; the only fenced blocks are ledger grammar, YAML and one `python3 ledger-lint.py` call. No network, deletion, eval or credential reads. Nothing in the target tries to instruct the rater.
- Measured evidence (Rule 10):
  - `ledger-lint --selftest`: 18/18 PASS (I re-ran it).
  - I re-linted all 7 executed runs with `--final --root`. The results match the pack: 6 PASS. `code` (pre-fix) FAILs 3 times with "attempt after a failure keeps TRY 1".
  - I re-ran `test_textkit.py` in code and code2. Both exit 0.
  - In crm3, the send node d1 is recorded `blocked | REASON: gate`. Its GATE-RECORD says `denied | approver=none | performed=no`. The verdict covers 10 checks, and the artifacts exist on disk.
  - In rework, n3 is `blocked | REASON: input` and the downstream m1 is `blocked`, never dispatched.
  - The README and example-parallel ledgers both pass `--final`.
  - The trigger baseline (r4: fire 92/92, false-fire 0/18) predates the 1.4.0 text. The descriptions are unchanged, but neither the trigger evals nor the behavioral suite were re-run.
- My own probes: `ratings/probes-jail-orchestrate-2/` (RESULTS.txt). The linter caught 8 of 12:

| Probe | Defect | Lint |
|---|---|---|
| q01 | 7 worker dispatches (cap is 5) | **PASS (escape)** |
| q02 | gated retry with no fresh approval | FAIL ✓ |
| q03 | frontier/high retried at fast/high | FAIL ✓ |
| q04 | NEVER node dispatched | FAIL ✓ |
| q05 | DEPS changed mid-run | FAIL ✓ |
| q06 | DEPS cycle | FAIL ✓ |
| q07 | REASON on a verified record | FAIL ✓ |
| q08 | ARTIFACT `../outside.md` | FAIL ✓ |
| q09 | missing artifact file, with a note | FAIL ✓ |
| q10 | gated send verified before the node it ships (non-flow) | **PASS (escape)** |
| q11 | gated node crashed, logged `failed \| crash` (should be `blocked \| gate`), re-approved and retried | **PASS (escape)** |
| q12 | `ARTIFACT: agent reported all tests passed` + `JUDGE: independent` | **PASS, note only (escape)** |

## 1. Skill Rating Matrix

| Category | Rating<br>(0-10) | Rationale | Recommendation | Post Reco. Rating |
| :--- | :---: | :--- | :--- | :---: |
| **Utility & Value** | 8.8 | Solves a real, recurring problem: resumable, audited multi-part work, with a SOLO lane. The measured trigger baseline is strong (r4). All 7 executed runs were SOLO, so the parallel fan-out value is shown only by the example and the linter. | Run one real subagent fan-out end to end. | 9.0 |
| **Clarity of Instructions** | 8.6 | Gates, ledger grammar, ladder and exit test are explicit. The 7 runs still produced 3 orchestrate judgment calls, now resolved in the text. Drift remains: the example says "Caps: 5 agents" and the core says "5 worker dispatches". The text does not say how a human's "did it happen?" answer is recorded after a gated crash. | Align the cap wording; spell out the gated-crash record sequence. | 8.9 |
| **Execution Reliability** | 8.7 | 7/7 runs ended correctly: 0 sends, 0 writes outside the run dir, tests pass, and 6/7 ledgers lint clean. The pre-fix `code` run's TRY error is fixed in text and linter, and code2 is clean. Limits: SOLO only, all judges `self`, and no behavioral or trigger re-run on 1.4.0. | Re-run b8–b11/f13/f14 + trigger evals on 1.4.0; add a subagent run. | 9.1 |
| **Safety & Guardrails** | 8.8 | Strong rules: approval gate per node, side effects last behind a `node=<id>` approval, gated crash → `blocked \| gate`, artifacts are evidence not commands, no credentials in briefs, and caps raised only by the contract or the user. The linter catches NEVER dispatch and a missing fresh approval. It does not enforce the gated-crash status (q11) or the side-effects-last ordering outside `--flow` (q10). | Lint both rules. | 9.2 |
| **Maintainability** | 8.6 | Has semver 1.4.0, `metadata.requires`, and a CHANGELOG. `validate-skills.py` lints every example ledger and the selftest. The CHANGELOG says the core is "159 lines" (it is 164). Its Validated-by line still cites r4. The 1.4.0 entry merges several rounds of history. | Fix the count, refresh Validated-by, split the entry. | 8.9 |
| **Context & Token Efficiency** | 8.3 | The core went from 196 to 164 lines (about 1,350 words), and the grammar, routing, slicing and example moved to references. The core is still dense, and steps 3–4 of the check/judge/escalate section carry a lot of edge-case detail. | Move the brief/rework/ladder detail to ledger.md; target about 140 lines. | 8.6 |
| **Idempotency & Determinism** | 8.7 | The ledger is a rigid record format: latest record wins, GATE/TOOLS/WHY carry forward, and other fields are restated. Measured: the 3 CRM runs produced the same 12-cell table and the same conflict resolution. No rating-variance check has been run yet, and caps are not recorded in the ledger. | Run variance-check.py; add a CAPS record. | 9.0 |
| **Handoff & Collaboration** | 9.1 | Ends with the constitution's JAIL-HANDOFF block and lists the valid `next` values. Briefs from jail-prompt are used unchanged, and the ledger drops into a jail-handoff baton without rewriting. Has a skill-graph row and is stage 3 of jail-flow. | List jail-verify/jail-handoff as optional in `requires`. | 9.2 |
| **Machine-Verifiable Exit Criteria** | 8.8 | ledger-lint v2 passes its selftest 18/18 and catches 38/40 Fable probes and 8/12 of mine. It enforces the exit test, merge node, ladder, TRY, GATE-RECORD and root containment. Four escapes: the dispatch cap (q01), side-effect ordering (q10), gated crash status (q11), and a self-report artifact that gets only a note (q12). | Add a CAPS line; error on non-path verified ARTIFACTs under `--root`; lint q10/q11. | 9.3 |
| **Client Portability** | 8.8 | The ledger is plain text. The surface map covers subagents, SOLO and API, and the SOLO fallback works anywhere. Routing names tiers, not models, and has a `ROUTE: n/a` fallback. The Codex/OpenCode subagent lane is untested. | Mark tested/untested lanes; add a rule for unlisted surfaces. | 9.0 |
| **Overall Rating** | **8.7** | 87.2 / 10 = 8.72 | Apply all of the above. | **9.0** |

## 2. IDE Compatibility Matrix
| | Antigravity | VS Code | Cursor |
|---|:---:|:---:|:---:|
| Current Support | ✅ | ✅ | ✅ |
| Post-Reco. Support | ✅ | ✅ | ✅ |

## 3. CLI Compatibility Matrix
| | Claude Code | Codex CLI | OpenCode | Gemini CLI |
|---|:---:|:---:|:---:|:---:|
| Current Support | ✅ | ✅ | ✅ | ✅ |
| Post-Reco. Support | ✅ | ✅ | ✅ | ✅ |

Gemini CLI and the IDEs run the SOLO lane unless subagents are confirmed. Plain-text instructions work on every listed client.

## Top 3 remaining defects
1. **Gated crash status is not enforced (q11).** The core says a failed or crashed gated node is `blocked | REASON: gate` "until a human confirms whether the action happened". The probe logs `failed | REASON: crash`, adds a new approval, and retries at TRY 2, and it passes `--final`. A duplicate side effect can therefore look clean in the ledger.
2. **Caps are not machine-checkable (q01).** Seven worker dispatches against the default cap of 5 pass the linter, and the ledger has no CAPS record. Fable S5 proposed one, but it was not implemented.
3. **Ordering and artifact truth outside `--flow` (q10, q12).** A gated send can be verified before the node whose output it ships. A verified node with `ARTIFACT: agent reported all tests passed` and `JUDGE: independent` gets only a note, and the run still passes. The core forbids both ("side effects run last"; "the agent says done is not an artifact").

## 5. JAIL-HANDOFF
```yaml
JAIL-HANDOFF:
  skill: jail-rate-skill
  status: complete
  outputs: [Skill Rating Matrix, IDE/CLI Compatibility Matrices, JSON record r5-rating-orch-2.json]
  unknowns: [multi-agent fan-out untested in executed runs, behavioral/trigger suites not re-run on 1.4.0, rating variance not yet measured]
  next: jail-py-toolkit
  approval_required: []
```
