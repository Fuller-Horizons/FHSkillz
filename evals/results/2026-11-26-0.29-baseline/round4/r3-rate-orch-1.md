# jail-rate-skill: jail-orchestrate v1.4.0 (final text) — independent rating 1

**Overall: 8.6 / 10** (series: 7.3 → 7.7 → 7.9 → 8.4 → **8.6**). Projected after fixes: **9.0** (89.9 / 10).

## Evidence used
- **Trigger (measured):** `evals/results/2026-11-26-0.29-baseline/r3/baseline-report.json`: fire 90/90, false-fire 0/16, gate_95_5 PASS (current 653-char description). The no-fire set is still small (16).
- **Behavior (measured, independent graders):** `grade-v3.md` gave b8–b11 12/12 plus 4/4 handoff on earlier text. On near-final text, b8 re-run (`grade-B.md`) gave 4/4, including `REASON: no-artifact`, with handoff PASS. The b8 note about asking for approval of the capped retry is now covered by L92 ("needs no user approval").
- **Run by me:**
  - `ledger-lint.py references/example-parallel.md --final` → PASS, 5 nodes, exit test met.
  - `ledger-lint.py README.md` → **FAIL, 3 errors** (N1–N3 missing DEPS).
  - `validate-rating.py` on this record → valid.
- **Repo limits:**
  - Description is 653 chars, under the 1024 cap. `short-description` is 175, under the 200 cap for zips.
  - No line cap. desc-check and handoff-lint were not applied (not in this repo).
- **Safety scan:** the skill folder has no code and no injection text. The companion `ledger-lint.py` was grepped and uses stdlib only (argparse/re/sys). It reads one file and makes no network calls, exec or writes.
- **Not measured:** rating variance on repeat runs.

## Fixes asked for by the 8.4 rating: status
| Fix | Status |
|---|---|
| Resume skips verified + user-pending blocked; latest record wins | **Done** (L103–106) |
| Brief reruns vs TRY cap | **Done**: rerun resets TRY to 0 (L92). This creates a new gap, see defect 3 |
| `ARTIFACT: -` on pending | **Done** (L93) |
| Ledger lint in jail-py-toolkit + manual fallback | **Done** (L107–110). The parallel example passes `--final` |
| Single writer of ledger.md; GATE/TOOLS fields | **Done** (L96, L103–104) |
| Exit test allows `status: partial` | **Done** (L160–161) |
| CHANGELOG cites validating runs | **Done but stale**: it cites r2 81/81. Current is r3 90/90, and the b8 re-run is not cited |
| Worked PARALLEL example | **Done** (`references/example-parallel.md`) |
| List valid `next` values | **Done** (L173) |
| Re-run b8 for `REASON: no-artifact` | **Done** (grade-B 4/4) |
| Move grammar/Gotchas to references (context) | **Not done**: core grew 179 → 193 lines |
| variance-check on repeat ratings | **Not done** |

## New defects found in this pass
1. **The README example breaks the mandatory grammar.** Its N1–N3 records omit DEPS, which L95 says is mandatory. The skill's own linter fails it (3 errors, exit 1). This is the first ledger a user sees. It also says "26-skill repo", but the baseline covers 27.
2. **The frontier-reason rule can't be met inside the grammar.**
   - L76–77 say "Every frontier start needs a one-line reason **in the ledger**".
   - The record has no field for it, and REASON is barred on pending/verified (L94; ledger-lint errors on it).
   - The parallel example puts the reason in the Plan prose, not the ledger.
   - Measured: the f9 grader noted "reason is logged, but no reason appears in the ledger".
3. **Brief rewrites have no limit in the standalone skill.** Each brief fix resets TRY to 0 (L92), so fail → brief → retry → fail → brief… can loop with no limit. The cap (`REWRITE: 1`) exists only in jail-flow. ledger-lint already validates REWRITE, but SKILL.md never mentions it.
4. **Approval holds have no valid record.**
   - A node waiting on a per-action human yes (Gate 2, L54–56) cannot be logged correctly.
   - As `blocked` it needs a REASON, and the enum check|judge|crash|no-artifact|brief has no fit.
   - As `pending` it fails `--final`.
5. **Minor gaps:**
   - "record `judge: self`" (L132) has no record field.
   - On resume, the status of a node that was in flight at the crash (pending, TRY ≥ 1, no result) is implied by L138 but never stated.
   - The surface map does not cover Gemini CLI, which is a configured target.

## 1. Skill Rating Matrix
| Category | Rating | Rationale (evidence) | Recommendation | Post |
|---|:-:|---|---|:-:|
| **Utility & Value** | 8.8 | SOLO and parallel lanes, routing, check→judge→escalate, evidence merge, worked parallel example. Measured r3 90/90 fire, 0/16 false-fire, including the jail-flow near-misses fn3/fn5. | Widen the no-fire set beyond 16 (more jail-flow/plan/council near-misses). | 9.0 |
| **Clarity of Instructions** | 8.7 | All four 8.4 defects are fixed. Defects 2, 4 and 5 remain: rules that point at fields the grammar doesn't have. | Add an optional `WHY:` field for frontier starts, a `REASON: gate` for approval holds, and a field for `judge: self`. | 9.1 |
| **Execution Reliability** | 9.0 | Graders gave 12/12 plus b8 re-run 4/4, including no-artifact. The parallel example passes ledger-lint --final. The README example fails lint (defect 1). | Add DEPS to the README N1–N3 records (`-`, `N1`, `N2`). | 9.2 |
| **Safety & Guardrails** | 8.8 | Approval gate before dispatch with a human-wait fallback, least privilege, no credentials in briefs, subagent output as data, sole writer, GATE/TOOLS fields, escalation never widens authority. No injection text. Gap: approval holds can't be recorded (defect 4). | Add `REASON: gate` and count it as "surfaced" in the exit test. | 9.1 |
| **Maintainability** | 8.5 | Semver, versions match across README/CHANGELOG, detailed fix-loop changelog, dated routing table with a staleness note. The validation line cites a superseded run (r2). Example drift is caught only when someone runs the linter by hand. | Cite r3 90/90 and the b8 re-run. Have the repo validator ledger-lint the NODE lines in skill READMEs/references. | 9.0 |
| **Context & Token Efficiency** | 7.9 | The core is 193 lines / 11.4 KB, loaded on every run, and grew again (179 → 193). The record-grammar paragraph (L87–98) is now the densest block in the file. | Move the full grammar and route rules to `references/ledger.md`. Keep a 3-line inline summary and the "verified needs ARTIFACT" rule inline. | 8.4 |
| **Idempotency & Determinism** | 8.3 | Resume, latest-wins, append-only ledger, never re-run verified, TRY dispatch semantics all fixed. But brief rewrites have no limit (defect 3), the in-flight-at-crash state is implicit, and variance is unmeasured. | Adopt `REWRITE: 1` in SKILL.md. State that on resume an in-flight node is logged `failed \| REASON: crash` first. Run variance-check on 2–3 repeat ratings. | 8.9 |
| **Handoff & Collaboration** | 9.0 | Inline constitution block, valid `next` values listed, conforming handoffs measured 4/4 + 7/7, ledger compatible with jail-handoff, jail-prompt briefs used unrewritten, brief-defect return path. Fields drift from jail-flow (REWRITE, `GATE: none`). | Align record fields with jail-flow. | 9.2 |
| **Machine-Verifiable Exit Criteria** | 8.8 | ledger-lint exists and checks verified-needs-artifact, TRY 0..2, DEPS order/cycles, REASON enum, and the `--final` exit test. Manual fallback stated. The lint can't check the frontier-reason rule, and nothing lints the README example. | Lint frontier records for a reason field and lint skill examples. | 9.2 |
| **Client Portability** | 8.6 | Plain markdown, surface map (subagents / SOLO / API), `ROUTE: n/a`, the ledger goes into the handoff when there is no file access, stable tiers with example model families. Gemini CLI isn't on the map. | Add one line: classify any unlisted surface by the subagent test. | 8.8 |
| **Overall** | **8.6** | 86.4 / 10 = 8.64 | Apply all of the above. | **9.0** |

## 2. IDE Compatibility Matrix
| | Antigravity | VS Code | Cursor |
|---|:-:|:-:|:-:|
| Current Support | ✅ | ✅ | ✅ |
| Post-Reco. Support | ✅ | ✅ | ✅ |

## 3. CLI Compatibility Matrix
| | Claude Code | Codex CLI | OpenCode | Gemini CLI |
|---|:-:|:-:|:-:|:-:|
| Current Support | ✅ | ✅ | ✅ | ✅ |
| Post-Reco. Support | ✅ | ✅ | ✅ | ✅ |

The core is instruction-only, and every surface has a working SOLO fallback. Gemini CLI works today but is not named in the surface map.

## 4. Remaining fixes (ranked)
1. **README example: add DEPS to N1–N3** so it passes ledger-lint. This is a one-line-each edit to a user-facing artifact.
2. **Close the grammar gaps:**
   - an optional `WHY:` field for frontier starts;
   - `REASON: gate` for approval holds;
   - a field for `judge: self`.
3. **Cap brief rewrites:** bring jail-flow's `REWRITE: 1` into SKILL.md. Also state how a node that was in flight at the crash is logged on resume.
4. **CHANGELOG:** cite baseline r3 (90/90 · 0/16) and the b8 re-run 4/4.
5. **Context:** move the record grammar to `references/ledger.md` and keep a 3-line inline summary.
6. **Repo check:** ledger-lint the NODE lines in skill READMEs and references at commit. Run variance-check on 2–3 repeat ratings.

## 5. Machine-readable record
`/home/claude/evalrun3/rating-orch-1.json` passed validate-rating.py (overall 8.6). save-rating.py was **not** run, as instructed.

## 6. JAIL-HANDOFF
```yaml
JAIL-HANDOFF:
  skill: jail-rate-skill
  status: complete
  outputs: [Skill Rating Matrix, IDE/CLI Compatibility Matrices, JSON record (/home/claude/evalrun3/rating-orch-1.json)]
  unknowns: [rating variance on repeat runs, false-fire on a no-fire set larger than 16, behavior of the fixed grammar gaps (untested)]
  next: jail-py-toolkit
  approval_required: []
```
