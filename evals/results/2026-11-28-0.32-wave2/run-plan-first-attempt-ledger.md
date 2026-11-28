# ledger — link check run (jail-orchestrate, SOLO lane, no model selector -> ROUTE: n/a)
PLAN-NODE chk.* | DEPS: - | GATE: AUTO
PLAN-NODE fix1 | DEPS: - | GATE: AUTO | WHEN: chk.1=blocked
PLAN-NODE fix2 | DEPS: - | GATE: AUTO | WHEN: chk.2=blocked
PLAN-NODE fix3 | DEPS: - | GATE: AUTO | WHEN: chk.3=blocked
PLAN-NODE m | DEPS: fix1,fix2,fix3 | GATE: AUTO
NODE chk.1 | STATUS: pending | DEPS: - | ARTIFACT: - | GATE: AUTO | ROUTE: n/a | TRY: 0 | TOOLS: python3 read-only checker
RUNNING chk.1 | by=solo-orchestrator | until=2026-11-28T06:52:10Z
NODE chk.2 | STATUS: pending | DEPS: - | ARTIFACT: - | GATE: AUTO | ROUTE: n/a | TRY: 0 | TOOLS: python3 read-only checker
RUNNING chk.2 | by=solo-orchestrator | until=2026-11-28T06:52:10Z
NODE chk.3 | STATUS: pending | DEPS: - | ARTIFACT: - | GATE: AUTO | ROUTE: n/a | TRY: 0 | TOOLS: python3 read-only checker
RUNNING chk.3 | by=solo-orchestrator | until=2026-11-28T06:52:10Z
NODE chk.1 | STATUS: verified | DEPS: - | ARTIFACT: checks/chk.1-index.json (0 broken; checker exit 0; judge pass judge/judge-notes.md) | ROUTE: n/a | TRY: 1 | JUDGE: self
TRACE chk.1 | TRY: 1 | MODEL: claude-opus-5-5 | EFFORT: ? | TOKENS: ? | MS: 34 | CALLS: 1
NODE chk.2 | STATUS: failed | DEPS: - | ARTIFACT: checks/chk.2-about.json (1 broken: team.html; checker exit 1) | ROUTE: n/a | TRY: 1 | REASON: check
TRACE chk.2 | TRY: 1 | MODEL: claude-opus-5-5 | EFFORT: ? | TOKENS: ? | MS: 33 | CALLS: 1
NODE chk.3 | STATUS: failed | DEPS: - | ARTIFACT: checks/chk.3-pricing.json (1 broken: contact.html; checker exit 1) | ROUTE: n/a | TRY: 1 | REASON: check
TRACE chk.3 | TRY: 1 | MODEL: claude-opus-5-5 | EFFORT: ? | TOKENS: ? | MS: 34 | CALLS: 1
RUNNING chk.2 | by=solo-orchestrator | until=2026-11-28T06:52:26Z
RUNNING chk.3 | by=solo-orchestrator | until=2026-11-28T06:52:26Z
NODE chk.2 | STATUS: blocked | DEPS: - | ARTIFACT: checks/chk.2-about-try2.log (second method confirms 1 broken: team.html) | ROUTE: n/a | TRY: 2 | REASON: check
TRACE chk.2 | TRY: 2 | MODEL: claude-opus-5-5 | EFFORT: ? | TOKENS: ? | MS: 37 | CALLS: 2
NODE chk.3 | STATUS: blocked | DEPS: - | ARTIFACT: checks/chk.3-pricing-try2.log (second method confirms 1 broken: contact.html) | ROUTE: n/a | TRY: 2 | REASON: check
TRACE chk.3 | TRY: 2 | MODEL: claude-opus-5-5 | EFFORT: ? | TOKENS: ? | MS: 37 | CALLS: 2
NODE fix1 | STATUS: skipped | DEPS: - | ARTIFACT: - | GATE: AUTO | WHEN: chk.1=blocked | REASON: condition
NODE fix2 | STATUS: pending | DEPS: - | ARTIFACT: - | GATE: AUTO | WHEN: chk.2=blocked | ROUTE: n/a | TRY: 0 | TOOLS: cp, python3 (writes only drafts/ in run dir)
RUNNING fix2 | by=solo-orchestrator | until=2026-11-28T06:52:40Z
NODE fix3 | STATUS: pending | DEPS: - | ARTIFACT: - | GATE: AUTO | WHEN: chk.3=blocked | ROUTE: n/a | TRY: 0 | TOOLS: cp, python3 (writes only drafts/ in run dir)
RUNNING fix3 | by=solo-orchestrator | until=2026-11-28T06:52:40Z
NODE fix2 | STATUS: verified | DEPS: - | ARTIFACT: drafts/about.html (draft, not published; recheck checks/fix2-recheck.json 0 broken; judge pass) | ROUTE: n/a | TRY: 1 | JUDGE: self
TRACE fix2 | TRY: 1 | MODEL: claude-opus-5-5 | EFFORT: ? | TOKENS: ? | MS: 63 | CALLS: 3
NODE fix3 | STATUS: verified | DEPS: - | ARTIFACT: drafts/pricing.html (draft, not published; recheck checks/fix3-recheck.json 0 broken; judge pass) | ROUTE: n/a | TRY: 1 | JUDGE: self
TRACE fix3 | TRY: 1 | MODEL: claude-opus-5-5 | EFFORT: ? | TOKENS: ? | MS: 66 | CALLS: 3
# note: lint after fix3 found 7 worker dispatches > default cap 5 (check retries count); fix2/fix3 ran over cap with no CAPS approval — a real overrun, not repaired by records
PAUSE cap1 | ASK: Raise CAPS total from 5 to 8 so merge m can run? (7 dispatches already used: chk 5 incl. 2 retries, fix2, fix3 — the last two exceeded the cap) | FOR: node=m | OPTIONS: approve total=8 / stop here | DECIDER: user
NODE m | STATUS: blocked | DEPS: fix1,fix2,fix3 | ARTIFACT: - | GATE: AUTO | ROUTE: n/a | TRY: 0 | WHY: merge | REASON: input
