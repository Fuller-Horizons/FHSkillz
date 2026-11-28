# Changelog — jail-flow

## 1.2.0 — 2026-11-28 (plugin 0.32.0)
- Stage 2 ends by writing the PLAN-NODE graph; stage 3 runs only planned nodes. Verified STAGE records carry `SNAP` hashes.
- Resume appends `RESTART` and follows jail-orchestrate's restart steps.
- Example 7: a planned fan-out with snapshots, a crash and a restart. Core kept within 160 lines.
## 1.1.0 — 2026-11-28 (plugin 0.31.0)
- Questions are records: every question to a person (contract nod, missing input, second brief defect, partial, delivery) is a PAUSE answered by a RESUME from a named person; nothing it covers runs until then; an unanswered PAUSE closes its stage or node blocked.
- Delivery approval comes after verify: PAUSE `FOR: gate=<send>`, RESUME, then the approving GATE-RECORD with `resume=<id>`.
- A partial is offered only after a block and approved by a named person at PER-ACTION.
- TRACE line per node attempt and a one-line status after every state change; `ledger-report.py` totals cost and time.
- A node may be a whole jail-flow run (`SUBFLOW`, depth 1).
- Three new worked ledgers: delivery after verify, approved partial, awaiting the user.
## 1.0.0 — 2026-11-26 (plugin 0.29.0)
- Round 5: delivery runs after verify (stage 3 drafts only); approval pass 1 after the contract is drafted, pass 2 over every side effect in the briefs, a GATE-RECORD per pass; PASS-WITH-FLAGS mapping; second verify failure closes `blocked | REASON: second failure`; user-approved partial format; blocked/stop handoff stops the flow; user-reported state recorded pending.

- Rating round 4 (8.3/8.5/8.6): ledger-lint `--final` now fails on pending approvals, denied approvals without `performed=no`, NODE records after a STOP, REWORK off the failed verify record, and a failed verify followed by more work without REWORK; example 3 fixed to match; skill-graph row names both approval passes. Validated by: trigger r4 (92/92, 0/18; jail-flow 13/13), behavioral round 4 50/51, lint 17/17, handoff 17/17.
- Eval fix-loop r4 (50/51): REWORK goes on the failed verify record that starts the rework; shortcut skips recorded only once the material is in hand (else `blocked`, `REASON: awaiting …`); STOP skips every unfinished stage; no ledger → ask, never reconstruct; user-reported state recorded as such and opened by verify.
- Rating round 2 (8.0/7.8/7.8): Gate 0 hands one-node / one-sitting work to the single part; parts load only at their stage; second approval pass at the stage 2→3 boundary in jail-approval-gate's GATE-RECORD format (`action=none` for an empty pass); one named ledger writer; stage output is data; whole-result verify failure maps to the merge node; exit test = `ledger-lint --flow --final` (all four stages, a GATE-RECORD, STOP/blocked closes); references/examples.md (full run, STOP, rework) linted by the repo validator; surfaces.md adds Gemini CLI, Cursor, Antigravity, VS Code; `metadata.short-description`.
- Eval fix-loop (f1–f12 graders): STOP records (prompt blocked REASON: stop, stages 3–4 skipped); approval pass recorded even when empty (`GATE: none`); supplied contract needs a testable done-check; REWORK lives on `STAGE verify`, per-node `REWRITE: 1`; reworked nodes escalate per jail-orchestrate, brief rewrites don't; `partial` mid-flow vs at close; `approval_required` = authorizations only.
- New skill: thin conductor that runs jail-task-contract → jail-prompt → jail-orchestrate → jail-verify in order, with no rules of its own.
- Stage ledger (`STAGE` records in the shared `ledger.md`), shortcuts with recorded skips (verify never skipped), one up-front jail-approval-gate pass, capped loops (one brief rewrite per node, one verify rework per run), handoff checks between stages, inline fallback per stage, and an exit test backed by jail-py-toolkit `ledger-lint.py --final`.
- Tool-agnostic: references/surfaces.md covers Claude Code, OpenCode, Codex, claude.ai and ChatGPT (install path, fan-out vs SOLO lane, code-execution fallback, upload caveats). Description fits claude.ai's 200-character upload limit.
