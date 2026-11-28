#!/usr/bin/env python3
"""ledger-lint.py — verify a jail-orchestrate / jail-flow resume ledger.

The ledger is append-only: one record per STATE CHANGE, never edited. The
latest record for an id wins; GATE, TOOLS and WHY carry forward from earlier
records of the same node. History matters too: caps, approvals, dependency
timing and stage order are checked in file order. Any other line is ignored,
so the ledger can sit inside markdown or a chat transcript — but a line that
looks like a record and doesn't parse is an error.

  NODE <id> | STATUS: pending|verified|blocked|failed | DEPS: <ids or -> |
       ARTIFACT: <ref or -> | GATE: AUTO|BATCHABLE|PER-ACTION|NEVER
       [| ROUTE: <frontier|fast>/<low|med|high> | n/a] [| TRY: 0-2]
       [| REASON: check|judge|crash|no-artifact|brief|gate|input]
       [| JUDGE: independent|self] [| WHY: <text>] [| TOOLS: <list>]
       [| REWRITE: 1] [| REWORK: 1]
  STAGE <contract|prompt|orchestrate|verify> | STATUS: pending|verified|
       blocked|failed|skipped | ARTIFACT: <ref or -> [| REWORK: 1]
       [| REASON: <text>]
  GATE-RECORD | action=<> | tier=<NEVER|PER-ACTION|BATCHABLE|AUTO> |
       approver=<> | ts=<ISO8601 or -> | result=<approved|denied|pending>
       [| node=<id>] [| performed=no]

Node rules (always): enums; GATE on the node's first record; `verified`
needs a real ARTIFACT and a JUDGE, and TRY >= 1 when TRY is used; `failed |
REASON: check` and `blocked | REASON: brief` need a real ARTIFACT (check
output / quoted brief text); REASON only on failed/blocked; frontier starts
need WHY; DEPS never change; a record dispatched (TRY >= 1) or verified only
after every DEPS node is verified earlier in the file; TRY rises by at most 1,
drops to 0 only on a record with REWRITE: 1 (after a brief block) or
REWORK: 1; at most 2 attempts per series; a retry is one step up the ladder
(effort first, then tier at the same effort; frontier/high retries on the
same route) and keeps its ROUTE field; a brief-fix rerun keeps the
pre-block route; a verified node changes again only on a REWORK: 1 record;
NEVER nodes are never dispatched; PER-ACTION/BATCHABLE nodes are dispatched
only after an approved GATE-RECORD naming them (node=<id>), and re-dispatched
after a failure only after a fresh one; TOOLS that look side-effecting need a
GATE above AUTO; DEPS acyclic.
GATE-RECORD rules: tier/result enums; NEVER is never approved; an approved
PER-ACTION/BATCHABLE record names an approver.
Flow rules (automatic when any STAGE record exists, or with --flow): stage
order in file time; REWORK only on STAGE verify, value 1, only on its first
failed record, and that record must be followed by NODE work and a verified
orchestrate before verify can pass again; verify fails at most twice and is
never verified after the second failure (close it `blocked`); verify
`skipped` only on a STOP; orchestrate `skipped` only on a STOP or when
contract and prompt are both skipped; NODE records after a STOP are errors;
orchestrate verified needs NODE records, all verified; a partial (verify
verified while orchestrate is blocked) needs an approved GATE-RECORD whose
action mentions "partial".
With --final (the exit test): at least one NODE or STAGE record; nothing
latest-`pending` or `failed`; no `user-reported:` artifact on a verified
record; no latest GATE-RECORD (keyed by node, else action) pending, or
denied without performed=no; more than one node → exactly one sink (the
merge); in flow ledgers, all four stages and a GATE-RECORD for each approval
pass before the first NODE (two passes when nodes exist, else one).
With --root DIR: path-like ARTIFACTs on verified and failed-check records
must exist inside DIR (no escaping it); the count of unchecked artifacts is
printed. Shape, not truth: open the artifacts.

Usage:  ledger-lint.py FILE|- [--flow] [--final] [--root DIR]
        ledger-lint.py --selftest
Exit: 0 pass · 1 errors · 2 usage/IO/no records. Stdlib only.
"""
import argparse
import os
import re
import sys

NODE_STATUS = {"pending", "verified", "blocked", "failed"}
STAGE_STATUS = NODE_STATUS | {"skipped"}
NODE_REASON = {"check", "judge", "crash", "no-artifact", "brief", "gate", "input"}
ATTEMPT_REASONS = {"check", "judge", "crash", "no-artifact"}
STAGES = ["contract", "prompt", "orchestrate", "verify"]
TIERS = {"frontier", "fast"}
EFF = {"low": 0, "med": 1, "high": 2}
JUDGES = {"independent", "self"}
GATE_NORM = {"auto": "AUTO", "batch": "BATCHABLE", "batchable": "BATCHABLE",
             "per-action": "PER-ACTION", "never": "NEVER"}
GATE_TIERS = {"NEVER", "PER-ACTION", "BATCHABLE", "AUTO"}
GATE_RESULTS = {"approved", "denied", "pending"}
WEAK = re.compile(r"^\s*(-+|—|\.+|\?+|<.*>)\s*$|placeholder|\btbd\b|\btodo\b|\bpending\b|"
                  r"\bunknown\b|agent says|says done|said done|^\s*n/a\s*$", re.I)
SIDEFX_TOOLS = re.compile(r"send|email|mail|publish|post|deploy|transfer|payment|\bpay\b|"
                          r"delete|push|purchase|charge|sms|tweet", re.I)
RECORD = re.compile(r"(?:^|[\s`>*-])(NODE|STAGE)\s+([A-Za-z0-9_.-]+)\s*\|(.*)$")
GATE_RE = re.compile(r"(?:^|[\s`>*-])GATE-RECORD\s*\|(.*)$")
LOOKS_LIKE = re.compile(r"(?i)\b(node|stage)\b[^|\n]*\|\s*status\s*:")
PATHLIKE = re.compile(r"^[\w.\-/]+\.[A-Za-z0-9]{1,8}$|^[\w.\-]+/[\w.\-/]+$")
STOP = re.compile(r"^\s*stop\b", re.I)


def weak(art):
    return not art or WEAK.search(art) is not None or not re.search(r"[A-Za-z0-9]", art)


def status_of(f):
    return f.get("STATUS", "").split()[0].lower() if f.get("STATUS") else ""


def parse(text):
    records, gates, errors = [], [], []
    for n, raw in enumerate(text.splitlines(), 1):
        line = raw.strip().rstrip("`").strip()
        g = GATE_RE.search(line)
        if g:
            kv = {}
            for part in g.group(1).split("|"):
                part = part.strip()
                if not part:
                    continue
                if "=" not in part:
                    errors.append(f"line {n}: GATE-RECORD field without key=value — {part!r}")
                    continue
                k, v = part.split("=", 1)
                kv[k.strip().lower()] = v.strip()
            gates.append((kv, n))
            continue
        m = RECORD.search(line)
        if not m:
            if LOOKS_LIKE.search(line):
                errors.append(f"line {n}: looks like a ledger record but doesn't parse (write `NODE <id> | STATUS: ...`)")
            continue
        kind, rid, rest = m.group(1), m.group(2), m.group(3)
        fields = {}
        for part in rest.split("|"):
            part = part.strip()
            if not part:
                continue
            if ":" not in part:
                errors.append(f"line {n}: field without 'KEY: value' — {part!r}")
                continue
            k, v = part.split(":", 1)
            fields[k.strip().upper()] = v.strip()
        records.append((kind, rid, fields, n))
    return records, gates, errors


def _int(f, key, lo, hi, where, errors):
    if key not in f:
        return None
    try:
        v = int(f[key])
    except ValueError:
        errors.append(f"{where}: {key} {f[key]!r} is not an integer")
        return None
    if not lo <= v <= hi:
        errors.append(f"{where}: {key} {v} outside {lo}..{hi}")
    return v


def route_of(f):
    r = f.get("ROUTE", "").lower().strip()
    if not r or r == "n/a":
        return None
    tier, _, eff = r.partition("/")
    return (tier, eff) if tier in TIERS and eff in EFF else None


def one_step(prev, new):
    (pt, pe), (nt, ne) = prev, new
    if pt == "frontier" and pe == "high":
        return new == prev
    if nt == pt and EFF[ne] == EFF[pe] + 1:
        return True
    return pt == "fast" and pe == "high" and nt == "frontier" and ne == "high"


def lint(text, flow=False, final=False, root=None):
    records, gates, errors = parse(text)
    if not records and not gates:
        return None, ["no NODE, STAGE or GATE-RECORD records found"], {}
    flow = flow or any(k == "STAGE" for k, _, _, _ in records)
    info = {"unchecked": 0}
    history = {}
    for kind, rid, f, n in records:
        history.setdefault((kind, rid), []).append((status_of(f), f, n))

    # ---- per-record checks ----
    for kind, rid, f, n in records:
        where = f"line {n} ({kind} {rid})"
        status = status_of(f)
        allowed = NODE_STATUS if kind == "NODE" else STAGE_STATUS
        if status not in allowed:
            errors.append(f"{where}: STATUS {f.get('STATUS')!r} not in {sorted(allowed)}")
        if "ARTIFACT" not in f:
            errors.append(f"{where}: missing ARTIFACT (use '-' when there is none yet)")
        art = f.get("ARTIFACT", "")
        reason = f.get("REASON", "").strip()
        if status == "verified" and weak(art):
            errors.append(f"{where}: verified with no real ARTIFACT ({art!r})")
        if final and status == "verified" and art.lower().startswith("user-reported"):
            errors.append(f"{where}: verified on a user-reported artifact — record it pending until verify opens it")
        checked = status == "verified" or (kind == "NODE" and status == "failed" and reason.lower() == "check")
        if root and checked and art and not weak(art):
            tok = art.strip().strip("`").split(" ")[0].split("(")[0].strip("`,;\"'")
            if PATHLIKE.match(tok) or tok.startswith("/") or tok.startswith(".."):
                base = os.path.realpath(root)
                p = os.path.realpath(os.path.join(base, tok))
                if tok.startswith("/") or os.path.commonpath([base, p]) != base:
                    errors.append(f"{where}: ARTIFACT {tok!r} points outside --root")
                elif not os.path.exists(p):
                    errors.append(f"{where}: ARTIFACT path {tok!r} not found under --root")
            else:
                info["unchecked"] += 1
        if kind == "NODE":
            r = reason.lower()
            if "DEPS" not in f:
                errors.append(f"{where}: missing DEPS (use '-' for none)")
            if status in ("failed", "blocked") and not r:
                errors.append(f"{where}: {status} needs a REASON")
            if status in ("pending", "verified") and r:
                errors.append(f"{where}: REASON only belongs on failed/blocked")
            if r and r not in NODE_REASON:
                errors.append(f"{where}: REASON {r!r} not in {sorted(NODE_REASON)}")
            if status == "failed" and r == "check" and weak(art):
                errors.append(f"{where}: failed check needs the check output as its ARTIFACT")
            if status == "blocked" and r == "brief" and weak(art):
                errors.append(f"{where}: brief block needs the contradictory brief text quoted in its ARTIFACT")
            t = _int(f, "TRY", 0, 2, where, errors)
            _int(f, "REWRITE", 1, 1, where, errors)
            _int(f, "REWORK", 1, 1, where, errors)
            if status == "verified" and not f.get("JUDGE"):
                errors.append(f"{where}: verified node needs JUDGE: independent|self")
            if status == "verified" and t == 0:
                errors.append(f"{where}: verified at TRY 0 — nothing was dispatched")
            if f.get("JUDGE") and f["JUDGE"].lower() not in JUDGES:
                errors.append(f"{where}: JUDGE {f['JUDGE']!r} not in {sorted(JUDGES)}")
            if f.get("GATE") and f["GATE"].lower() not in GATE_NORM:
                errors.append(f"{where}: GATE {f['GATE']!r} not in AUTO|BATCHABLE|PER-ACTION|NEVER")
            if "ROUTE" in f and f["ROUTE"].lower() != "n/a" and route_of(f) is None:
                errors.append(f"{where}: ROUTE {f['ROUTE']!r} is not <frontier|fast>/<low|med|high> or n/a")
        else:
            if rid not in STAGES:
                errors.append(f"{where}: stage {rid!r} not in {STAGES}")
            if status in ("skipped", "blocked", "failed") and not reason:
                errors.append(f"{where}: {status} stage needs a REASON")
            if "REWORK" in f:
                _int(f, "REWORK", 1, 1, where, errors)
                if rid != "verify":
                    errors.append(f"{where}: REWORK belongs on STAGE verify only")
                elif status != "failed":
                    errors.append(f"{where}: REWORK goes on the failed verify record that starts the rework")

    # ---- gate records ----
    gate_latest = {}
    for kv, n in gates:
        where = f"line {n} (GATE-RECORD)"
        for key in ("action", "tier", "approver", "ts", "result"):
            if key not in kv:
                errors.append(f"{where}: missing {key}=")
        tier = kv.get("tier", "").upper()
        res = kv.get("result", "").lower()
        if tier and tier not in GATE_TIERS:
            errors.append(f"{where}: tier {kv['tier']!r} not in {sorted(GATE_TIERS)}")
        if res and res not in GATE_RESULTS:
            errors.append(f"{where}: result {kv['result']!r} not in {sorted(GATE_RESULTS)}")
        if tier == "NEVER" and res == "approved":
            errors.append(f"{where}: NEVER actions are not approvable in-run")
        if tier in ("PER-ACTION", "BATCHABLE") and res == "approved" and kv.get("approver", "-").strip() in ("", "-"):
            errors.append(f"{where}: approved {tier} record needs a named approver")
        gate_latest[kv.get("node") or kv.get("action", f"#{n}")] = (kv, n)

    def approved_for(node, after, before):
        for kv, n in gates:
            if after < n < before and kv.get("node") == node and kv.get("result", "").lower() == "approved" \
                    and kv.get("tier", "").upper() in ("PER-ACTION", "BATCHABLE"):
                return True
        return False

    # ---- node histories ----
    nodes_hist = {rid: h for (k, rid), h in history.items() if k == "NODE"}
    first_verified = {rid: next((n for s, f, n in h if s == "verified"), None) for rid, h in nodes_hist.items()}
    for rid, hist in nodes_hist.items():
        gate = why = tools = None
        deps0 = None
        prev_t = None
        prev_reason = None
        series_attempts = 0
        last_failed = None          # (route, try, line)
        pre_block_route = None
        last_route = None
        was_verified = False
        last_fail_line = 0
        for i, (status, f, n) in enumerate(hist):
            where = f"line {n} (NODE {rid})"
            if f.get("GATE"):
                gate = GATE_NORM.get(f["GATE"].lower(), f["GATE"].upper())
            if f.get("WHY"):
                why = f["WHY"]
            if f.get("TOOLS"):
                tools = f["TOOLS"]
            if i == 0 and gate is None:
                errors.append(f"{where}: first record needs GATE (AUTO for read-only work)")
            deps = f.get("DEPS", "-").strip()
            if deps0 is None:
                deps0 = deps
            elif deps != deps0:
                errors.append(f"{where}: DEPS changed from {deps0!r} to {deps!r} — scope can't change mid-run")
            if tools and gate == "AUTO" and SIDEFX_TOOLS.search(tools):
                errors.append(f"{where}: TOOLS {tools!r} look side-effecting but GATE is AUTO")
            rt = route_of(f)
            t = None
            if "TRY" in f:
                try:
                    t = int(f["TRY"])
                except ValueError:
                    t = None
            r = f.get("REASON", "").lower()
            reset = t == 0 and prev_t not in (None, 0) and (
                (f.get("REWRITE") == "1" and prev_reason == "brief") or f.get("REWORK") == "1")
            if t is not None and prev_t is None and t > 1:
                errors.append(f"{where}: first record at TRY {t} — attempt 1 is missing")
            if t is not None and prev_t is not None:
                if t == 0 and prev_t > 0 and not reset:
                    errors.append(f"{where}: TRY reset to 0 without REWRITE: 1 after a brief block, or REWORK: 1")
                elif t > prev_t + 1:
                    errors.append(f"{where}: TRY jumped {prev_t} -> {t} — an attempt is missing")
                elif 0 < t < prev_t and f.get("REWORK") != "1":
                    errors.append(f"{where}: TRY went backwards {prev_t} -> {t}")
            if reset or (f.get("REWORK") == "1" and status != "verified"):
                series_attempts = 0
                last_failed = None
                if f.get("REWRITE") == "1" and pre_block_route and rt and rt != pre_block_route:
                    errors.append(f"{where}: a brief-fix rerun keeps its original route {'/'.join(pre_block_route)}")
            if r == "brief" and status == "blocked":
                pre_block_route = rt or last_route
            is_attempt = status in ("failed", "verified") or (status == "blocked" and r in ATTEMPT_REASONS)
            dispatched = is_attempt or (t is not None and t >= 1)
            if is_attempt:
                series_attempts += 1
                if series_attempts > 2:
                    errors.append(f"{where}: more than 2 attempts for this node (one try + one retry)")
            if is_attempt and last_failed and t is not None and last_failed[1] is not None and t == last_failed[1] \
                    and not reset and f.get("REWORK") != "1":
                errors.append(f"{where}: attempt after a failure keeps TRY {t} — every new attempt is TRY + 1")
            if is_attempt and last_failed and t is not None and last_failed[1] is not None and t == last_failed[1] + 1:
                if last_failed[0] and not rt:
                    errors.append(f"{where}: retry drops the ROUTE field the failed attempt had")
                elif last_failed[0] and rt and not one_step(last_failed[0], rt):
                    errors.append(f"{where}: retry {'/'.join(last_failed[0])} -> {'/'.join(rt)} is not one step up the ladder")
            escalated = last_failed and last_failed[0] and last_failed[0][0] == "fast"
            if rt and rt[0] == "frontier" and (t is None or t <= 1) and not why and not escalated:
                errors.append(f"{where}: frontier start needs a one-line WHY")
            if was_verified and status != "verified" and f.get("REWORK") != "1":
                errors.append(f"{where}: verified node re-opened without REWORK: 1")
            if was_verified and status == "verified" and f.get("REWORK") != "1" and is_attempt and i > 0 \
                    and hist[i - 1][0] == "verified":
                errors.append(f"{where}: verified node re-run without REWORK: 1")
            if status == "verified":
                was_verified = True
            elif f.get("REWORK") == "1":
                was_verified = False
            if dispatched or status == "verified":
                for d in [x.strip() for x in deps.split(",") if x.strip()] if deps not in ("-", "none", "") else []:
                    fv = first_verified.get(d)
                    if d in nodes_hist and (fv is None or fv > n):
                        errors.append(f"{where}: dispatched/verified before dependency {d!r} was verified")
            if dispatched and gate == "NEVER":
                errors.append(f"{where}: NEVER node was dispatched")
            if dispatched and gate in ("PER-ACTION", "BATCHABLE") and not approved_for(rid, last_fail_line, n):
                errors.append(f"{where}: {gate} node dispatched without an approved GATE-RECORD (node={rid}) "
                              f"{'after its last failure' if last_fail_line else 'before it'}")
            if status == "failed" or (status == "blocked" and r in ATTEMPT_REASONS):
                last_failed = (rt or last_route, t, n)
                last_fail_line = n
            if rt:
                last_route = rt
            if t is not None:
                prev_t = t
            prev_reason = r

    # ---- latest state, deps graph ----
    latest = {}
    for kind, rid, f, n in records:
        latest[(kind, rid)] = (status_of(f), f, n)
    nodes = {rid: v for (k, rid), v in latest.items() if k == "NODE"}
    deps = {}
    for rid, (status, f, n) in nodes.items():
        raw = f.get("DEPS", "-").strip()
        ids = [] if raw in ("-", "", "none") else [d.strip() for d in raw.split(",") if d.strip()]
        deps[rid] = ids
        for d in ids:
            if d not in nodes:
                errors.append(f"line {n} (NODE {rid}): DEPS names unknown node {d!r}")
    state = {}

    def visit(u, path):
        state[u] = 1
        for v in deps.get(u, []):
            if v not in deps:
                continue
            if state.get(v) == 1:
                errors.append(f"DEPS cycle: {' -> '.join(path + [u, v])}")
            elif state.get(v) is None:
                visit(v, path + [u])
        state[u] = 2
    for u in deps:
        if state.get(u) is None:
            visit(u, [])

    # ---- flow rules ----
    stages = {rid: v for (k, rid), v in latest.items() if k == "STAGE"}
    if flow:
        order = {s: i for i, s in enumerate(STAGES)}
        stage_now = {}
        partial_ok = any(kv.get("result", "").lower() == "approved" and "partial" in kv.get("action", "").lower()
                         for kv, _ in gates)
        for kind, rid, f, n in records:
            if kind != "STAGE" or rid not in order:
                continue
            status = status_of(f)
            if status == "verified":
                for earlier in STAGES[:order[rid]]:
                    es = stage_now.get(earlier)
                    if es in ("verified", "skipped"):
                        continue
                    if rid == "verify" and earlier == "orchestrate" and es == "blocked" and partial_ok and \
                            all(s in ("verified", "blocked") for s, _, _ in nodes.values()):
                        continue
                    errors.append(f"line {n} (STAGE {rid}): verified before stage {earlier!r} ({es or 'missing'})")
            stage_now[rid] = status
        pr = stages.get("prompt")
        is_stop = bool(pr and pr[0] == "blocked" and STOP.match(pr[1].get("REASON", "")))
        if is_stop and nodes:
            errors.append(f"line {pr[2]} (STAGE prompt): STOP, but NODE records exist — nothing is dispatched after a STOP")
        ver, orch = stages.get("verify"), stages.get("orchestrate")
        c, p = stages.get("contract"), stages.get("prompt")
        if ver and ver[0] == "skipped" and not is_stop:
            errors.append(f"line {ver[2]} (STAGE verify): verify is skipped only on a STOP")
        if orch and orch[0] == "skipped" and not is_stop and not (
                c and c[0] == "skipped" and p and p[0] == "skipped"):
            errors.append(f"line {orch[2]} (STAGE orchestrate): skipped only on a STOP or the 'just check this' shortcut")
        vpass = next((n for k, r, g, n in records if k == "STAGE" and r == "verify" and status_of(g) == "verified"), None)
        first_line = {rid: h[0][2] for rid, h in nodes_hist.items()}
        close_nodes = {rid for rid, ln in first_line.items() if vpass is not None and ln > vpass}
        for rid, hist in nodes_hist.items():
            gate = next((GATE_NORM.get(f["GATE"].lower(), "") for _, f, _ in hist if f.get("GATE")), None)
            for s_, f_, n_ in hist:
                t_ = f_.get("TRY", "")
                dispatched_ = s_ in ("verified", "failed") or (t_.isdigit() and int(t_) >= 1)
                if rid in close_nodes:
                    if gate not in ("PER-ACTION", "BATCHABLE", "NEVER"):
                        errors.append(f"line {n_} (NODE {rid}): only gated delivery steps run after verify passes")
                        break
                elif dispatched_ and gate in ("PER-ACTION", "BATCHABLE") and (vpass is None or n_ < vpass):
                    errors.append(f"line {n_} (NODE {rid}): {gate} delivery ran before STAGE verify passed — deliver at the close")
                    break
        if orch and orch[0] == "verified":
            if not nodes:
                errors.append(f"line {orch[2]} (STAGE orchestrate): verified with no NODE records")
            pend = [rid for rid, (s, f, n) in nodes.items() if s != "verified" and rid not in close_nodes]
            if pend:
                errors.append(f"line {orch[2]} (STAGE orchestrate): verified while nodes are not verified: {', '.join(sorted(pend))}")
        vh = history.get(("STAGE", "verify"), [])
        fails = [(i, f, n) for i, (s, f, n) in enumerate(vh) if s == "failed"]
        if len(fails) > 2:
            errors.append("STAGE verify: failed more than twice (cap: one rework per run)")
        for j, (i, f, n) in enumerate(fails):
            followed = i < len(vh) - 1
            if j == 0 and followed and vh[i + 1][0] != "blocked" and f.get("REWORK") != "1":
                errors.append(f"line {n} (STAGE verify): failed verify followed by more work needs REWORK: 1 on this record")
            if j == 1 and f.get("REWORK"):
                errors.append(f"line {n} (STAGE verify): only one rework per run — close this one blocked")
        if len(fails) >= 2 and any(s == "verified" and n > fails[1][2] for s, f, n in vh):
            errors.append("STAGE verify: verified after two failures — the cap stops the run at the second failure")
        if fails:
            i, f, n = fails[0]
            later_pass = [m for s, g, m in vh[i + 1:] if s == "verified"]
            if later_pass:
                m = later_pass[0]
                node_work = any(k == "NODE" and n < ln < m for k, _, _, ln in records)
                orch_ok = any(k == "STAGE" and r == "orchestrate" and status_of(g) == "verified" and n < ln < m
                              for k, r, g, ln in records)
                if not (node_work and orch_ok):
                    errors.append(f"line {m} (STAGE verify): passed after a failure with no rework (NODE records and a verified orchestrate) in between")

    # ---- exit test ----
    if final:
        if not nodes and not stages:
            errors.append("--final: no NODE or STAGE records — there is no run to close")
        for (kind, rid), (status, f, n) in latest.items():
            if status in ("pending", "failed"):
                errors.append(f"--final: {kind} {rid} is still {status} (must be verified, or blocked and surfaced{'' if kind == 'NODE' else ', or skipped'})")
        for key, (kv, n) in gate_latest.items():
            res = kv.get("result", "").lower()
            if res == "pending":
                errors.append(f"--final: line {n} GATE-RECORD still pending — the action can't run or close as approved")
            elif res == "denied" and kv.get("performed", "").lower() != "no":
                errors.append(f"--final: line {n} GATE-RECORD denied — add performed=no to show the action did not run")
        if len(nodes) > 1 and all(s == "verified" for s, _, _ in nodes.values()):
            depended = {d for ids in deps.values() for d in ids}
            sinks = [x for x in nodes if x not in depended]
            if len(sinks) != 1:
                errors.append(f"--final: {len(sinks)} end nodes ({', '.join(sorted(sinks))}) — record the merge as one node that depends on the rest")
        if flow and stages:
            missing = [s for s in STAGES if s not in stages]
            if missing:
                errors.append(f"--final --flow: missing STAGE record(s): {', '.join(missing)}")
            first_node = min((n for k, _, _, n in records if k == "NODE"), default=None)
            need = 2 if first_node else 1
            before = [n for _, n in gates if first_node is None or n < first_node]
            if len(before) < need:
                errors.append(f"--final --flow: {len(before)} GATE-RECORD(s) before the work — record each approval pass "
                              f"({'after the contract and again before stage 3' if need == 2 else 'after the contract'}), `action=none` if empty")
    return latest, errors, info


SELFTEST = [
    ("node-good", "pass", ["--final"],
     "NODE a | STATUS: pending | DEPS: - | ARTIFACT: - | GATE: AUTO | ROUTE: fast/med | TRY: 0\n"
     "NODE a | STATUS: verified | DEPS: - | ARTIFACT: out/a.json | ROUTE: fast/med | TRY: 1 | JUDGE: independent\n"
     "NODE b | STATUS: pending | DEPS: a | ARTIFACT: - | GATE: AUTO | ROUTE: frontier/high | TRY: 0 | WHY: merge\n"
     "NODE b | STATUS: verified | DEPS: a | ARTIFACT: out/b.md | ROUTE: frontier/high | TRY: 1 | JUDGE: independent\n"),
    ("node-bad", "fail", ["placeholder", "TRY 3", "needs a REASON", "WHY", "cycle", "needs JUDGE", "needs GATE"],
     "NODE a | STATUS: verified | DEPS: b | ARTIFACT: <placeholder> | GATE: AUTO | TRY: 3\n"
     "NODE b | STATUS: failed | DEPS: a | ARTIFACT: - | GATE: AUTO | ROUTE: frontier/med | TRY: 1\n"
     "NODE c | STATUS: verified | DEPS: - | ARTIFACT: out/c.md | TRY: 1\n"),
    ("caps", "fail", ["more than 2 attempts", "TRY reset to 0", "not one step up"],
     "NODE a | STATUS: failed | DEPS: - | ARTIFACT: c1.log | GATE: AUTO | ROUTE: fast/low | TRY: 1 | REASON: check\n"
     "NODE a | STATUS: failed | DEPS: - | ARTIFACT: c2.log | ROUTE: fast/med | TRY: 2 | REASON: check\n"
     "NODE a | STATUS: pending | DEPS: - | ARTIFACT: - | ROUTE: fast/med | TRY: 0\n"
     "NODE a | STATUS: failed | DEPS: - | ARTIFACT: c3.log | ROUTE: fast/med | TRY: 1 | REASON: check\n"
     "NODE a | STATUS: verified | DEPS: - | ARTIFACT: c4.log | ROUTE: frontier/high | TRY: 2 | JUDGE: self\n"),
    ("brief-reset-ok", "pass", [],
     "NODE n | STATUS: pending | DEPS: - | ARTIFACT: - | GATE: AUTO | ROUTE: fast/med | TRY: 0\n"
     "NODE n | STATUS: blocked | DEPS: - | ARTIFACT: brief says 'short but exhaustive' | ROUTE: fast/med | TRY: 1 | REASON: brief\n"
     "NODE n | STATUS: pending | DEPS: - | ARTIFACT: - | ROUTE: fast/med | TRY: 0 | REWRITE: 1\n"
     "NODE n | STATUS: verified | DEPS: - | ARTIFACT: out/n.md | ROUTE: fast/med | TRY: 1 | JUDGE: independent\n"),
    ("gated", "fail", ["without an approved GATE-RECORD", "NEVER actions are not approvable", "needs a named approver", "NEVER node was dispatched"],
     "GATE-RECORD | action=deploy | tier=NEVER | approver=user | ts=- | result=approved\n"
     "GATE-RECORD | action=email | tier=PER-ACTION | approver=- | ts=- | result=approved\n"
     "NODE s | STATUS: verified | DEPS: - | ARTIFACT: logs/sent.log | GATE: PER-ACTION | TRY: 1 | JUDGE: independent\n"
     "NODE d | STATUS: failed | DEPS: s | ARTIFACT: logs/d.log | GATE: NEVER | TRY: 1 | REASON: check\n"),
    ("gated-retry", "fail", ["after its last failure"],
     "GATE-RECORD | action=send report | tier=PER-ACTION | approver=jonathan | ts=2026-11-26T15:00Z | result=approved | node=s\n"
     "NODE s | STATUS: failed | DEPS: - | ARTIFACT: logs/send-1.log | GATE: PER-ACTION | TOOLS: email | TRY: 1 | REASON: crash\n"
     "NODE s | STATUS: verified | DEPS: - | ARTIFACT: logs/send-2.log | TRY: 2 | JUDGE: independent\n"),
    ("gated-ok", "pass", ["--final"],
     "GATE-RECORD | action=send report | tier=PER-ACTION | approver=jonathan | ts=2026-11-26T15:00Z | result=approved | node=s\n"
     "NODE s | STATUS: verified | DEPS: - | ARTIFACT: logs/sent.log | GATE: PER-ACTION | TOOLS: email | TRY: 1 | JUDGE: independent\n"),
    ("flow-good", "pass", ["--flow", "--final"],
     "GATE-RECORD | action=none | tier=AUTO | approver=- | ts=- | result=approved\n"
     "STAGE contract | STATUS: verified | ARTIFACT: contract.md\n"
     "GATE-RECORD | action=none (briefs) | tier=AUTO | approver=- | ts=- | result=approved\n"
     "STAGE prompt | STATUS: verified | ARTIFACT: briefs.md\n"
     "NODE n1 | STATUS: verified | DEPS: - | ARTIFACT: out/n1.md | GATE: AUTO | ROUTE: fast/med | TRY: 1 | JUDGE: independent\n"
     "STAGE orchestrate | STATUS: verified | ARTIFACT: ledger.md\n"
     "STAGE verify | STATUS: failed | ARTIFACT: verdict-1.md | REASON: criterion 2 | REWORK: 1\n"
     "NODE n1 | STATUS: pending | DEPS: - | ARTIFACT: - | ROUTE: fast/med | TRY: 0 | REWORK: 1\n"
     "NODE n1 | STATUS: verified | DEPS: - | ARTIFACT: out/n1-v2.md | ROUTE: fast/med | TRY: 1 | JUDGE: independent\n"
     "STAGE orchestrate | STATUS: verified | ARTIFACT: ledger.md (rework)\n"
     "STAGE verify | STATUS: verified | ARTIFACT: verdict-2.md\n"),
    ("flow-stop", "pass", ["--flow", "--final"],
     "GATE-RECORD | action=none | tier=AUTO | approver=- | ts=- | result=approved\n"
     "STAGE contract | STATUS: verified | ARTIFACT: contract.md\n"
     "STAGE prompt | STATUS: blocked | ARTIFACT: fit-check.md | REASON: stop\n"
     "STAGE orchestrate | STATUS: skipped | ARTIFACT: - | REASON: stop\n"
     "STAGE verify | STATUS: skipped | ARTIFACT: - | REASON: stop\n"),
    ("flow-bad", "fail", ["--final", "missing STAGE", "GATE-RECORD", "skipped only on a STOP", "REWORK belongs", "not verified"],
     "STAGE prompt | STATUS: skipped | ARTIFACT: - | REASON: briefs supplied | REWORK: 1\n"
     "NODE n1 | STATUS: blocked | DEPS: - | ARTIFACT: lint.log | GATE: AUTO | REASON: check\n"
     "STAGE orchestrate | STATUS: verified | ARTIFACT: ledger.md\n"
     "STAGE verify | STATUS: skipped | ARTIFACT: - | REASON: stopped caring\n"),
    ("flow-gates-final", "fail", ["--final", "still pending", "performed=no", "after a STOP"],
     "GATE-RECORD | action=send 20 emails | tier=PER-ACTION | approver=- | ts=- | result=pending\n"
     "GATE-RECORD | action=publish | tier=PER-ACTION | approver=user | ts=- | result=denied\n"
     "STAGE contract | STATUS: verified | ARTIFACT: contract.md\n"
     "STAGE prompt | STATUS: blocked | ARTIFACT: fit.md | REASON: stop\n"
     "NODE n1 | STATUS: blocked | DEPS: - | ARTIFACT: x.md | GATE: AUTO | REASON: gate\n"
     "STAGE orchestrate | STATUS: skipped | ARTIFACT: - | REASON: stop\n"
     "STAGE verify | STATUS: skipped | ARTIFACT: - | REASON: stop\n"),
    ("flow-rework-rules", "fail", ["needs REWORK: 1 on this record", "goes on the failed verify record", "no rework"],
     "STAGE verify | STATUS: failed | ARTIFACT: v1.md | REASON: c2\n"
     "STAGE verify | STATUS: verified | ARTIFACT: v2.md | REWORK: 1\n"),
    ("flow-verify-cap", "fail", ["after two failures", "only one rework"],
     "STAGE verify | STATUS: failed | ARTIFACT: v1.md | REASON: c1 | REWORK: 1\n"
     "NODE a | STATUS: verified | DEPS: - | ARTIFACT: a.md | GATE: AUTO | TRY: 1 | JUDGE: self\n"
     "STAGE orchestrate | STATUS: verified | ARTIFACT: l.md\n"
     "STAGE verify | STATUS: failed | ARTIFACT: v2.md | REASON: c1 | REWORK: 1\n"
     "STAGE verify | STATUS: verified | ARTIFACT: v3.md\n"),
    ("same-try-after-fail", "fail", ["keeps TRY 1"],
     "NODE a | STATUS: failed | DEPS: - | ARTIFACT: c.log | GATE: AUTO | TRY: 1 | REASON: check\n"
     "NODE a | STATUS: verified | DEPS: - | ARTIFACT: c2.log | TRY: 1 | JUDGE: self\n"),
    ("flow-deliver-close", "pass", ["--flow", "--final"],
     "GATE-RECORD | action=none | tier=AUTO | approver=- | ts=- | result=approved\n"
     "STAGE contract | STATUS: verified | ARTIFACT: contract.md\n"
     "GATE-RECORD | action=email table | tier=PER-ACTION | approver=- | ts=- | result=pending | node=d1\n"
     "STAGE prompt | STATUS: verified | ARTIFACT: briefs.md\n"
     "NODE n1 | STATUS: verified | DEPS: - | ARTIFACT: out/t.md | GATE: AUTO | TRY: 1 | JUDGE: self\n"
     "STAGE orchestrate | STATUS: verified | ARTIFACT: ledger.md\n"
     "STAGE verify | STATUS: verified | ARTIFACT: verdict.md\n"
     "NODE d1 | STATUS: blocked | DEPS: n1 | ARTIFACT: out/email-draft.md | GATE: PER-ACTION | TRY: 0 | REASON: gate\n"
     "GATE-RECORD | action=email table (no response) | tier=PER-ACTION | approver=none | ts=- | result=denied | node=d1 | performed=no\n"),
    ("flow-deliver-early", "fail", ["delivery ran before STAGE verify passed"],
     "GATE-RECORD | action=email | tier=PER-ACTION | approver=user | ts=- | result=approved | node=d1\n"
     "NODE n1 | STATUS: verified | DEPS: - | ARTIFACT: out/t.md | GATE: AUTO | TRY: 1 | JUDGE: self\n"
     "NODE d1 | STATUS: verified | DEPS: n1 | ARTIFACT: logs/sent.log | GATE: PER-ACTION | TRY: 1 | JUDGE: self\n"
     "STAGE orchestrate | STATUS: verified | ARTIFACT: ledger.md\n"
     "STAGE verify | STATUS: verified | ARTIFACT: verdict.md\n"),
    ("try-skip", "fail", ["attempt 1 is missing"],
     "NODE b | STATUS: verified | DEPS: - | ARTIFACT: out/b.md | GATE: AUTO | TRY: 2 | JUDGE: self\n"),
    ("malformed", "fail", ["--final", "doesn't parse", "no run to close"],
     "NODE: b | STATUS: failed\n**Node c** | status: pending\n"
     "GATE-RECORD | action=none | tier=AUTO | approver=- | ts=- | result=approved\n"),
]


def selftest():
    bad = 0
    for name, expect, needles, text in SELFTEST:
        flags = [x for x in needles if x.startswith("--")]
        want = [x for x in needles if not x.startswith("--")]
        _, errs, _ = lint(text, flow="--flow" in flags, final="--final" in flags)
        joined = "\n".join(errs)
        ok = (not errs) if expect == "pass" else bool(errs) and all(w in joined for w in want)
        print(f"[ledger-lint selftest] {'ok  ' if ok else 'FAIL'} {name}" + ("" if ok else f" -> {errs}"))
        bad += 0 if ok else 1
    print(f"[ledger-lint selftest] {'PASS' if not bad else 'FAIL'} — {len(SELFTEST) - bad}/{len(SELFTEST)}")
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("file", nargs="?", default="-")
    ap.add_argument("--flow", action="store_true", help="apply jail-flow stage rules (automatic when STAGE records exist)")
    ap.add_argument("--final", action="store_true", help="also apply the run exit test")
    ap.add_argument("--root", help="check path-like ARTIFACTs exist inside this directory")
    ap.add_argument("--selftest", action="store_true", help="run the built-in fixtures")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    try:
        text = sys.stdin.read() if a.file == "-" else open(a.file, encoding="utf-8").read()
    except OSError as e:
        print(f"[ledger-lint] ERROR: {e}", file=sys.stderr)
        return 2
    latest, errors, info = lint(text, a.flow, a.final, a.root)
    if latest is None:
        print(f"[ledger-lint] ERROR: {errors[0]}", file=sys.stderr)
        return 2
    n_nodes = sum(1 for k in latest if k[0] == "NODE")
    n_stages = sum(1 for k in latest if k[0] == "STAGE")
    if a.root and info.get("unchecked"):
        print(f"[ledger-lint] note: {info['unchecked']} verified ARTIFACT(s) are not file paths and were not checked under --root")
    if errors:
        for e in errors:
            print(f"[ledger-lint] {e}")
        print(f"[ledger-lint] FAIL — {len(errors)} error(s) · {n_nodes} node(s), {n_stages} stage(s)")
        return 1
    print(f"[ledger-lint] PASS — {n_nodes} node(s), {n_stages} stage(s){' · exit test met' if a.final else ''}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
