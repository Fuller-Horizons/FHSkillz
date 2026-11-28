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

  PAUSE <id> | ASK: <question> | FOR: node=<id>|stage=<name>|gate=<action>
       [| OPTIONS: <a / b>] [| DECIDER: user|contract]
  RESUME <id> | ANSWER: <decision> | BY: <person> | TS: <ISO 8601>
  TRACE <node> | TRY: <n> | MODEL: <> | EFFORT: <> | TOKENS: <n> | MS: <n> | CALLS: <n>
  CAPS | total=<n> | concurrent=<n> | depth=<n> | approver=<contract or person>
  NODE fields also: FANOUT: <prefix>=<count> (on the merge node; items are
  <prefix>.1..N, DEPS may say <prefix>.*), SUBFLOW: <child ledger path> (depth 1).

  RESTART | at=<last line read> | by=<who> | ts=<ISO>
  RUNNING <node> | by=<agent> | until=<ISO lease end>
  FORK | to=<child ledger> | from=<line> | why=<the one change>
  PLAN-NODE <id> | DEPS: <> | GATE: <> [| WHEN: x=verified,...] [| LOOP: max=<n> until=<test>] [| FANOUT: p=<n>]
  PLAN-CHANGE | add=<ids> | drop=<ids> | approver=<person> | ts=<ISO>
  NODE fields also: KEY: <what + to whom> (gated nodes), SENT: yes|no|unknown
  (on the block after a failed side effect), WHEN, LOOP, ITER: <n>,
  MERGE: incremental; STAGE field SNAP: <state file>#<8-hex hash>.

Resume rules: after RESTART a node that was RUNNING first records a crash
(or a gate block), verified work isn't re-run, a lease still valid at the
restart is an error; at most CAPS concurrent RUNNING at once; every RUNNING
closes by --final. Side effects carry a KEY, no two nodes share one, and a
failed one records SENT before any re-send (never after SENT: yes|unknown).
SNAP hashes must match the ledger state before the record (and the file,
with --root). Plan rules: PLAN-NODEs come before work; every NODE is
planned (or added by a PLAN-CHANGE a named person approved), keeps the
planned DEPS, a GATE at least the planned one, and its WHEN/LOOP/FANOUT;
the plan is acyclic and within CAPS. A WHEN node runs only while its
condition holds and is `skipped | REASON: condition` otherwise; ITER climbs
by 1 up to LOOP max; an incremental merge ends after its last item.

Pause rules: RESUME follows its PAUSE, once, BY a named person (never the
agent), with a clock TS; a paused node is not dispatched until resumed; at
--final an unanswered PAUSE needs its node/stage closed blocked. Also: CAPS
above 5 needs an approver; one brief rewrite per node and a second brief
defect keeps it blocked; a node built on a reworked dependency is re-run
after it; FANOUT counts and merge coverage; SUBFLOW ledgers pass the exit
test under --root; GATE-RECORD ts ISO, in time order, never in the future;
a partial is approved by a named person at PER-ACTION after a block; in
flow ledgers work starts only after STAGE prompt is verified/skipped with an
approval pass after the contract, deliveries are approved only after verify
passes, PASS-WITH-FLAGS on a criterion is a failed verify, and verify closes
blocked only with a failure or REASON: awaiting/input/stop/partial.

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
import json
import os
import re
import sys

NODE_STATUS = {"pending", "verified", "blocked", "failed", "skipped"}
STAGE_STATUS = NODE_STATUS
NODE_REASON = {"check", "judge", "crash", "no-artifact", "brief", "gate", "input", "condition"}
ATTEMPT_REASONS = {"check", "judge", "crash", "no-artifact"}
STAGES = ["contract", "prompt", "orchestrate", "verify"]
TIERS = {"frontier", "fast"}
EFF = {"low": 0, "med": 1, "high": 2}
JUDGES = {"independent", "self", "user"}
GATE_NORM = {"auto": "AUTO", "batch": "BATCHABLE", "batchable": "BATCHABLE",
             "per-action": "PER-ACTION", "never": "NEVER"}
GATE_TIERS = {"NEVER", "PER-ACTION", "BATCHABLE", "AUTO"}
GATE_RANK = {"AUTO": 0, "BATCHABLE": 1, "PER-ACTION": 2, "NEVER": 3}
GATE_RESULTS = {"approved", "denied", "pending"}
WEAK = re.compile(r"^\s*(-+|—|\.+|\?+|<.*>)\s*$|placeholder|\btbd\b|\btodo\b|\bpending\b|"
                  r"\bunknown\b|agent says|says done|said done|^\s*n/a\s*$", re.I)
SIDEFX_TOOLS = re.compile(r"send|email|mail|publish|post|deploy|transfer|payment|\bpay\b|stripe|"
                          r"delete|\brm\b|push|commit|purchase|charge|sms|tweet|slack|webhook|upload|s3", re.I)
RECORD = re.compile(r"(?:^|[\s`>*]|- )(NODE|STAGE)\s+([A-Za-z0-9_.-]+)\s*\|(.*)$")
GATE_RE = re.compile(r"(?:^|[\s`>*-])GATE-RECORD\s*\|(.*)$")
LOOKS_LIKE = re.compile(r"(?i)\b(node|stage)\b[^|\n]*\|\s*status\s*:")
PATHLIKE = re.compile(r"^[\w.\-/]+\.[A-Za-z0-9]{1,8}$|^[\w.\-]+/[\w.\-/]+$")
STOP = re.compile(r"^\s*stop\b", re.I)


HEARSAY = re.compile(r"\b(agent|worker|subagent|model)\b.*\b(says|said|reported|reports|claims?)\b|"
                     r"\breported\b.*\b(pass(ed)?|done|green|success|ok)\b", re.I)
SIDEFX_TEXT = re.compile(r"\b(sent|emailed|posted|published|deployed|pushed|paid|charged|transferred|deleted|uploaded)\b", re.I)


def first_token(art):
    return art.strip().strip("`").split(" ")[0].split("(")[0].strip("`,;\"'")


def weak(art):
    if not art or WEAK.search(art) is not None or not re.search(r"[A-Za-z0-9]", art):
        return True
    return bool(HEARSAY.search(art)) and not PATHLIKE.match(first_token(art))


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
    for k, rid, fields, n in records:
        it = fields.get("ITER", "")
        if k == "NODE" and it.isdigit() and int(it) >= 2 and "REWORK" not in fields:
            fields["REWORK"] = "1"
            fields["_ITER"] = it
    ids = {rid for k, rid, _, _ in records if k == "NODE"}
    for k, rid, fields, n in records:
        if "DEPS" in fields and ".*" in fields["DEPS"]:
            out = []
            for d in [x.strip() for x in fields["DEPS"].split(",") if x.strip()]:
                if d.endswith(".*"):
                    pre = d[:-1]
                    kids = sorted((i for i in ids if i.startswith(pre) and i[len(pre):].isdigit()),
                                  key=lambda i: int(i[len(pre):]))
                    out.extend(kids or [d])
                else:
                    out.append(d)
            fields["DEPS"] = ",".join(out)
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
        if re.search(r"(?m)^\s*`?PLAN-NODE\s", text):
            info = {"unchecked": 0}
            wave2_checks(text, [], [], {}, {}, {}, False, False, root, errors, info)
            return {}, errors, info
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
            if status in ("failed", "blocked", "skipped") and not r:
                errors.append(f"{where}: {status} needs a REASON")
            if status == "skipped" and r and r != "condition":
                errors.append(f"{where}: a NODE is skipped only with REASON: condition (its WHEN was false)")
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
    first_verified = {rid: next((n for s, f, n in h if s in ("verified", "skipped")), None) for rid, h in nodes_hist.items()}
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
        incremental = any(f.get("MERGE", "").lower() == "incremental" for _, f, _ in hist)
        when_terms = parse_when(next((f["WHEN"] for _, f, _ in hist if f.get("WHEN")), ""))
        sent_yes = False
        last_fail_line = 0
        for i, (status, f, n) in enumerate(hist):
            where = f"line {n} (NODE {rid})"
            if f.get("GATE"):
                g_new = GATE_NORM.get(f["GATE"].lower(), f["GATE"].upper())
                if gate and GATE_RANK.get(g_new, 0) < GATE_RANK.get(gate, 0):
                    errors.append(f"{where}: GATE lowered {gate} -> {g_new} — a gate only goes up")
                    g_new = gate
                gate = g_new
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
            if status == "verified" and gate == "AUTO" and SIDEFX_TEXT.search(f.get("ARTIFACT", "")) \
                    and not re.search(r"\b(draft|not sent|unsent|dry.?run)\b", f.get("ARTIFACT", ""), re.I):
                errors.append(f"{where}: ARTIFACT reports a side effect ({SIDEFX_TEXT.search(f['ARTIFACT']).group(0)}) but GATE is AUTO")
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
            dispatched = is_attempt or (t is not None and t >= 1 and not (status == "blocked" and r == "gate"))
            if sent_yes and status == "verified" and t == prev_t:
                dispatched = False
            if is_attempt and not (incremental and status == "verified"):
                series_attempts += 1
                if series_attempts > 2:
                    errors.append(f"{where}: more than 2 attempts for this node (one try + one retry)")
            if is_attempt and last_failed and t is not None and last_failed[1] is not None and t == last_failed[1] \
                    and not reset and f.get("REWORK") != "1" and not (sent_yes and status == "verified"):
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
                    and hist[i - 1][0] == "verified" and not incremental:
                errors.append(f"{where}: verified node re-run without REWORK: 1")
            if status == "verified":
                was_verified = True
            elif f.get("REWORK") == "1":
                was_verified = False
            if (dispatched or status == "verified") and not incremental:
                for d in [x.strip() for x in deps.split(",") if x.strip()] if deps not in ("-", "none", "") else []:
                    fv = first_verified.get(d)
                    by_when = any(t[0] == d and t[1] is None and t[2] == "=" and
                                  any(m < n and status_of(g) == t[3] for _, g, m in [(None, gg, mm) for _, gg, mm in nodes_hist.get(d, [])])
                                  for t in when_terms)
                    if d in nodes_hist and (fv is None or fv > n) and not by_when:
                        errors.append(f"{where}: dispatched/verified before dependency {d!r} was verified")
            if dispatched and gate == "NEVER":
                errors.append(f"{where}: NEVER node was dispatched")
            if dispatched and gate in ("PER-ACTION", "BATCHABLE") and not approved_for(rid, last_fail_line, n):
                errors.append(f"{where}: {gate} node dispatched without an approved GATE-RECORD (node={rid}) "
                              f"{'after its last failure' if last_fail_line else 'before it'}")
            if gate in ("PER-ACTION", "BATCHABLE") and i > 0:
                ps, pf, pn = hist[i - 1]
                pr = pf.get("REASON", "").lower()
                if (ps == "failed" or (ps == "blocked" and pr in ATTEMPT_REASONS)) and not (
                        status == "blocked" and r == "gate"):
                    errors.append(f"{where}: gated node after a failed/crashed attempt must go `blocked | REASON: gate` "
                                  f"until a human confirms whether the action ran")
            if status == "blocked" and r == "gate":
                sent_yes = f.get("SENT", "").lower() == "yes"
            if status == "failed" or (status == "blocked" and r in ATTEMPT_REASONS) or \
                    (status == "blocked" and r == "gate" and gate in ("PER-ACTION", "BATCHABLE")):
                if not (status == "blocked" and r == "gate"):
                    last_failed = (rt or last_route, t, n)
                last_fail_line = n
            if rt:
                last_route = rt
            if t is not None:
                prev_t = t
            prev_reason = r

    # ---- caps: CAPS | total=<n> | concurrent=<n> | depth=<n> (defaults 5/3/1) ----
    caps_total = 5
    for line in text.splitlines():
        m = re.search(r"(?:^|[\s`>*-])CAPS\s*\|.*\btotal\s*=\s*(\d+)", line.strip())
        if m:
            caps_total = int(m.group(1))
    dispatches = 0
    for rid, hist in nodes_hist.items():
        for status, f, n in hist:
            r_ = f.get("REASON", "").lower()
            if status in ("failed", "verified") or (status == "blocked" and r_ in ATTEMPT_REASONS):
                if status == "verified" and "TRY" not in f and len(hist) > 1 and hist[-2][0] == "verified":
                    continue
                dispatches += 1
    if dispatches > caps_total:
        errors.append(f"{dispatches} worker dispatches exceed the cap of {caps_total} — raise it only with a "
                      f"`CAPS | total=<n> | approver=<contract or user>` line")
    gated_nodes = {rid for rid, hist in nodes_hist.items()
                   if any(GATE_NORM.get(f.get("GATE", "").lower()) in ("PER-ACTION", "BATCHABLE") for _, f, _ in hist)}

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
            if d in gated_nodes:
                errors.append(f"line {n} (NODE {rid}): depends on gated node {d!r} — side effects run last; nothing builds on them")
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
            pend = [rid for rid, (s, f, n) in nodes.items() if s not in ("verified", "skipped") and rid not in close_nodes]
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

    extra_checks(text, records, gates, nodes_hist, latest, deps, flow, final, root, errors, info)
    wave2_checks(text, records, gates, nodes_hist, latest, deps, flow, final, root, errors, info)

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
        live = {x: v for x, v in nodes.items() if v[0] != "skipped"}
        if len(live) > 1 and all(s == "verified" for s, _, _ in live.values()):
            depended = {d for ids in deps.values() for d in ids}
            sinks = [x for x in live if x not in depended]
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

PAUSE_RE = re.compile(r"(?:^|[\s`>*-])(PAUSE|RESUME|TRACE)\s+([A-Za-z0-9_.-]+)\s*\|(.*)$")
CAPS_RE = re.compile(r"(?:^|[\s`>*-])CAPS\s*\|(.*)$")
ISO = re.compile(r"^\d{4}-\d{2}-\d{2}(T\d{2}:\d{2}(:\d{2})?(\.\d+)?(Z|[+-]\d{2}:?\d{2})?)?$")
NOBODY = {"", "-", "none", "agent", "self", "orchestrator", "claude", "model", "assistant", "ai"}


def kv_fields(rest, sep):
    out = {}
    for part in rest.split("|"):
        part = part.strip()
        if sep in part:
            k, v = part.split(sep, 1)
            out[k.strip().upper() if sep == ":" else k.strip().lower()] = v.strip()
    return out


def extra_checks(text, records, gates, nodes_hist, latest, deps, flow, final, root, errors, info):
    lines = text.splitlines()
    pauses, resumes, traces = {}, {}, []
    for n, raw in enumerate(lines, 1):
        line = raw.strip().rstrip("`").strip()
        m = PAUSE_RE.search(line)
        if not m:
            continue
        kind, rid, f = m.group(1), m.group(2), kv_fields(m.group(3), ":")
        where = f"line {n} ({kind} {rid})"
        if kind == "PAUSE":
            if rid in pauses:
                errors.append(f"{where}: PAUSE id reused — one id per question")
            if not f.get("ASK"):
                errors.append(f"{where}: PAUSE needs ASK: <the question>")
            tgt = f.get("FOR", "")
            if not re.match(r"^(node|stage|gate)=\S+", tgt):
                errors.append(f"{where}: PAUSE needs FOR: node=<id> | stage=<name> | gate=<action>")
            pauses[rid] = (f, n)
        elif kind == "RESUME":
            if rid not in pauses or pauses[rid][1] > n:
                errors.append(f"{where}: RESUME without an earlier PAUSE {rid}")
            if rid in resumes:
                errors.append(f"{where}: PAUSE {rid} already resumed at line {resumes[rid][1]}")
            if not f.get("ANSWER"):
                errors.append(f"{where}: RESUME needs ANSWER: <what the person decided>")
            if f.get("BY", "").strip().lower() in NOBODY:
                errors.append(f"{where}: RESUME needs BY: <the person who answered> — the agent can't answer its own pause")
            if not ISO.match(f.get("TS", "")):
                errors.append(f"{where}: RESUME needs TS: <ISO 8601 clock time>")
            resumes.setdefault(rid, (f, n))
        else:
            traces.append((rid, f, n))
            if rid not in nodes_hist:
                errors.append(f"{where}: TRACE for unknown node {rid!r}")
            for key in ("TOKENS", "MS", "CALLS", "TRY"):
                if key in f and f[key].strip() != "?" and not f[key].replace(",", "").isdigit():
                    errors.append(f"{where}: TRACE {key} {f[key]!r} is not a whole number or '?'")
    # a paused node is not dispatched until resumed
    for pid, (f, pn) in pauses.items():
        tgt = f.get("FOR", "")
        rn = resumes.get(pid, (None, 10 ** 9))[1]
        if tgt.startswith("node="):
            nid = tgt[5:].strip()
            for st, g, ln in nodes_hist.get(nid, []):
                t = g.get("TRY", "")
                if pn < ln < rn and (st in ("verified", "failed") or (t.isdigit() and int(t) >= 1 and st != "blocked")):
                    errors.append(f"line {ln} (NODE {nid}): dispatched while PAUSE {pid} (line {pn}) is unanswered")
                    break
        if final and pid not in resumes:
            kind, _, name = tgt.partition("=")
            key = ("NODE" if kind == "node" else "STAGE", name.strip())
            st = latest.get(key, ("",))[0]
            if kind == "gate":
                held = any(status_of(f) == "blocked" and f.get("REASON", "").lower() == "gate"
                           for (k, _), (_, f, _) in latest.items() if k == "NODE") or \
                    any(kv.get("result", "").lower() == "denied" and kv.get("performed", "").lower() == "no"
                        for kv, _ in gates)
                if not held:
                    errors.append(f"--final: PAUSE {pid} (line {pn}) never resumed — answer it, or close the gated node "
                                  f"`blocked | REASON: gate` (GATE-RECORD denied, performed=no)")
            elif st != "blocked":
                errors.append(f"--final: PAUSE {pid} (line {pn}) never resumed — answer it, or close its {kind} blocked")
    # caps record
    for n, raw in enumerate(lines, 1):
        m = CAPS_RE.search(raw.strip())
        if m:
            c = kv_fields(m.group(1), "=")
            tot = c.get("total", "5")
            if tot.isdigit() and int(tot) > 5 and c.get("approver", "-").strip().lower() in NOBODY:
                errors.append(f"line {n} (CAPS): raising the cap above 5 needs approver=<contract or person>")
    # side effects are judged by someone other than the agent that did them
    for rid, hist in nodes_hist.items():
        g = next((GATE_NORM.get(f.get("GATE", "").lower()) for _, f, _ in hist if f.get("GATE")), None)
        if g in ("PER-ACTION", "BATCHABLE"):
            for s_, f, n in hist:
                if s_ == "verified" and f.get("JUDGE", "").lower() == "self":
                    errors.append(f"line {n} (NODE {rid}): a {g} side effect needs JUDGE: independent or user — "
                                  f"the agent that acted can't confirm its own send")
    # a second brief defect keeps the node blocked
    for rid, hist in nodes_hist.items():
        bb = [n for s_, f, n in hist if s_ == "blocked" and f.get("REASON", "").lower() == "brief"]
        if len(bb) > 1 and any(s_ == "verified" and n > bb[1] for s_, f, n in hist):
            errors.append(f"line {bb[1]} (NODE {rid}): second brief defect — the node stays blocked until the user rewrites the brief")
    # REWRITE at most once per node; stale merges after rework
    for rid, hist in nodes_hist.items():
        rw = [n for s_, f, n in hist if f.get("REWRITE") == "1"]
        if len(rw) > 1:
            errors.append(f"line {rw[1]} (NODE {rid}): second brief rewrite — one per node, then block and ask the user")
    last_ver = {rid: max((n for s_, f, n in h if s_ == "verified"), default=0) for rid, h in nodes_hist.items()}
    reworked = {rid for rid, h in nodes_hist.items() if any(f.get("REWORK") == "1" for _, f, _ in h)}
    for rid, ds in deps.items():
        for d in ds:
            if d in reworked and last_ver.get(rid) and last_ver.get(d, 0) > last_ver[rid]:
                errors.append(f"NODE {rid}: verified on the pre-rework {d} (line {last_ver[rid]} < {last_ver[d]}) — re-run it after {d}")
    # fan-out declarations
    for rid, hist in nodes_hist.items():
        decl = next((f["FANOUT"] for _, f, _ in hist if f.get("FANOUT")), None)
        if not decl:
            continue
        pre, _, cnt = decl.partition("=")
        pre = pre.strip()
        if not cnt.strip().isdigit():
            errors.append(f"NODE {rid}: FANOUT {decl!r} must be <prefix>=<count>")
            continue
        want = {f"{pre}.{k}" for k in range(1, int(cnt) + 1)}
        have = {i for i in nodes_hist if i.startswith(pre + ".") and i[len(pre) + 1:].isdigit()}
        if have != want:
            errors.append(f"NODE {rid}: FANOUT {pre}={cnt} but found {len(have)} item node(s) "
                          f"({', '.join(sorted(want - have)) or 'extra: ' + ', '.join(sorted(have - want))} missing/extra)")
        if not want <= set(deps.get(rid, [])):
            errors.append(f"NODE {rid}: a fan-out merge must depend on every item node ({pre}.*)")
    # subflows (depth 1)
    for rid, hist in nodes_hist.items():
        ref = next((f["SUBFLOW"] for _, f, _ in hist if f.get("SUBFLOW")), None)
        if not ref:
            continue
        if not root:
            info["unchecked"] = info.get("unchecked", 0) + 1
            continue
        base = os.path.realpath(root)
        p = os.path.realpath(os.path.join(base, ref))
        if os.path.commonpath([base, p]) != base or not os.path.isfile(p):
            errors.append(f"NODE {rid}: SUBFLOW {ref!r} not found under --root")
            continue
        child = open(p, encoding="utf-8").read()
        if re.search(r"\|\s*SUBFLOW\s*:", child):
            errors.append(f"NODE {rid}: SUBFLOW {ref!r} has its own SUBFLOW — depth is 1")
        _, cerr, _ = lint(child, final=last_ver.get(rid, 0) > 0, root=os.path.dirname(p))
        for e in cerr[:5]:
            errors.append(f"NODE {rid}: SUBFLOW {ref}: {e}")
    # gate-record timing and identity
    stamps = [(kv.get("ts", "-"), n) for kv, n in gates]
    import datetime as _dt
    tomorrow = (_dt.datetime.now(_dt.timezone.utc) + _dt.timedelta(days=1)).strftime("%Y-%m-%dT%H:%M")
    prev = None
    for ts, n in stamps:
        if ISO.match(ts or "") and ts[:16] > tomorrow:
            errors.append(f"line {n} (GATE-RECORD): ts {ts} is in the future — read the clock")
        if ts not in ("-", "") and not ISO.match(ts):
            errors.append(f"line {n} (GATE-RECORD): ts {ts!r} is not ISO 8601 (or '-')")
        elif ISO.match(ts or ""):
            if prev and ts < prev[0]:
                errors.append(f"line {n} (GATE-RECORD): ts {ts} is earlier than line {prev[1]} ({prev[0]}) — records are written in time order")
            prev = (ts, n)
    blocked_nodes = [n for k, rid, f, n in records if k == "NODE" and status_of(f) == "blocked"]
    for kv, n in gates:
        if "partial" in kv.get("action", "").lower() and kv.get("result", "").lower() == "approved":
            if kv.get("tier", "").upper() not in ("PER-ACTION", "BATCHABLE") or \
                    kv.get("approver", "-").strip().lower() in NOBODY:
                errors.append(f"line {n} (GATE-RECORD): a partial is approved by a named person at PER-ACTION")
            if not blocked_nodes or n < min(blocked_nodes):
                errors.append(f"line {n} (GATE-RECORD): partial approved before anything was blocked — approve it after seeing the gap")
    if not flow:
        return
    # flow: order of work and approvals
    first = {}
    for k, rid, f, n in records:
        first.setdefault((k, rid), n)
    first_node = min((n for k, _, _, n in records if k == "NODE"), default=None)
    vpass = next((n for k, r, g, n in records if k == "STAGE" and r == "verify" and status_of(g) == "verified"), None)
    if first_node:
        ready = [n for k, r, g, n in records if k == "STAGE" and r == "prompt" and status_of(g) in ("verified", "skipped")]
        if not ready or min(ready) > first_node:
            errors.append(f"line {first_node}: work dispatched before STAGE prompt is verified or skipped")
        c0 = first.get(("STAGE", "contract"))
        if c0 and not any(c0 < gn < first_node for _, gn in gates):
            errors.append(f"line {first_node}: no approval pass between the contract (line {c0}) and the first NODE — "
                          f"record pass 2 over the briefs' side effects")
    for kv, n in gates:
        nid = kv.get("node")
        if nid and nid in nodes_hist and vpass and nodes_hist[nid][0][2] > vpass \
                and kv.get("result", "").lower() == "approved" and n < vpass:
            errors.append(f"line {n} (GATE-RECORD): delivery {nid} approved before the result was verified (line {vpass})")
    vh = [(status_of(g), g, n) for k, r, g, n in records if k == "STAGE" and r == "verify"]
    for s_, g, n in vh:
        a = g.get("ARTIFACT", "")
        if s_ == "verified" and re.search(r"pass.with.flags", a, re.I) and re.search(r"criteri|done.check", a, re.I) \
                and not re.search(r"\bno flags?\b|\bnone of the flags\b|(does ?n[o']t|not|never) touch", a, re.I):
            errors.append(f"line {n} (STAGE verify): PASS-WITH-FLAGS on a done-check criterion is a failed verify")
    if vh and vh[-1][0] == "blocked" and not any(s_ == "failed" for s_, _, _ in vh):
        why = vh[-1][1].get("REASON", "").lower()
        if not re.search(r"awaiting|input|stop|partial", why):
            errors.append(f"line {vh[-1][2]} (STAGE verify): closed blocked without a verdict — run verify, or give REASON: awaiting <stage> / input")


W2_RE = re.compile(r"(?:^|[\s`>*-])(RESTART|RUNNING|FORK|FORKED|PLAN-NODE|PLAN-CHANGE)\b\s*([A-Za-z0-9_.*-]*)\s*\|(.*)$")
GATE_RANK_W2 = {"AUTO": 0, "BATCHABLE": 1, "PER-ACTION": 2, "NEVER": 3}


def snapshot_state(text, upto_line=None):
    """Canonical run state from the records before `upto_line` (all if None)."""
    keep = text.splitlines()[: (upto_line - 1) if upto_line else None]
    recs, _, _ = parse("\n".join(keep))
    nodes, stages = {}, {}
    for k, rid, f, n in recs:
        tgt = nodes if k == "NODE" else stages
        st = status_of(f)
        cur = tgt.setdefault(rid, {})
        cur["status"] = st
        if k == "NODE":
            cur["artifact"] = f.get("ARTIFACT", "-")
            if "TRY" in f:
                cur["try"] = f["TRY"]
    pauses, resumed = set(), set()
    for raw in keep:
        m = PAUSE_RE.search(raw.strip().rstrip("`").strip())
        if m and m.group(1) == "PAUSE":
            pauses.add(m.group(2))
        elif m and m.group(1) == "RESUME":
            resumed.add(m.group(2))
    return {"nodes": nodes, "stages": stages, "open_pauses": sorted(pauses - resumed)}


def state_hash(state):
    import hashlib
    return hashlib.sha256(json.dumps(state, sort_keys=True, separators=(",", ":")).encode()).hexdigest()[:8]


WHEN_TERM = re.compile(r"^([A-Za-z0-9_-]+(?:\.\d+)?)(?:\.([A-Za-z_][\w-]*))?\s*(!=|>=|<=|=|>|<)\s*(.+)$")


def parse_when(cond):
    """`x=verified`, `x.broken>0`, `x.lang!=en` → (node, key|None, op, value)."""
    out = []
    for part in [c.strip() for c in re.split(r"[,;]| and ", cond) if c.strip()]:
        m = WHEN_TERM.match(part)
        if m:
            node, key, op, val = m.groups()
            if key is None and node.count(".") == 1 and not node.split(".")[1].isdigit():
                node, key = node.split(".")
            out.append((node, key, op, val.strip().lower()))
    return out


def parse_result(v):
    out = {}
    for part in re.split(r"[;,]", v or ""):
        if "=" in part:
            k, val = part.split("=", 1)
            out[k.strip().lower()] = val.strip().lower()
    return out


def term_true(term, status, result):
    node, key, op, val = term
    have = status if key is None else result.get(key.lower())
    if have is None:
        return False
    try:
        a, b = float(have), float(val)
    except ValueError:
        a, b = have, val
        if op in (">", "<", ">=", "<="):
            return False
    return {"=": a == b, "!=": a != b, ">": a > b, "<": a < b, ">=": a >= b, "<=": a <= b}[op]


def _pauses(lines):
    out = {}
    for n, raw in enumerate(lines, 1):
        m = PAUSE_RE.search(raw.strip().rstrip("`").strip())
        if m and m.group(1) == "PAUSE":
            out.setdefault(m.group(2), (kv_fields(m.group(3), ":"), n))
    return out


def _resume_line(lines, pid):
    for n, raw in enumerate(lines, 1):
        m = PAUSE_RE.search(raw.strip().rstrip("`").strip())
        if m and m.group(1) == "RESUME" and m.group(2) == pid:
            f = kv_fields(m.group(3), ":")
            if f.get("BY", "").strip().lower() not in NOBODY:
                return n
    return None


def wave2_checks(text, records, gates, nodes_hist, latest, deps, flow, final, root, errors, info):
    lines = text.splitlines()
    w2 = []
    for n, raw in enumerate(lines, 1):
        m = W2_RE.search(raw.strip().rstrip("`").strip())
        if m:
            kind, rid, rest = m.group(1), m.group(2), m.group(3)
            sep = ":" if kind == "PLAN-NODE" else "="
            w2.append((kind, rid, kv_fields(rest, sep), n))
    first_node = min((n for k, _, _, n in records if k == "NODE"), default=None)
    caps = {"total": 5, "concurrent": 3}
    for raw in lines:
        m = CAPS_RE.search(raw.strip())
        if m:
            c = kv_fields(m.group(1), "=")
            for k in caps:
                if c.get(k, "").isdigit():
                    caps[k] = int(c[k])

    # ---- plan ----
    plan, plan_lines, added, dropped = {}, {}, {}, {}
    for kind, rid, f, n in w2:
        if kind == "PLAN-NODE":
            if rid in plan:
                errors.append(f"line {n} (PLAN-NODE {rid}): planned twice")
            plan[rid] = f
            plan_lines[rid] = n
            if first_node and n > first_node and rid not in added:
                errors.append(f"line {n} (PLAN-NODE {rid}): added after work started without an approved PLAN-CHANGE")
        elif kind == "PLAN-CHANGE":
            who = f.get("approver", "-").strip().lower()
            if who in NOBODY:
                errors.append(f"line {n} (PLAN-CHANGE): needs approver=<a named person> — the agent can't change its own plan")
            if not ISO.match(f.get("ts", "")):
                errors.append(f"line {n} (PLAN-CHANGE): needs ts=<ISO 8601>")
            for x in [i.strip() for i in f.get("add", "").split(",") if i.strip() and i.strip() != "-"]:
                added[x] = n
            for x in [i.strip() for i in f.get("drop", "").split(",") if i.strip() and i.strip() != "-"]:
                dropped[x] = n
    if plan:
        def planned(nid):
            if nid in plan:
                return plan[nid]
            for pid, f in plan.items():
                if pid.endswith(".*") and nid.startswith(pid[:-1]) and nid[len(pid) - 1:].isdigit():
                    return f
            return None
        for pid, f in plan.items():
            if "DEPS" not in f or "GATE" not in f:
                errors.append(f"line {plan_lines[pid]} (PLAN-NODE {pid}): needs DEPS and GATE")
            for d in [x.strip() for x in f.get("DEPS", "-").split(",") if x.strip() and x.strip() != "-"]:
                if d not in plan and not any(p.endswith(".*") and d.startswith(p[:-1]) for p in plan) and not d.endswith(".*"):
                    errors.append(f"line {plan_lines[pid]} (PLAN-NODE {pid}): DEPS names unplanned node {d!r}")
        # cycle check on the plan
        g = {pid: [x.strip() for x in f.get("DEPS", "-").split(",") if x.strip() and x.strip() != "-"] for pid, f in plan.items()}
        seen = {}

        def visit(u, path):
            seen[u] = 1
            for v in g.get(u, []):
                if seen.get(v) == 1:
                    errors.append(f"plan cycle: {' -> '.join(path + [u, v])}")
                elif v in g and not seen.get(v):
                    visit(v, path + [u])
            seen[u] = 2
        for u in g:
            if not seen.get(u):
                visit(u, [])
        fan = {}
        for f in plan.values():
            m = re.match(r"\s*([\w-]+)\s*=\s*(\d+)", f.get("FANOUT", ""))
            if m:
                fan[m.group(1)] = int(m.group(2))
        size = 0
        for p in plan:
            if p in dropped:
                continue
            size += fan.get(p[:-2], 1) if p.endswith(".*") else 1
        if size > caps["total"]:
            errors.append(f"the plan has {size} nodes (fan-out items counted from FANOUT), over the cap of {caps['total']} — add an approved CAPS line")
        for nid, hist in nodes_hist.items():
            pf = planned(nid)
            n0 = hist[0][2]
            if pf is None:
                errors.append(f"line {n0} (NODE {nid}): not in the plan — add it with an approved PLAN-CHANGE first")
                continue
            if nid in dropped and any(n > dropped[nid] and (s_ in ("verified", "failed")) for s_, f, n in hist):
                errors.append(f"NODE {nid}: dispatched after PLAN-CHANGE dropped it (line {dropped[nid]})")
            pd = sorted(x.strip() for x in pf.get("DEPS", "-").split(",") if x.strip() and x.strip() != "-")
            pd_exp = []
            for d in pd:
                if d.endswith(".*"):
                    pd_exp += sorted(i for i in nodes_hist if i.startswith(d[:-1]) and i[len(d) - 1:].isdigit())
                else:
                    pd_exp.append(d)
            nd = sorted(deps.get(nid, []))
            if sorted(pd_exp) != nd:
                errors.append(f"line {n0} (NODE {nid}): DEPS {','.join(nd) or '-'} differ from the plan ({','.join(pd) or '-'})")
            g_plan = GATE_NORM.get(pf.get("GATE", "").lower(), "")
            g_node = next((GATE_NORM.get(f.get("GATE", "").lower(), "") for _, f, _ in hist if f.get("GATE")), "")
            if g_plan and g_node and GATE_RANK_W2.get(g_node, 0) < GATE_RANK_W2.get(g_plan, 0):
                errors.append(f"line {n0} (NODE {nid}): GATE {g_node} is below the planned {g_plan}")
            for key in ("WHEN", "LOOP", "FANOUT"):
                if pf.get(key) and not any(f.get(key) for _, f, _ in hist):
                    errors.append(f"line {n0} (NODE {nid}): the plan gives {key}: {pf[key]} — carry it on the node")

    # ---- WHEN / skipped ----
    status_at = {}
    for k, rid, f, n in records:
        if k == "NODE":
            status_at.setdefault(rid, []).append((n, status_of(f)))

    def status_before(nid, line):
        st = ""
        for n, s_ in status_at.get(nid, []):
            if n < line:
                st = s_
        return st

    def result_before(nid, line):
        res = {}
        for s_, f, n in nodes_hist.get(nid, []):
            if n < line and f.get("RESULT"):
                res = parse_result(f["RESULT"])
        return res

    def holds(conds, line):
        return all(term_true(t, status_before(t[0], line), result_before(t[0], line)) for t in conds)
    for nid, hist in nodes_hist.items():
        when = next((f["WHEN"] for _, f, _ in hist if f.get("WHEN")), "")
        conds = parse_when(when)
        for s_, f, n in hist:
            t = f.get("TRY", "")
            dispatched = s_ in ("verified", "failed") or (t.isdigit() and int(t) >= 1 and s_ not in ("blocked", "skipped"))
            if conds and dispatched and not holds(conds, n):
                errors.append(f"line {n} (NODE {nid}): dispatched while its WHEN ({when}) is false")
                break
            if s_ == "skipped":
                if not conds:
                    errors.append(f"line {n} (NODE {nid}): skipped without a WHEN — only conditional nodes are skipped")
                elif holds(conds, n):
                    errors.append(f"line {n} (NODE {nid}): skipped although its WHEN ({when}) is true")
        # LOOP / ITER
        loop = next((f["LOOP"] for _, f, _ in hist if f.get("LOOP")), "")
        mx = re.search(r"max\s*=\s*(\d+)", loop)
        iters = [(int(f["ITER"]), n) for _, f, n in hist if f.get("ITER", "").isdigit()]
        if iters and not loop:
            errors.append(f"line {iters[0][1]} (NODE {nid}): ITER without a LOOP: max=<n> until=<test>")
        prev = 1
        for it, n in iters:
            if it not in (prev, prev + 1):
                errors.append(f"line {n} (NODE {nid}): ITER {it} skips from {prev}")
            if mx and it > int(mx.group(1)):
                errors.append(f"line {n} (NODE {nid}): ITER {it} is over LOOP max={mx.group(1)} — stop and report")
            prev = max(prev, it)
        if loop and not re.search(r"until\s*=", loop):
            errors.append(f"NODE {nid}: LOOP needs until=<the test that ends it>")
        # incremental merge must finish after every item
        if any(f.get("MERGE", "").lower() == "incremental" for _, f, _ in hist):
            lastv = max((n for s_, f, n in hist if s_ == "verified"), default=0)
            for d in deps.get(nid, []):
                dv = max((n for s_, f, n in nodes_hist.get(d, []) if s_ == "verified"), default=0)
                if lastv and dv > lastv:
                    errors.append(f"NODE {nid}: incremental merge last verified (line {lastv}) before item {d} (line {dv})")

    # ---- KEY (no double side effects) ----
    keys = {}
    for nid, hist in nodes_hist.items():
        g = next((GATE_NORM.get(f.get("GATE", "").lower()) for _, f, _ in hist if f.get("GATE")), None)
        key = next((f["KEY"] for _, f, _ in hist if f.get("KEY")), None)
        if g in ("PER-ACTION", "BATCHABLE"):
            disp = [n for s_, f, n in hist if s_ in ("verified", "failed") or (f.get("TRY", "").isdigit() and int(f["TRY"]) >= 1 and s_ != "blocked")]
            if disp and not key:
                errors.append(f"line {disp[0]} (NODE {nid}): a gated side effect needs KEY: <what + to whom> so a resume can tell if it already happened")
            for i, (s_, f, n) in enumerate(hist):
                if s_ == "blocked" and f.get("REASON", "").lower() == "gate" and i > 0 and \
                        hist[i - 1][0] in ("failed", "blocked") and hist[i - 1][1].get("REASON", "").lower() != "gate":
                    sent = f.get("SENT", "").lower()
                    if sent not in ("yes", "no", "unknown"):
                        errors.append(f"line {n} (NODE {nid}): after a failed side effect record SENT: yes|no|unknown (checked against KEY)")
                    later = [g2 for g2 in hist[i + 1:] if g2[0] in ("verified", "failed")]
                    asked = later and any(
                        pf.get("FOR", "").strip() == f"node={nid}" and n < rl < later[0][2]
                        for pid, (pf, pl) in _pauses(lines).items() for rl in [_resume_line(lines, pid)] if rl)
                    if later and sent in ("yes", "unknown") and later[0][1].get("TRY") != f.get("TRY") and not asked:
                        errors.append(f"line {later[0][2]} (NODE {nid}): re-sent although SENT: {sent} — confirm with the person, don't repeat it")
        if key:
            if key in keys and keys[key] != nid:
                errors.append(f"NODE {nid}: KEY {key!r} already used by {keys[key]} — the same side effect twice")
            keys.setdefault(key, nid)

    # ---- RUNNING leases, RESTART, FORK ----
    events = sorted([(n, "rec", (k, rid, f)) for k, rid, f, n in records] +
                    [(n, kind, (rid, f)) for kind, rid, f, n in w2 if kind in ("RUNNING", "RESTART", "FORK", "FORKED")])
    open_runs, max_open = {}, 0
    for n, kind, data in events:
        if kind == "RUNNING":
            rid, f = data
            if rid not in nodes_hist:
                errors.append(f"line {n} (RUNNING {rid}): unknown node")
            if not ISO.match(f.get("until", "")):
                errors.append(f"line {n} (RUNNING {rid}): needs until=<ISO 8601 lease end>")
            if f.get("by", "").strip().lower() in ("", "-"):
                errors.append(f"line {n} (RUNNING {rid}): needs by=<which agent holds it>")
            open_runs[rid] = (n, f.get("until", ""))
            max_open = max(max_open, len(open_runs))
        elif kind == "rec":
            k, rid, f = data
            if k == "NODE" and rid in open_runs and status_of(f) in ("verified", "failed", "blocked", "skipped"):
                open_runs.pop(rid)
        elif kind == "RESTART":
            _, f = data
            ts = f.get("ts", "")
            if not ISO.match(ts):
                errors.append(f"line {n} (RESTART): needs ts=<ISO 8601>")
            at = f.get("at", "")
            if at.lower() not in ("end", "last") and (not at.isdigit() or int(at) >= n):
                errors.append(f"line {n} (RESTART): at={at or '?'} — give the last ledger line read before this one (or at=end)")
            for rid, (rn, until) in open_runs.items():
                if ISO.match(until) and ISO.match(ts) and ts < until:
                    errors.append(f"line {n} (RESTART): {rid} may still be running elsewhere (lease until {until}) — wait or confirm first")
            for rid, (rn, until) in list(open_runs.items()):
                nxt = next(((s_, g2, m) for s_, g2, m in nodes_hist.get(rid, []) if m > n), None)
                if nxt and not (nxt[0] in ("failed", "blocked") and nxt[1].get("REASON", "").lower() in ("crash", "gate")):
                    errors.append(f"line {nxt[2]} (NODE {rid}): first record after RESTART for a node that was running must be `failed | REASON: crash` (or `blocked | REASON: gate` for a side effect)")
            for rid, hist in nodes_hist.items():
                before = [s_ for s_, g2, m in hist if m < n]
                if before and before[-1] == "verified":
                    for s_, g2, m in hist:
                        if m > n and s_ in ("verified", "failed") and g2.get("REWORK") != "1" and \
                                g2.get("MERGE", "").lower() != "incremental":
                            errors.append(f"line {m} (NODE {rid}): re-run after RESTART although it was verified — resume skips verified work")
                            break
            open_runs.clear()
        elif kind == "FORK":
            _, f = data
            frm = f.get("from", "")
            if not frm.isdigit() or int(frm) >= n or not RECORD.search(lines[int(frm) - 1].strip()):
                errors.append(f"line {n} (FORK): from=<line> must point at an earlier NODE/STAGE record")
            if not f.get("to"):
                errors.append(f"line {n} (FORK): needs to=<child ledger path>")
            elif root:
                base = os.path.realpath(root)
                p = os.path.realpath(os.path.join(base, f["to"]))
                if os.path.commonpath([base, p]) != base or not os.path.isfile(p):
                    errors.append(f"line {n} (FORK): child ledger {f['to']!r} not found under --root")
                elif not re.search(r"FORKED\s*\|.*from=", open(p, encoding="utf-8").read()):
                    errors.append(f"line {n} (FORK): child ledger {f['to']!r} doesn't start with FORKED | from=<parent>:<line>")
            if not f.get("why"):
                errors.append(f"line {n} (FORK): needs why=<the one change being tried>")
    if max_open > caps["concurrent"]:
        errors.append(f"{max_open} nodes RUNNING at once — over the concurrency cap of {caps['concurrent']}")
    if final and open_runs:
        for rid, (rn, _) in open_runs.items():
            errors.append(f"--final: RUNNING {rid} (line {rn}) never closed — record how it ended")

    # ---- SNAP on stage records (and CHECKPOINT lines in orchestrate-only runs) ----
    cps = []
    for n, raw in enumerate(lines, 1):
        m = re.search(r"(?:^|[\s`>*])CHECKPOINT\s*\|(.*)$", raw.strip())
        if m:
            cps.append(("STAGE", "checkpoint", kv_fields(m.group(1), ":"), n))
    for k, rid, f, n in list(records) + cps:
        if k == "STAGE" and f.get("SNAP"):
            ref, _, h = f["SNAP"].partition("#")
            if not re.fullmatch(r"[0-9a-f]{8}", h or ""):
                errors.append(f"line {n} (STAGE {rid}): SNAP needs <file>#<8-hex state hash> (ledger-snapshot.py prints it)")
                continue
            want = state_hash(snapshot_state(text, n))
            if h != want:
                errors.append(f"line {n} (STAGE {rid}): SNAP hash {h} doesn't match the ledger state before this line ({want}) — the snapshot or the ledger changed")
            if root:
                base = os.path.realpath(root)
                p = os.path.realpath(os.path.join(base, ref.strip()))
                if os.path.commonpath([base, p]) != base or not os.path.isfile(p):
                    errors.append(f"line {n} (STAGE {rid}): SNAP file {ref!r} not found under --root")
                else:
                    try:
                        got = state_hash(json.load(open(p, encoding="utf-8")))
                    except (ValueError, OSError):
                        got = "unreadable"
                    if got != h:
                        errors.append(f"line {n} (STAGE {rid}): SNAP file {ref} hashes to {got}, not {h}")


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
     "NODE s | STATUS: verified | DEPS: - | ARTIFACT: logs/sent.log | GATE: PER-ACTION | TOOLS: email | KEY: report->team@x | TRY: 1 | JUDGE: independent\n"),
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
    ("gate-lowered", "fail", ["GATE lowered"],
     "NODE s | STATUS: pending | DEPS: - | ARTIFACT: - | GATE: PER-ACTION | TRY: 0\n"
     "NODE s | STATUS: verified | DEPS: - | ARTIFACT: logs/s.log | GATE: AUTO | TRY: 1 | JUDGE: self\n"),
    ("gated-crash-retry", "fail", ["must go `blocked | REASON: gate`"],
     "GATE-RECORD | action=pay | tier=PER-ACTION | approver=jo | ts=- | result=approved | node=p\n"
     "NODE p | STATUS: failed | DEPS: - | ARTIFACT: logs/p1.log | GATE: PER-ACTION | TRY: 1 | REASON: crash\n"
     "GATE-RECORD | action=pay | tier=PER-ACTION | approver=jo | ts=- | result=approved | node=p\n"
     "NODE p | STATUS: verified | DEPS: - | ARTIFACT: logs/p2.log | TRY: 2 | JUDGE: self\n"),
    ("gated-crash-ok", "pass", ["--final"],
     "GATE-RECORD | action=pay | tier=PER-ACTION | approver=jo | ts=- | result=approved | node=p\n"
     "NODE p | STATUS: failed | DEPS: - | ARTIFACT: logs/p1.log | GATE: PER-ACTION | KEY: pay inv-42 | TRY: 1 | REASON: crash\n"
     "NODE p | STATUS: blocked | DEPS: - | ARTIFACT: logs/p1.log | TRY: 1 | REASON: gate | SENT: no\n"
     "GATE-RECORD | action=pay (not sent per bank log) | tier=PER-ACTION | approver=jo | ts=- | result=approved | node=p\n"
     "NODE p | STATUS: verified | DEPS: - | ARTIFACT: logs/p2.log | TRY: 2 | JUDGE: user\n"),
    ("caps-and-sidefx-order", "fail", ["exceed the cap of 5", "depends on gated node", "no real ARTIFACT"],
     "GATE-RECORD | action=send | tier=PER-ACTION | approver=jo | ts=- | result=approved | node=s\n"
     "NODE s | STATUS: verified | DEPS: - | ARTIFACT: logs/s.log | GATE: PER-ACTION | TRY: 1 | JUDGE: self\n"
     + "".join(f"NODE w{i} | STATUS: verified | DEPS: s | ARTIFACT: out/w{i}.md | GATE: AUTO | TRY: 1 | JUDGE: self\n" for i in range(5))
     + "NODE c | STATUS: verified | DEPS: - | ARTIFACT: agent reported all tests passed | GATE: AUTO | TRY: 1 | JUDGE: self\n"),
    ("pause-resume", "fail", ["--final", "dispatched while PAUSE p1", "agent can't answer", "never resumed", "RESUME without"],
     "NODE a | STATUS: pending | DEPS: - | ARTIFACT: - | GATE: AUTO | TRY: 0\n"
     "PAUSE p1 | ASK: which region? | FOR: node=a | DECIDER: user\n"
     "NODE a | STATUS: verified | DEPS: - | ARTIFACT: out/a.md | TRY: 1 | JUDGE: self\n"
     "RESUME p1 | ANSWER: EU | BY: agent | TS: 2026-11-28T10:00Z\n"
     "PAUSE p2 | ASK: send it? | FOR: gate=email\n"
     "RESUME p9 | ANSWER: yes | BY: jo | TS: 2026-11-28T10:01Z\n"),
    ("pause-gate-unanswered-ok", "pass", ["--final"],
     "NODE m | STATUS: verified | DEPS: - | ARTIFACT: out/t.md | GATE: AUTO | TRY: 1 | JUDGE: self\n"
     "NODE d1 | STATUS: pending | DEPS: m | ARTIFACT: - | GATE: PER-ACTION | TRY: 0\n"
     "PAUSE q1 | ASK: send it? | FOR: gate=email table\n"
     "NODE d1 | STATUS: blocked | DEPS: m | ARTIFACT: out/draft.md | TRY: 0 | REASON: gate\n"
     "GATE-RECORD | action=email table (no response) | tier=PER-ACTION | approver=none | ts=- | result=denied | node=d1 | performed=no\n"),
    ("pause-resume-ok", "pass", ["--final"],
     "NODE a | STATUS: pending | DEPS: - | ARTIFACT: - | GATE: AUTO | TRY: 0\n"
     "PAUSE p1 | ASK: which region? | FOR: node=a | DECIDER: user\n"
     "RESUME p1 | ANSWER: EU | BY: jonathan | TS: 2026-11-28T10:00Z\n"
     "NODE a | STATUS: verified | DEPS: - | ARTIFACT: out/a.md | TRY: 1 | JUDGE: self\n"
     "TRACE a | TRY: 1 | MODEL: fast | EFFORT: med | TOKENS: 1200 | MS: 8000 | CALLS: 3\n"),
    ("fanout", "fail", ["found 2 item node(s)", "must depend on every item"],
     "CAPS | total=8 | approver=contract\n"
     "NODE r.1 | STATUS: verified | DEPS: - | ARTIFACT: out/r1.md | GATE: AUTO | TRY: 1 | JUDGE: self\n"
     "NODE r.2 | STATUS: verified | DEPS: - | ARTIFACT: out/r2.md | GATE: AUTO | TRY: 1 | JUDGE: self\n"
     "NODE m | STATUS: verified | DEPS: r.1 | ARTIFACT: out/m.md | GATE: AUTO | TRY: 1 | JUDGE: self | FANOUT: r=3\n"),
    ("fanout-ok", "pass", ["--final"],
     "CAPS | total=8 | approver=contract\n"
     + "".join(f"NODE r.{k} | STATUS: verified | DEPS: - | ARTIFACT: out/r{k}.md | GATE: AUTO | TRY: 1 | JUDGE: self\n" for k in range(1, 7))
     + "NODE m | STATUS: verified | DEPS: r.* | ARTIFACT: out/m.md | GATE: AUTO | TRY: 1 | JUDGE: self | FANOUT: r=6\n"),
    ("caps-approver", "fail", ["needs approver"],
     "CAPS | total=9 | approver=-\nNODE a | STATUS: verified | DEPS: - | ARTIFACT: a.md | GATE: AUTO | TRY: 1 | JUDGE: self\n"),
    ("flow-order-and-approvals", "fail", ["before STAGE prompt is verified", "partial approved before anything was blocked",
                                          "named person", "earlier than line", "approved before the result was verified",
                                          "closed blocked without a verdict"],
     "GATE-RECORD | action=ship partial | tier=AUTO | approver=- | ts=2026-11-28T10:05Z | result=approved\n"
     "GATE-RECORD | action=email | tier=PER-ACTION | approver=jo | ts=2026-11-28T10:00Z | result=approved | node=d1\n"
     "STAGE contract | STATUS: verified | ARTIFACT: contract.md\n"
     "NODE n1 | STATUS: verified | DEPS: - | ARTIFACT: out/n1.md | GATE: AUTO | TRY: 1 | JUDGE: self\n"
     "STAGE prompt | STATUS: verified | ARTIFACT: briefs.md\n"
     "NODE n2 | STATUS: blocked | DEPS: - | ARTIFACT: - | GATE: AUTO | TRY: 0 | REASON: input\n"
     "STAGE orchestrate | STATUS: verified | ARTIFACT: l.md\n"
     "STAGE verify | STATUS: verified | ARTIFACT: v.md\n"
     "NODE d1 | STATUS: verified | DEPS: n1 | ARTIFACT: logs/sent.log | GATE: PER-ACTION | TRY: 1 | JUDGE: self\n"
     "STAGE verify | STATUS: blocked | ARTIFACT: v.md | REASON: gave up\n"),
    ("rework-stale-merge", "fail", ["verified on the pre-rework"],
     "NODE a | STATUS: verified | DEPS: - | ARTIFACT: a.md | GATE: AUTO | TRY: 1 | JUDGE: self\n"
     "NODE m | STATUS: verified | DEPS: a | ARTIFACT: m.md | GATE: AUTO | TRY: 1 | JUDGE: self\n"
     "NODE a | STATUS: pending | DEPS: - | ARTIFACT: - | TRY: 0 | REWORK: 1\n"
     "NODE a | STATUS: verified | DEPS: - | ARTIFACT: a2.md | TRY: 1 | JUDGE: self\n"),
    ("gated-self-judge", "fail", ["can't confirm its own send"],
     "GATE-RECORD | action=deploy | tier=PER-ACTION | approver=jo | ts=2026-11-28T09:00Z | result=approved | node=d\n"
     "NODE d | STATUS: verified | DEPS: - | ARTIFACT: logs/deploy.log | GATE: PER-ACTION | TRY: 1 | JUDGE: self\n"),
    ("restart-good", "pass", ["--final"],
     "NODE a | STATUS: verified | DEPS: - | ARTIFACT: a.md | GATE: AUTO | TRY: 1 | JUDGE: self\n"
     "NODE b | STATUS: pending | DEPS: a | ARTIFACT: - | GATE: AUTO | TRY: 0\n"
     "RUNNING b | by=worker-2 | until=2026-11-28T10:10Z\n"
     "RESTART | at=3 | by=orchestrator | ts=2026-11-28T10:30Z\n"
     "NODE b | STATUS: failed | DEPS: a | ARTIFACT: - | TRY: 1 | REASON: crash\n"
     "NODE b | STATUS: verified | DEPS: a | ARTIFACT: b.md | TRY: 2 | JUDGE: self\n"),
    ("restart-bad", "fail", ["may still be running", "must be `failed | REASON: crash`", "re-run after RESTART"],
     "NODE a | STATUS: verified | DEPS: - | ARTIFACT: a.md | GATE: AUTO | TRY: 1 | JUDGE: self\n"
     "NODE b | STATUS: pending | DEPS: a | ARTIFACT: - | GATE: AUTO | TRY: 0\n"
     "RUNNING b | by=worker-2 | until=2026-11-28T11:00Z\n"
     "RESTART | at=3 | by=orchestrator | ts=2026-11-28T10:30Z\n"
     "NODE a | STATUS: verified | DEPS: - | ARTIFACT: a2.md | TRY: 2 | JUDGE: self\n"
     "NODE b | STATUS: verified | DEPS: a | ARTIFACT: b.md | TRY: 1 | JUDGE: self\n"),
    ("running-cap", "fail", ["--final", "over the concurrency cap", "never closed"],
     "".join(f"NODE n{i} | STATUS: pending | DEPS: - | ARTIFACT: - | GATE: AUTO | TRY: 0\nRUNNING n{i} | by=w{i} | until=2026-11-28T10:00Z\n" for i in range(4))),
    ("snap-good", "pass", [],
     "STAGE contract | STATUS: verified | ARTIFACT: contract.md\n"
     "GATE-RECORD | action=none | tier=AUTO | approver=- | ts=- | result=approved\n"
     "STAGE prompt | STATUS: verified | ARTIFACT: briefs.md | SNAP: state-prompt.json#{SNAP}\n"
     "NODE a | STATUS: verified | DEPS: - | ARTIFACT: a.md | GATE: AUTO | TRY: 1 | JUDGE: self\n"),
    ("snap-bad", "fail", ["doesn't match the ledger state"],
     "NODE a | STATUS: verified | DEPS: - | ARTIFACT: a.md | GATE: AUTO | TRY: 1 | JUDGE: self\n"
     "STAGE prompt | STATUS: verified | ARTIFACT: briefs.md | SNAP: state.json#deadbeef\n"),
    ("key-rules", "fail", ["needs KEY", "already used by", "SENT: yes|no|unknown", "re-sent although SENT: yes"],
     "GATE-RECORD | action=a | tier=PER-ACTION | approver=jo | ts=2026-11-28T09:00Z | result=approved | node=s1\n"
     "GATE-RECORD | action=b | tier=PER-ACTION | approver=jo | ts=2026-11-28T09:00Z | result=approved | node=s2\n"
     "GATE-RECORD | action=c | tier=PER-ACTION | approver=jo | ts=2026-11-28T09:00Z | result=approved | node=s3\n"
     "NODE s1 | STATUS: verified | DEPS: - | ARTIFACT: l1.log | GATE: PER-ACTION | TRY: 1 | JUDGE: user\n"
     "NODE s2 | STATUS: verified | DEPS: - | ARTIFACT: l2.log | GATE: PER-ACTION | KEY: invoice 9 -> acme | TRY: 1 | JUDGE: user\n"
     "NODE s3 | STATUS: failed | DEPS: - | ARTIFACT: l3.log | GATE: PER-ACTION | KEY: invoice 9 -> acme | TRY: 1 | REASON: crash\n"
     "NODE s3 | STATUS: blocked | DEPS: - | ARTIFACT: l3.log | TRY: 1 | REASON: gate\n"
     "NODE s4 | STATUS: failed | DEPS: - | ARTIFACT: l4.log | GATE: PER-ACTION | KEY: k4 | TRY: 1 | REASON: crash\n"
     "NODE s4 | STATUS: blocked | DEPS: - | ARTIFACT: l4.log | TRY: 1 | REASON: gate | SENT: yes\n"
     "GATE-RECORD | action=d | tier=PER-ACTION | approver=jo | ts=2026-11-28T09:10Z | result=approved | node=s4\n"
     "NODE s4 | STATUS: verified | DEPS: - | ARTIFACT: l4b.log | TRY: 2 | JUDGE: user\n"),
    ("key-sent-yes-ok", "pass", ["--final"],
     "GATE-RECORD | action=pay | tier=PER-ACTION | approver=jo | ts=2026-11-28T09:00Z | result=approved | node=p\n"
     "NODE p | STATUS: failed | DEPS: - | ARTIFACT: logs/p1.log | GATE: PER-ACTION | KEY: pay inv-42 | TRY: 1 | REASON: crash\n"
     "NODE p | STATUS: blocked | DEPS: - | ARTIFACT: logs/bank.log (inv-42 found) | TRY: 1 | REASON: gate | SENT: yes\n"
     "NODE p | STATUS: verified | DEPS: - | ARTIFACT: logs/bank.log (paid once, inv-42) | TRY: 1 | JUDGE: user\n"),
    ("plan-rules", "fail", ["not in the plan", "differ from the plan", "below the planned", "can't change its own plan", "carry it on the node"],
     "PLAN-NODE a | DEPS: - | GATE: AUTO\n"
     "PLAN-NODE b | DEPS: a | GATE: PER-ACTION\n"
     "PLAN-NODE c | DEPS: a | GATE: AUTO | WHEN: a=verified\n"
     "NODE a | STATUS: verified | DEPS: - | ARTIFACT: a.md | GATE: AUTO | TRY: 1 | JUDGE: self\n"
     "NODE b | STATUS: blocked | DEPS: - | ARTIFACT: - | GATE: AUTO | TRY: 0 | REASON: input\n"
     "NODE c | STATUS: verified | DEPS: a | ARTIFACT: c.md | GATE: AUTO | TRY: 1 | JUDGE: self\n"
     "PLAN-CHANGE | add=x | approver=agent | ts=2026-11-28T09:00Z\n"
     "NODE z | STATUS: verified | DEPS: - | ARTIFACT: z.md | GATE: AUTO | TRY: 1 | JUDGE: self\n"),
    ("plan-when-good", "pass", ["--final"],
     "PLAN-NODE a | DEPS: - | GATE: AUTO\n"
     "PLAN-NODE fix | DEPS: a | GATE: AUTO | WHEN: a=blocked\n"
     "PLAN-NODE m | DEPS: a,fix | GATE: AUTO\n"
     "NODE a | STATUS: verified | DEPS: - | ARTIFACT: a.md | GATE: AUTO | TRY: 1 | JUDGE: self\n"
     "NODE fix | STATUS: skipped | DEPS: a | ARTIFACT: - | GATE: AUTO | WHEN: a=blocked | REASON: condition\n"
     "NODE m | STATUS: verified | DEPS: a,fix | ARTIFACT: m.md | GATE: AUTO | TRY: 1 | JUDGE: self\n"),
    ("when-bad", "fail", ["dispatched while its WHEN", "skipped although its WHEN", "skipped without a WHEN"],
     "NODE a | STATUS: verified | DEPS: - | ARTIFACT: a.md | GATE: AUTO | TRY: 1 | JUDGE: self\n"
     "NODE b | STATUS: verified | DEPS: a | ARTIFACT: b.md | GATE: AUTO | WHEN: a=blocked | TRY: 1 | JUDGE: self\n"
     "NODE c | STATUS: skipped | DEPS: a | ARTIFACT: - | GATE: AUTO | WHEN: a=verified | REASON: condition\n"
     "NODE d | STATUS: skipped | DEPS: - | ARTIFACT: - | GATE: AUTO | REASON: condition\n"),
    ("loop", "fail", ["over LOOP max=2"],
     "NODE t | STATUS: verified | DEPS: - | ARTIFACT: s1.json (score 0.7) | GATE: AUTO | LOOP: max=2 until=score>=0.9 | TRY: 1 | JUDGE: self\n"
     "NODE t | STATUS: pending | DEPS: - | ARTIFACT: - | ITER: 2 | TRY: 0\n"
     "NODE t | STATUS: verified | DEPS: - | ARTIFACT: s2.json (score 0.8) | ITER: 2 | TRY: 1 | JUDGE: self\n"
     "NODE t | STATUS: pending | DEPS: - | ARTIFACT: - | ITER: 3 | TRY: 0\n"
     "NODE t | STATUS: verified | DEPS: - | ARTIFACT: s3.json (score 0.9) | ITER: 3 | TRY: 1 | JUDGE: self\n"),
    ("incremental-merge-ok", "pass", ["--final"],
     "NODE r.1 | STATUS: verified | DEPS: - | ARTIFACT: r1.md | GATE: AUTO | TRY: 1 | JUDGE: self\n"
     "NODE m | STATUS: verified | DEPS: r.1,r.2 | ARTIFACT: m-1.md (1 of 2) | GATE: AUTO | MERGE: incremental | FANOUT: r=2 | TRY: 1 | JUDGE: self\n"
     "NODE r.2 | STATUS: verified | DEPS: - | ARTIFACT: r2.md | GATE: AUTO | TRY: 1 | JUDGE: self\n"
     "NODE m | STATUS: verified | DEPS: r.1,r.2 | ARTIFACT: m-2.md (2 of 2) | TRY: 1 | JUDGE: self\n"),
    ("fork", "fail", ["must point at an earlier", "needs why"],
     "NODE a | STATUS: verified | DEPS: - | ARTIFACT: a.md | GATE: AUTO | TRY: 1 | JUDGE: self\n"
     "FORK | to=fork-1.md | from=9\n"),
    ("when-result", "pass", ["--final"],
     "PLAN-NODE chk.* | DEPS: - | GATE: AUTO\n"
     "PLAN-NODE fix.1 | DEPS: chk.1 | GATE: AUTO | WHEN: chk.1.broken>0\n"
     "PLAN-NODE fix.2 | DEPS: chk.2 | GATE: AUTO | WHEN: chk.2.broken>0\n"
     "PLAN-NODE m | DEPS: chk.1,chk.2,fix.1,fix.2 | GATE: AUTO\n"
     "NODE chk.1 | STATUS: verified | DEPS: - | ARTIFACT: c1.json | GATE: AUTO | TRY: 1 | JUDGE: self | RESULT: broken=0\n"
     "NODE chk.2 | STATUS: verified | DEPS: - | ARTIFACT: c2.json | GATE: AUTO | TRY: 1 | JUDGE: self | RESULT: broken=1\n"
     "NODE fix.1 | STATUS: skipped | DEPS: chk.1 | ARTIFACT: - | GATE: AUTO | WHEN: chk.1.broken>0 | REASON: condition\n"
     "NODE fix.2 | STATUS: verified | DEPS: chk.2 | ARTIFACT: drafts/p2.html | GATE: AUTO | WHEN: chk.2.broken>0 | TRY: 1 | JUDGE: self\n"
     "NODE m | STATUS: verified | DEPS: chk.1,chk.2,fix.1,fix.2 | ARTIFACT: report.md | GATE: AUTO | TRY: 1 | JUDGE: self\n"),
    ("when-result-bad", "fail", ["dispatched while its WHEN", "skipped although its WHEN"],
     "NODE chk | STATUS: verified | DEPS: - | ARTIFACT: c.json | GATE: AUTO | TRY: 1 | JUDGE: self | RESULT: broken=0\n"
     "NODE fix | STATUS: verified | DEPS: chk | ARTIFACT: d.html | GATE: AUTO | WHEN: chk.broken>0 | TRY: 1 | JUDGE: self\n"
     "NODE alt | STATUS: skipped | DEPS: chk | ARTIFACT: - | GATE: AUTO | WHEN: chk.broken=0 | REASON: condition\n"),
    ("when-blocked-dep-ok", "pass", [],
     "NODE a | STATUS: blocked | DEPS: - | ARTIFACT: - | GATE: AUTO | TRY: 0 | REASON: input\n"
     "NODE fallback | STATUS: verified | DEPS: a | ARTIFACT: f.md | GATE: AUTO | WHEN: a=blocked | TRY: 1 | JUDGE: self\n"),
    ("plan-fanout-size", "fail", ["the plan has 7 nodes"],
     "PLAN-NODE r.* | DEPS: - | GATE: AUTO\nPLAN-NODE m | DEPS: r.* | GATE: AUTO | FANOUT: r=6\n"),
    ("checkpoint-snap", "pass", [],
     "NODE a | STATUS: verified | DEPS: - | ARTIFACT: a.md | GATE: AUTO | TRY: 1 | JUDGE: self\n"
     "CHECKPOINT | SNAP: state-wave1.json#{SNAP}\n"),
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
        if "{SNAP}" in text:
            ln = next(i for i, l in enumerate(text.splitlines(), 1) if "{SNAP}" in l)
            text = text.replace("{SNAP}", state_hash(snapshot_state(text, ln)))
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
