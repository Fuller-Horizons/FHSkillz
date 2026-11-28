#!/usr/bin/env python3
"""ledger-snapshot.py — write the run state of a jail-orchestrate / jail-flow ledger.

Builds the canonical state (each node's latest status, artifact and TRY;
each stage's latest status; open PAUSE ids) from the records before a given
line, writes it as JSON, and prints the 8-hex hash to put on the STAGE
record:  STAGE <name> | STATUS: ... | SNAP: <file>#<hash>

ledger-lint recomputes the hash from the ledger and from the file, so a
snapshot that no longer matches the ledger (an edited record, a lost line)
is caught on resume. Without code, write the same JSON by hand; the hash is
optional then and the linter only checks the file when it is present.

Usage:  ledger-snapshot.py LEDGER [--before LINE] [--out FILE]
        (default: state of the whole ledger, printed to stdout)
Exit: 0 written · 2 usage/IO/no records. Stdlib only.
"""
import argparse
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def _lint():
    spec = importlib.util.spec_from_file_location("ledger_lint", os.path.join(HERE, "ledger-lint.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("ledger")
    ap.add_argument("--before", type=int, help="state from the records before this line (the STAGE record's line)")
    ap.add_argument("--out", help="write the JSON here (else stdout)")
    a = ap.parse_args()
    try:
        text = open(a.ledger, encoding="utf-8").read()
    except OSError as e:
        print(f"[ledger-snapshot] ERROR: {e}", file=sys.stderr)
        return 2
    ll = _lint()
    before = a.before or len(text.splitlines()) + 1
    state = ll.snapshot_state(text, before)
    if not state["nodes"] and not state["stages"]:
        print("[ledger-snapshot] ERROR: no NODE or STAGE records before that line", file=sys.stderr)
        return 2
    body = json.dumps(state, indent=2, sort_keys=True)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as fh:
            fh.write(body + "\n")
    else:
        print(body)
    print(f"[ledger-snapshot] SNAP: {a.out or '<file>'}#{ll.state_hash(state)}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
