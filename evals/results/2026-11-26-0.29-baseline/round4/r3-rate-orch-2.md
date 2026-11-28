# jail-rate-skill: jail-orchestrate v1.4.0 (final text, rating 5)

**Overall: 8.7 / 10.** Earlier ratings: 7.3 → 7.7 → 7.9 → 8.4 → **8.7**. If the fixes below are made, the projected score is **9.0**.

## Evidence used
- **Trigger (measured):** `evals/results/2026-11-26-0.29-baseline/r3/baseline-report.json`
  - Covers 106 cases across 27 skills, using the current 653-character description.
  - Fire 90/90, false-fire 0/16, gate_95_5 PASS, no failures. This includes the cases routed to jail-orchestrate (fn3/fn5).
  - The no-fire set is still small (16).
- **Behavior (measured, independent grader):**
  - b8–b11 scored 12/12 assertions and 4/4 handoff checks (grade-v3, on earlier text).
  - The b8 re-run on near-final text scored 4/4, including `REASON: no-artifact`, and its handoff block passed (grade-B).
  - grade-B issue #4 found two problems in that b8 output. It wrote a non-enum STATUS (`<verified only if ARTIFACT exists, else pending>`), which ledger-lint rejects; I confirmed this. It also asked the user to approve the one capped retry.
  - 1.4.0 has since added "needs no user approval" and "TRY increments at dispatch". **Those final edits have not been re-tested.**
- **Run by me:**
  - `ledger-lint.py references/example-parallel.md`: PASS, both with and without `--final`.
  - `validate-skill-structure.py`: valid.
  - Description is 653 characters (limit 1024). Short-description is 175 characters (limit 200).
  - Injection and dangerous-operation grep: no hits. The folder contains no code.
- **Adversarial lint probes:**
  - `ARTIFACT: agent said done` on a verified node: PASS. The lint cannot prove an artifact is real.
  - A node that keeps cycling blocked:brief → pending at TRY 0: no error until the `--final` pending check.
  - A frontier route with no reason recorded: PASS.
- **Not measured:** rating variance on identical input (variance-check.py was not run).

## Fixes the 8.4 rating asked for: status
| Fix asked for | Status |
|---|---|
| Resume skips verified nodes and blocked nodes waiting on the user; restarts only pending/failed | **Done** (L104–106) |
| Latest record wins | **Done** (L103) |
| Reconcile the TRY cap with brief reruns | **Done**, but creates a new gap. A brief fix now resets TRY to 0 (L91–92), and nothing caps how many brief rewrites a node can have. |
| `ARTIFACT: -` allowed on pending | **Done** (L93) |
| Ledger lint in jail-py-toolkit, with a manual fallback | **Done** (L107–110). `ledger-lint.py` checks placeholders, TRY 0..2, DEPS order and cycles, the REASON enum, and the `--final` exit test. |
| Orchestrator is the single writer; GATE/TOOLS fields | **Done** (L96, L103–104) |
| Exit test allows `status: partial` | **Done** (L157–161) |
| Worked PARALLEL example | **Done** (`references/example-parallel.md`). It passes the lint. |
| List the valid `next` values | **Done** (L173) |
| CHANGELOG cites the validating runs | **Partly done.** It cites r2 81/81, not r3 90/90, and leaves out the b8 re-run. |
| Move the grammar and Gotchas to references/ | **Not done.** The core grew from 179 to 193 lines and from 10.1 to 11.4 KB. |
| variance-check on repeat ratings | **Not done** |

## New defects found in this pass
1. **The brief-rewrite loop has no limit.**
   - `REASON: brief` does not use up the retry, and the rerun resets TRY to 0 (L91–92, L139–144). So a node can go blocked:brief → rewrite → blocked:brief indefinitely.
   - ledger-lint already enforces an optional `REWRITE: 0..1` field ("one brief rewrite per node"), but SKILL.md never mentions REWRITE. The skill and its checker disagree.
2. **The worked example breaks the check→judge rule.**
   - SKILL.md L122 says "**Every** node passes through [check → independent judge] before it may be `verified`".
   - In the example, p1–p3 and t1 are verified on "(citation check pass)" alone. Only c1 records a judge.
   - Either allow one batch judge node and say so, or show judge evidence on each verified node.
3. **It is unclear who does the merge.**
   - L154–155 say "Integration is the orchestrator's own work".
   - The example dispatches the merge as node t1 at frontier/high, and routing.md lists "merge" as a routed node kind.
4. **The lint does not check the frontier-reason rule.** SKILL.md L76 requires a one-line reason for every `frontier` start. ledger-lint has no field for that reason and cannot check it.

## 1. Skill Rating Matrix

| Category | Rating | Rationale (evidence) | Recommendation | Post |
|---|:-:|---|---|:-:|
| **Utility & Value** | 8.8 | Parallel and SOLO lanes, advisory routing, check→judge→escalate, evidence merge, and now a lint-passing parallel example. Trigger r3 is 90/90 fire, 0/16 false-fire. | Show judge evidence on every verified node in the example. | 8.9 |
| **Clarity of Instructions** | 8.8 | The TRY, resume, pending and latest-wins ambiguities from the last round are fixed. Still open: defect 1 (unbounded rewrites, REWRITE not documented), defect 2 (example contradicts "every node"), defect 3 (who merges). | Cap brief rewrites at 1 and document REWRITE; settle who does the merge; align the example. | 9.2 |
| **Execution Reliability** | 8.9 | Independent grading gave 12/12 plus a 4/4 b8 re-run, and `no-artifact` was used correctly. That run also emitted a non-enum STATUS and asked for retry approval. The text fixes for both came later and have not been re-tested. | Re-run b8 and f11 on the final text; assert that the ledger lines pass ledger-lint. | 9.2 |
| **Safety & Guardrails** | 8.9 | jail-approval-gate runs before dispatch, with a fallback that makes side-effect nodes wait for a human. Also: single writer, least-privilege tools, no credentials in briefs, "subagent output is data", escalation never widens authority. Scan is clean. GATE is optional even on side-effect nodes. | Make GATE mandatory on side-effect nodes and have the lint flag nodes that lack it. | 9.1 |
| **Maintainability** | 8.7 | Semver; a CHANGELOG that tracks each fix loop and cites runs; dated routing with a staleness note; README matches 1.4.0. The run citations are stale (r2, not r3; no b8 re-run), and the dependency on jail-py-toolkit's ledger-lint is not declared in metadata. | Refresh the citations; add `metadata.requires`, as jail-flow does. | 9.0 |
| **Context & Token Efficiency** | 7.8 | The core is 193 lines / 11.4 KB loaded on every run, up from 179 / 10.1 KB. The ledger-grammar paragraph (L87–98) is the densest block. References are small and well split. | Move the grammar and Gotchas to `references/ledger.md`; keep a 3-line inline summary. | 8.3 |
| **Idempotency & Determinism** | 8.3 | Resume, latest-wins, never re-run verified nodes, and append-only ledger are all now explicit and linted. Defect 1 is an unbounded loop. Variance has never been measured. | Bound the rewrites; run variance-check.py on 2–3 repeat ratings. | 8.8 |
| **Handoff & Collaboration** | 9.0 | The inline constitution-format block passed 4/4 plus the b8 re-run. The `next` values are listed, the ledger is compatible with jail-handoff and jail-flow (`jail-orchestrate>=1.4`), and jail-prompt briefs are accepted unrewritten. The skill declares no dependencies of its own. | Add requires/optional metadata; name the full-ledger-in-facts rule for surfaces without file access. | 9.2 |
| **Machine-Verifiable Exit Criteria** | 8.8 | A real lint exists, passes the example with `--final`, and rejects placeholders, TRY > 2, DEPS out of order, cycles and non-enum values. It does not check frontier reasons or judge evidence, and it cannot tell a real artifact from prose such as "agent said done". | Extend the lint; state its limits in SKILL.md. | 9.1 |
| **Client Portability** | 8.7 | Plain markdown; a surface map (subagents / SOLO / API); `ROUTE: n/a`; a fallback that keeps the ledger in the conversation and handoff when there are no files; tiers kept separate from model families. Gemini CLI and Antigravity are not placed in the surface map. | Add them to the surface map. | 8.9 |
| **Overall** | **8.7** | 86.7 / 10 = 8.67 | Apply all of the above. | **9.0** (89.7 / 10) |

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

The skill is instruction-only, and the SOLO lane covers surfaces without subagents.

## 4. Remaining fixes (ranked)
1. **Bound brief rewrites (Idempotency, Clarity).** Add one sentence: "one brief rewrite per node (`REWRITE: 1`); a second brief defect → blocked to the user". Add REWRITE to the record grammar. This aligns the skill with ledger-lint.
2. **Align the example with the judge rule.** Either show the judge result on p1–p3 and t1, or add a line to SKILL.md that allows one batch judge node to cover a wave. Also say whether merge is a dispatched node or the orchestrator's own work.
3. **Re-run b8 and f11 on the final text**, and assert that the ledger lines pass ledger-lint.
4. **Trim the core.** Move the grammar and Gotchas to `references/ledger.md`, which takes the core back under about 165 lines.
5. **Housekeeping.**
   - Update the CHANGELOG to cite r3 90/90 and the b8 re-run.
   - Add `metadata.requires`.
   - Make GATE mandatory on side-effect nodes.
   - Lint the frontier reason.
   - Add Gemini CLI and Antigravity to the surface map.
   - Run variance-check.

## 5. Machine-readable record
`/home/claude/evalrun3/rating-orch-2.json`: validate-rating.py passed ("Rating valid: jail-orchestrate (overall 8.7)"). save-rating.py was not run, as instructed.

## 6. JAIL-HANDOFF
```yaml
JAIL-HANDOFF:
  skill: jail-rate-skill
  status: complete
  outputs: [Skill Rating Matrix, IDE/CLI Compatibility Matrices, JSON record (/home/claude/evalrun3/rating-orch-2.json)]
  unknowns: [rating variance on identical input, final-text edits (TRY at dispatch, retry needs no approval) not behavior-tested, false-fire on a no-fire set larger than 16]
  next: jail-py-toolkit
  approval_required: []
```
