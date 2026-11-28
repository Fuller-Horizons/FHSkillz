#!/usr/bin/env python3
"""SessionStart hook: spot an unfinished jail-orchestrate / jail-flow run and offer to resume it.

Looks for ledger.md in the session's working folder and one level below.
If a ledger fails the run exit test because work is still open (pending or
failed nodes or stages, an unanswered PAUSE, an open RUNNING lease), it
prints one line of context so the agent offers a resume: append a RESTART
record, then redo only pending/failed work. Never blocks, never edits.
"""
import importlib.util
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _common as C  # noqa: E402

OPEN = ("is still pending", "is still failed", "never resumed", "never closed")


def find_ledgers(cwd):
    out = []
    try:
        top = os.path.join(cwd, "ledger.md")
        if os.path.isfile(top):
            out.append(top)
        for d in sorted(os.listdir(cwd))[:200]:
            p = os.path.join(cwd, d, "ledger.md")
            if not d.startswith(".") and os.path.isfile(p):
                out.append(p)
    except OSError:
        pass
    return out[:5]


def main():
    if C.mode("RESUME") == "off":
        return 0
    ev = C.read_event()
    cwd = ev.get("cwd") or os.getcwd()
    ledgers = find_ledgers(cwd)
    if not ledgers:
        return 0
    lint_path = os.path.join(C.plugin_root(), "skills", "jail-py-toolkit", "scripts", "ledger-lint.py")
    spec = importlib.util.spec_from_file_location("ledger_lint", lint_path)
    ll = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ll)
    notes = []
    for p in ledgers:
        try:
            text = open(p, encoding="utf-8").read()
        except OSError:
            continue
        latest, errors, _ = ll.lint(text, final=True)
        if latest is None:
            continue
        open_items = [e for e in errors if any(k in e for k in OPEN)]
        if open_items:
            rel = os.path.relpath(p, cwd)
            notes.append(f"{rel} ({len(open_items)} open item(s))")
    if notes:
        C.log_decision("resume_nudge", "unfinished ledger found", "AUTO", "approved", "auto")
        print("FHSkillz: unfinished run(s): " + "; ".join(notes) + ". Offer to resume: read the ledger, "
              "run ledger-lint, append `RESTART | at=<last line> | by=<you> | ts=<now>`, then redo only "
              "pending/failed work (jail-orchestrate).")
    return 0


if __name__ == "__main__":
    C.run(main)
