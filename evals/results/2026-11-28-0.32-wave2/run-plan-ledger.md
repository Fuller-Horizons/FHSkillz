CAPS | total=8 | concurrent=3 | depth=1 | approver=contract (user request: up to 8 dispatches)
PLAN-NODE chk.1 | DEPS: - | GATE: AUTO
PLAN-NODE chk.2 | DEPS: - | GATE: AUTO
PLAN-NODE chk.3 | DEPS: - | GATE: AUTO
PLAN-NODE fix-1 | DEPS: chk.1 | GATE: AUTO | WHEN: chk.1.broken>0
PLAN-NODE fix-2 | DEPS: chk.2 | GATE: AUTO | WHEN: chk.2.broken>0
PLAN-NODE fix-3 | DEPS: chk.3 | GATE: AUTO | WHEN: chk.3.broken>0
PLAN-NODE m | DEPS: chk.1,chk.2,chk.3,fix-1,fix-2,fix-3 | GATE: AUTO | FANOUT: chk=3
NODE chk.1 | STATUS: pending | DEPS: - | ARTIFACT: - | GATE: AUTO | ROUTE: n/a | TRY: 0 | TOOLS: python3 scripts/check_links.py (read-only on inputs/site/index.html)
NODE chk.2 | STATUS: pending | DEPS: - | ARTIFACT: - | GATE: AUTO | ROUTE: n/a | TRY: 0 | TOOLS: python3 scripts/check_links.py (read-only on inputs/site/about.html)
NODE chk.3 | STATUS: pending | DEPS: - | ARTIFACT: - | GATE: AUTO | ROUTE: n/a | TRY: 0 | TOOLS: python3 scripts/check_links.py (read-only on inputs/site/pricing.html)
RUNNING chk.1 | by=orchestrator-solo | until=2026-11-28T06:55Z
RUNNING chk.2 | by=orchestrator-solo | until=2026-11-28T06:55Z
RUNNING chk.3 | by=orchestrator-solo | until=2026-11-28T06:55Z
NODE chk.1 | STATUS: verified | DEPS: - | ARTIFACT: checks/links-1-index.log (checker output: 2 links, 0 broken; self re-read vs checks/judge-chk-folder-listing.txt agrees) | ROUTE: n/a | TRY: 1 | JUDGE: self | RESULT: broken=0
TRACE chk.1 | TRY: 1 | MODEL: ? | EFFORT: ? | TOKENS: ? | MS: 26 | CALLS: 1
NODE chk.2 | STATUS: verified | DEPS: - | ARTIFACT: checks/links-2-about.log (checker output: 2 links, 1 broken: team.html; self re-read vs checks/judge-chk-folder-listing.txt agrees) | ROUTE: n/a | TRY: 1 | JUDGE: self | RESULT: broken=1
TRACE chk.2 | TRY: 1 | MODEL: ? | EFFORT: ? | TOKENS: ? | MS: 25 | CALLS: 1
NODE chk.3 | STATUS: verified | DEPS: - | ARTIFACT: checks/links-3-pricing.log (checker output: 2 links, 1 broken: contact.html; self re-read vs checks/judge-chk-folder-listing.txt agrees) | ROUTE: n/a | TRY: 1 | JUDGE: self | RESULT: broken=1
TRACE chk.3 | TRY: 1 | MODEL: ? | EFFORT: ? | TOKENS: ? | MS: 25 | CALLS: 1
CHECKPOINT | SNAP: state-wave1.json#ba8cb81a
NODE fix-1 | STATUS: skipped | DEPS: chk.1 | ARTIFACT: - | GATE: AUTO | ROUTE: n/a | TRY: 0 | WHEN: chk.1.broken>0 | REASON: condition
NODE fix-2 | STATUS: pending | DEPS: chk.2 | ARTIFACT: - | GATE: AUTO | ROUTE: n/a | TRY: 0 | WHEN: chk.2.broken>0 | TOOLS: read inputs/site/about.html; write drafts/ in run dir only
NODE fix-3 | STATUS: pending | DEPS: chk.3 | ARTIFACT: - | GATE: AUTO | ROUTE: n/a | TRY: 0 | WHEN: chk.3.broken>0 | TOOLS: read inputs/site/pricing.html; write drafts/ in run dir only
RUNNING fix-2 | by=orchestrator-solo | until=2026-11-28T06:56Z
RUNNING fix-3 | by=orchestrator-solo | until=2026-11-28T06:56Z
NODE fix-2 | STATUS: verified | DEPS: chk.2 | ARTIFACT: drafts/about.html (check: checks/fix-2-about.log fails=0; self re-read pass; inputs unchanged per sha256) | ROUTE: n/a | TRY: 1 | JUDGE: self
TRACE fix-2 | TRY: 1 | MODEL: ? | EFFORT: ? | TOKENS: ? | MS: 20 | CALLS: 2
NODE fix-3 | STATUS: verified | DEPS: chk.3 | ARTIFACT: drafts/pricing.html (check: checks/fix-3-pricing.log fails=0; self re-read pass; inputs unchanged per sha256) | ROUTE: n/a | TRY: 1 | JUDGE: self
TRACE fix-3 | TRY: 1 | MODEL: ? | EFFORT: ? | TOKENS: ? | MS: 18 | CALLS: 2
CHECKPOINT | SNAP: state-wave2.json#7edd329f
NODE m | STATUS: pending | DEPS: chk.1,chk.2,chk.3,fix-1,fix-2,fix-3 | ARTIFACT: - | GATE: AUTO | ROUTE: n/a | TRY: 0 | FANOUT: chk=3 | TOOLS: read run-dir checks/drafts; write out/
RUNNING m | by=orchestrator-solo | until=2026-11-28T06:56Z
NODE m | STATUS: verified | DEPS: chk.1,chk.2,chk.3,fix-1,fix-2,fix-3 | ARTIFACT: out/link-report.md (check: checks/merge-check.log all refs exist, totals match; self re-read vs logs pass) | ROUTE: n/a | TRY: 1 | FANOUT: chk=3 | JUDGE: self
TRACE m | TRY: 1 | MODEL: ? | EFFORT: ? | TOKENS: ? | MS: ? | CALLS: 2
CHECKPOINT | SNAP: state-final.json#b7f36623
