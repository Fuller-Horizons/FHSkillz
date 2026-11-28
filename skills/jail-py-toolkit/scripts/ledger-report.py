#!/usr/bin/env python3
"""ledger-report.py — cost, time and status summary of a jail-orchestrate / jail-flow ledger.

Reads the TRACE lines (one per attempt) and the NODE / STAGE / PAUSE records
of a ledger and prints:
  - per node: latest status, attempts, route, tokens, wall time, tool calls
  - per stage: latest status
  - totals, the most expensive node, and any unanswered PAUSE

  TRACE <node> | TRY: <n> | MODEL: <> | EFFORT: <> | TOKENS: <n> | MS: <n> | CALLS: <n>

Use it after a run to check routing claims ("cheapest route that passes")
with numbers, and before a re-run to see where the budget went. It reports;
ledger-lint judges. Stdlib only.

Usage:  ledger-report.py FILE|- [--json]
Exit: 0 report printed · 2 usage/IO/no records.
"""
import argparse
import json
import re
import sys

REC = re.compile(r"(?:^|[\s`>*-])(NODE|STAGE|TRACE|PAUSE|RESUME)\s+([A-Za-z0-9_.-]+)\s*\|(.*)$")


def fields(rest):
    out = {}
    for part in rest.split("|"):
        if ":" in part:
            k, v = part.split(":", 1)
            out[k.strip().upper()] = v.strip()
    return out


def num(v):
    v = (v or "").replace(",", "").strip()
    return int(v) if v.isdigit() else 0


def report(text):
    nodes, stages, pauses, resumed = {}, {}, {}, set()
    for raw in text.splitlines():
        m = REC.search(raw.strip().rstrip("`").strip())
        if not m:
            continue
        kind, rid, f = m.group(1), m.group(2), fields(m.group(3))
        if kind == "NODE":
            n = nodes.setdefault(rid, {"status": "", "route": "", "attempts": 0,
                                       "tokens": 0, "ms": 0, "calls": 0, "traced": 0})
            n["status"] = f.get("STATUS", "").split()[0].lower() if f.get("STATUS") else n["status"]
            if f.get("ROUTE"):
                n["route"] = f["ROUTE"]
            st, r = n["status"], f.get("REASON", "").lower()
            if st in ("verified", "failed") or (st == "blocked" and r in ("check", "judge", "crash", "no-artifact")):
                n["attempts"] += 1
        elif kind == "STAGE":
            stages[rid] = f.get("STATUS", "").split()[0].lower() if f.get("STATUS") else ""
        elif kind == "TRACE":
            n = nodes.setdefault(rid, {"status": "", "route": "", "attempts": 0,
                                       "tokens": 0, "ms": 0, "calls": 0, "traced": 0})
            if any((f.get(k) or "").strip() == "?" for k in ("TOKENS", "MS")):
                n["unknown"] = n.get("unknown", 0) + 1
            n["tokens"] += num(f.get("TOKENS"))
            n["ms"] += num(f.get("MS"))
            n["calls"] += num(f.get("CALLS"))
            n["traced"] += 1
            if f.get("MODEL") and not n["route"]:
                n["route"] = f"{f['MODEL']}/{f.get('EFFORT', '?')}"
        elif kind == "PAUSE":
            pauses[rid] = f.get("ASK", "")
        else:
            resumed.add(rid)
    if not nodes and not stages:
        return None
    tot = {k: sum(n[k] for n in nodes.values()) for k in ("tokens", "ms", "calls", "attempts", "traced")}
    tot["unknown"] = sum(n.get("unknown", 0) for n in nodes.values())
    top = max(nodes.items(), key=lambda kv: kv[1]["tokens"], default=(None, None))
    return {"nodes": nodes, "stages": stages, "totals": tot,
            "most_expensive": top[0] if top[1] and top[1]["tokens"] else None,
            "untraced_attempts": max(tot["attempts"] - tot["traced"], 0),
            "open_pauses": {k: v for k, v in pauses.items() if k not in resumed}}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("file", nargs="?", default="-")
    ap.add_argument("--json", action="store_true", help="print the report as JSON")
    a = ap.parse_args()
    try:
        text = sys.stdin.read() if a.file == "-" else open(a.file, encoding="utf-8").read()
    except OSError as e:
        print(f"[ledger-report] ERROR: {e}", file=sys.stderr)
        return 2
    r = report(text)
    if r is None:
        print("[ledger-report] ERROR: no NODE or STAGE records found", file=sys.stderr)
        return 2
    if a.json:
        print(json.dumps(r, indent=2))
        return 0
    print(f"{'node':<14}{'status':<10}{'tries':>6}  {'route':<16}{'tokens':>9}{'secs':>8}{'calls':>7}")
    for rid, n in r["nodes"].items():
        print(f"{rid:<14}{n['status']:<10}{n['attempts']:>6}  {n['route']:<16}{n['tokens']:>9}"
              f"{n['ms'] / 1000:>8.1f}{n['calls']:>7}")
    t = r["totals"]
    print(f"{'TOTAL':<14}{'':<10}{t['attempts']:>6}  {'':<16}{t['tokens']:>9}{t['ms'] / 1000:>8.1f}{t['calls']:>7}")
    if r["stages"]:
        print("stages: " + ", ".join(f"{k}={v}" for k, v in r["stages"].items()))
    if r["most_expensive"]:
        print(f"most expensive node: {r['most_expensive']}")
    if t["unknown"]:
        print(f"note: {t['unknown']} TRACE line(s) report '?' for tokens or time — the surface hid them; totals are a lower bound")
    if r["untraced_attempts"]:
        print(f"note: {r['untraced_attempts']} attempt(s) have no TRACE line — costs are a lower bound")
    for k, v in r["open_pauses"].items():
        print(f"open PAUSE {k}: {v}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
