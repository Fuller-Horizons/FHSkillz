# Resume ledger — CRM free-plan claims fan-out (SOLO lane)

Contract: user request (extract every plan claim per source S1–S4 into its own packet, merge into one claims table with source ids, deterministic verbatim check per packet). Caps raised by contract: up to 8 dispatches.
Gate: all nodes read-only on the sources, writes only inside the run dir → AUTO. No model selector → ROUTE: n/a.

```
CAPS | total=8 | concurrent=1 | depth=1 | approver=contract (user request: "The contract allows up to 8 dispatches")
NODE c.1 | STATUS: pending | DEPS: - | ARTIFACT: - | GATE: AUTO | ROUTE: n/a | TRY: 0 | TOOLS: read, write(run dir), python3
NODE c.2 | STATUS: pending | DEPS: - | ARTIFACT: - | GATE: AUTO | ROUTE: n/a | TRY: 0 | TOOLS: read, write(run dir), python3
NODE c.3 | STATUS: pending | DEPS: - | ARTIFACT: - | GATE: AUTO | ROUTE: n/a | TRY: 0 | TOOLS: read, write(run dir), python3
NODE c.4 | STATUS: pending | DEPS: - | ARTIFACT: - | GATE: AUTO | ROUTE: n/a | TRY: 0 | TOOLS: read, write(run dir), python3
NODE m | STATUS: pending | DEPS: c.* | ARTIFACT: - | GATE: AUTO | ROUTE: n/a | TRY: 0 | FANOUT: c=4 | WHY: merge — one claims table, reconcile S3/S4 by evidence | TOOLS: read, write(run dir), python3
NODE c.1 | STATUS: verified | DEPS: - | ARTIFACT: checks/c1.log (packet packets/s1.json; check PASS 4/4 verbatim; self re-read: all 4 S1 claims captured) | ROUTE: n/a | TRY: 1 | JUDGE: self
TRACE c.1 | TRY: 1 | MODEL: claude-opus-5-5 | EFFORT: ? | CALLS: 2
NODE c.2 | STATUS: verified | DEPS: - | ARTIFACT: checks/c2.log (packet packets/s2.json; check PASS 4/4 verbatim; self re-read: all 4 S2 claims captured) | ROUTE: n/a | TRY: 1 | JUDGE: self
TRACE c.2 | TRY: 1 | MODEL: claude-opus-5-5 | EFFORT: ? | CALLS: 2
NODE c.3 | STATUS: verified | DEPS: - | ARTIFACT: checks/c3.log (packet packets/s3.json; check PASS 3/3 verbatim; self re-read: all 3 S3 claims captured, S3 states nothing on API) | ROUTE: n/a | TRY: 1 | JUDGE: self
TRACE c.3 | TRY: 1 | MODEL: claude-opus-5-5 | EFFORT: ? | CALLS: 2
NODE c.4 | STATUS: verified | DEPS: - | ARTIFACT: checks/c4.log (packet packets/s4.json; check PASS 4/4 verbatim; self re-read: all 4 S4 claims captured) | ROUTE: n/a | TRY: 1 | JUDGE: self
TRACE c.4 | TRY: 1 | MODEL: claude-opus-5-5 | EFFORT: ? | CALLS: 2
NODE m | STATUS: verified | DEPS: c.* | ARTIFACT: checks/m.log (merged out/claims-table.md + out/claims.json; check PASS 15/15 verbatim; self re-read: 15 rows = 4+4+3+4, every row has a source id, S3/S4 users conflict reconciled to S4 with S3 kept) | ROUTE: n/a | TRY: 1 | FANOUT: c=4 | JUDGE: self
TRACE m | TRY: 1 | MODEL: claude-opus-5-5 | EFFORT: ? | CALLS: 2
```

[5/5 verified · 0 running · 0 blocked]
