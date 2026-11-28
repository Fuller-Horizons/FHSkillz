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
