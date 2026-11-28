# Worked example — parallel run, one escalation (jail-orchestrate)

**Ask:** "Compare three competitors' published pricing in one table, checked."
Surface: one with subagents. Caps: 5 agents, 3 concurrent, depth 1. All
nodes are read-only research → jail-approval-gate tier AUTO (`GATE: auto`).

## Plan (waves from DEPS)
- Wave 1: p1, p2, p3 — one competitor each; fact lookup → `fast/med`.
- Wave 2: t1 — the merge. The orchestrator's own work, recorded as a node
  so the judge checks it → `frontier/high`, `WHY: merge`.
- Every node: deterministic checks (citation + format), then an
  independent judge that never sees the worker's reasoning.

## Ledger (`ledger.md`, append-only, latest record wins)
<!-- ledger -->
```
NODE p1 | STATUS: pending | DEPS: - | ARTIFACT: - | ROUTE: fast/med | TRY: 0 | GATE: auto | TOOLS: web
NODE p2 | STATUS: pending | DEPS: - | ARTIFACT: - | ROUTE: fast/med | TRY: 0 | GATE: auto | TOOLS: web
NODE p3 | STATUS: pending | DEPS: - | ARTIFACT: - | ROUTE: fast/med | TRY: 0 | GATE: auto | TOOLS: web
NODE p1 | STATUS: verified | DEPS: - | ARTIFACT: packets/acme.json (citation check pass; judge pass) | ROUTE: fast/med | TRY: 1 | JUDGE: independent
TRACE p1 | TRY: 1 | MODEL: fast | EFFORT: med | TOKENS: 18400 | MS: 41000 | CALLS: 6
NODE p2 | STATUS: failed | DEPS: - | ARTIFACT: checks/p2-citations.log | ROUTE: fast/med | TRY: 1 | REASON: check
NODE p3 | STATUS: verified | DEPS: - | ARTIFACT: packets/globex.json (citation check pass; judge pass) | ROUTE: fast/med | TRY: 1 | JUDGE: independent
NODE p2 | STATUS: verified | DEPS: - | ARTIFACT: packets/initech.json (citation check pass; judge pass) | ROUTE: fast/high | TRY: 2 | JUDGE: independent
NODE t1 | STATUS: pending | DEPS: p1,p2,p3 | ARTIFACT: - | ROUTE: frontier/high | TRY: 0 | WHY: merge — reconcile conflicting sources, one voice | GATE: auto
NODE t1 | STATUS: verified | DEPS: p1,p2,p3 | ARTIFACT: out/pricing-table.md (format check pass; judge pass) | ROUTE: frontier/high | TRY: 1 | WHY: merge — reconcile conflicting sources, one voice | JUDGE: independent
```
<!-- ledger -->

What happened at p2: its packet failed the citation check (two prices had
no source), so no judge call was spent. One retry, one step up (effort
med → high), failure reason attached to the brief. It passed. p1 and p3
were never re-run.

`ledger-lint.py ledger.md --final` → PASS (exit test met). The repo
validator lints this block on every release.

## Close
```yaml
JAIL-HANDOFF:
  skill: jail-orchestrate
  status: complete
  facts: [p1, p2, p3, t1 verified — see ledger ARTIFACTs]
  unknowns: []
  outputs: [out/pricing-table.md]
  confidence: high
  next: jail-verify
  approval_required: []
```

## Example 2 — fan-out per item, a question, a raised cap

**Ask:** "Pull the founding year and HQ city for these six suppliers, one
table." Six item nodes plus a merge is 7 dispatches, over the default cap
of 5, so the contract raises it. One supplier has two HQ addresses; the
worker can't pick, so the run pauses that item and asks.

<!-- ledger -->
```
CAPS | total=8 | concurrent=3 | depth=1 | approver=contract (field 9: up to 8 lookups)
NODE s.1 | STATUS: verified | DEPS: - | ARTIFACT: packets/s1.json (check pass; judge pass) | GATE: AUTO | ROUTE: fast/low | TRY: 1 | JUDGE: independent
NODE s.2 | STATUS: verified | DEPS: - | ARTIFACT: packets/s2.json (check pass; judge pass) | GATE: AUTO | ROUTE: fast/low | TRY: 1 | JUDGE: independent
NODE s.3 | STATUS: blocked | DEPS: - | ARTIFACT: packets/s3-two-hq.json | GATE: AUTO | ROUTE: fast/low | TRY: 1 | REASON: input
PAUSE q1 | ASK: Supplier 3 lists HQ as Austin (2024 filing) and Denver (2026 site) — which counts? | FOR: node=s.3 | OPTIONS: latest filing / company site | DECIDER: user
NODE s.4 | STATUS: verified | DEPS: - | ARTIFACT: packets/s4.json (check pass; judge pass) | GATE: AUTO | ROUTE: fast/low | TRY: 1 | JUDGE: independent
NODE s.5 | STATUS: verified | DEPS: - | ARTIFACT: packets/s5.json (check pass; judge pass) | GATE: AUTO | ROUTE: fast/low | TRY: 1 | JUDGE: independent
NODE s.6 | STATUS: verified | DEPS: - | ARTIFACT: packets/s6.json (check pass; judge pass) | GATE: AUTO | ROUTE: fast/low | TRY: 1 | JUDGE: independent
RESUME q1 | ANSWER: company site (current) | BY: jonathan | TS: 2026-11-28T14:05Z
NODE s.3 | STATUS: verified | DEPS: - | ARTIFACT: packets/s3.json (Denver per site; check pass; judge pass) | ROUTE: fast/low | TRY: 1 | JUDGE: independent
NODE m | STATUS: pending | DEPS: s.* | ARTIFACT: - | GATE: AUTO | ROUTE: fast/med | TRY: 0 | FANOUT: s=6
NODE m | STATUS: verified | DEPS: s.* | ARTIFACT: out/suppliers.md (6 rows, all cited; judge pass) | ROUTE: fast/med | TRY: 1 | JUDGE: independent
```
<!-- ledger -->

Why it reads this way: s.3 was blocked on input, not failed, so its retry
stayed unspent; the PAUSE held it until a named person answered, and the
re-run stayed at TRY 1. The merge declares `FANOUT: s=6`, so a missing or
extra item is a lint error, and `DEPS: s.*` means it waits for all six.
The merge is fast/med, not frontier: six rows with no conflicting sources
left after the answer.
