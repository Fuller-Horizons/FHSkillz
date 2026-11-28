# 2026-11-26 — plugin 0.29.0 / jail-orchestrate 1.4.0

**Trigger baseline** (repo harness, blind subagent judges, 97 cases, 26 descriptions)
- Round 1 (951-char description): fire 80/81, false-fire 0% — PASS. One miss (wn2 → jail-memory) was a judge slip; a fresh re-judge routed it to jail-handoff.
- Round 2 (`r2/`, final 653-char description): **fire 81/81 (100%), false-fire 0/16 (0%) — PASS.**

**Behavioral** (kernel-evals b8–b11, worker and grader are separate subagents)
- Pass 1: 10/12 (b9 frontier default for lookups; b11 scope-unchanged unstated) → fixed.
- Pass 2 (b9, b11): 6/6. Pass 3 (all, final text): 11/12 (b10 judge-override unstated) → fixed, b10 3/3.
- Pass 4 (all, final text): **12/12 + 4/4 constitution-format JAIL-HANDOFF.**

**jail-rate-skill**: 7.3 → 7.7 → 7.9 → **8.4** (gate ≥8.0 PASS). Remaining: ledger lint in jail-py-toolkit, GATE/TOOLS fields, worked parallel example, rating variance ×3.

Not re-tested after pass 4: `REASON: no-artifact` value and the ledger-consistency wording (latest record wins, resume skips user-awaiting blocks, brief-fix resets TRY, partial close).

## Rounds 3–4 (jail-flow 1.0.0 added; jail-orchestrate 1.4.0 final)
**Trigger** — r3: 106 cases, fire 90/90, false-fire 0/16. r4 (`r4/`): 110 cases, **fire 92/92, false-fire 0/18**; jail-flow 13/13 incl. 2 reworded asks and the "end-to-end tests" / "data pipeline" traps.
**Behavioral** — r3: 40/40 + 13/13 handoff. r4 (`round4/`): f1–f14 + b8/b10/b11 **50/51**, ledger-lint 17/17, handoff 17/17; f13 is a fully executed run passing `--flow --final`.
**jail-rate-skill (3 independent raters each)** — jail-orchestrate 8.6/8.7/8.6 → **8.8/8.8/8.8**; jail-flow 7.8/7.8/8.0 → **8.3/8.5/8.6**. Not yet ≥9.0.
After the r4 ratings: ledger-lint gained the gaps raters' probes found (pending/denied approvals at --final, NODE records after STOP, REWORK placement, JUDGE required, one-step escalation; selftest 11/11) and five consistency fixes landed — **not re-rated**.
## Round 5 (Fable defect hunt → fixes → 7 executed runs → re-rate)
**Fable hunt** — 40 probes; round-4 linter got 37 of 40 verdicts wrong. Fixes S1/S2/S6–S8, B1–B19, C1–C14, D; ledger-lint v2 (18 selftests). On the v2 linter: 38/40 probes fail as intended; the other 2 are valid ledgers (all 6 valid reads pass once rewritten in the v2 grammar).
**Executed runs** (real files, `--final --root`): CRM ×3, rework ×2, code ×2. 6/7 pass; the pre-fix `code` run correctly fails a rule added afterwards. 0 sends, 0 writes outside run dirs. CRM ×3 gave identical tables and the same conflict call. 9 run-reported judgment calls were resolved in the text.
**Ratings (3 independent raters each, same default model)** — jail-orchestrate 8.8/8.8/8.8 → **8.7/8.7/8.6** (variance PASS); jail-flow 8.3/8.5/8.6 → **8.2/8.3/8.3** (variance FAIL on Maintainability and Idempotency, >±0.2). **Not ≥9.0.**
Why flat: the raters wrote 55 new probes, and about 20 of them broke a written rule yet passed the linter. These cover a lowered GATE, the dispatch cap, nodes building on a side-effect node, delivery approved before verify, who approves a partial, record order before the contract, a second REWRITE, side effects named only in the artifact text, and hearsay artifacts. Version numbers didn't move through four rounds of rule changes, and every run was SOLO with the same agent verifying its own work.
Open for round 6: those linter gaps (WIP outside the repo), version bumps (orchestrate 1.5.0, flow 1.1.0), worked examples for delivery/partial/awaiting, one real multi-agent run on Claude Code with an independent verifier, and re-running the trigger and behavioral suites on the final text.
