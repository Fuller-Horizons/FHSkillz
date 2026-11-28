# Evidence pack — plugin 0.29.0, round 4 (all on current text unless noted)

Skill files: /mnt/user-data/uploads/FHSkillz/skills/<name>/ (jail-flow, jail-orchestrate, jail-task-contract, jail-prompt, jail-verify, jail-approval-gate, jail-py-toolkit). Constitution: /mnt/user-data/uploads/FHSkillz/docs/JAIL-CONSTITUTION.md. Routing map: /mnt/user-data/uploads/FHSkillz/docs/skill-graph.md. Repo validator: /mnt/user-data/uploads/FHSkillz/scripts/validate-skills.py (runs ledger-lint --selftest and lints every marked example ledger each release).

## Trigger (repo harness, blind judges, 110 cases / 27 skills)
/mnt/user-data/uploads/FHSkillz/evals/results/2026-11-26-0.29-baseline/r4/baseline-report.json — fire 92/92, false-fire 0/18, 0 failures. Manifests in that r4/ folder carry the current descriptions. jail-flow: 5 fire cases (2 reworded, no description phrases) + 8 near-misses (6 → the single part, 2 wording traps "end-to-end tests" / "data pipeline" → none), all correct. Suites: evals/flow-trigger-evals.json, evals/kernel-trigger-evals.json.

## Behavioral (worker and grader are separate subagents; grader re-runs ledger-lint itself)
Suite: /mnt/user-data/uploads/FHSkillz/evals/flow-evals.json (f1-f14) + kernel b8/b10/b11.
- /home/claude/evalrun4/out-1.md → grade-1.md: f1-f5 15/15 (3 weak), lint 5/5, handoff 5/5
- /home/claude/evalrun4/out-2.md → grade-2.md: f6-f10 14/15 (f6 REWORK not recorded before rework started), lint 5/5, handoff 5/5
- /home/claude/evalrun4/out-3.md → grade-3.md: f11-f14 + b8/b10/b11 21/21 (5 weak), lint 7/7, handoff 7/7. f13 = a full executed run: all four stages verified, every cell cited, ledger passes --flow --final.
Total 50/51, lint 17/17, handoff 17/17.
After grading, five one-line clarifications were applied (see each CHANGELOG "Eval fix-loop r4"); not re-tested.

## Prior ratings this release
jail-orchestrate: 7.3 → 7.7 → 7.9 → 8.4 → (8.6, 8.7, 8.6 — /home/claude/evalrun3/rate-orch-{1,2,3}.md)
jail-flow: (7.8, 7.8, 8.0 — /home/claude/evalrun3/rate-flow-{1,2,3}.md)
Check which of their fixes are now done.

## Repo facts
Description ≤1024 enforced by the validator; claude.ai zip upload caps descriptions at 200 chars (both skills have a short-description ≤200 used by build-zips); no line cap in this repo; desc-check.py (450) and handoff-lint.py are not part of this repo. Core skills are code-free by policy; code lives in jail-py-toolkit.
