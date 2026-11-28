---
name: jail-py-toolkit
metadata:
  version: 1.11.0
description: >-
  Runnable machine checks for FHSkillz (Python 3.8+, stdlib). Use when a skill
  asks for a machine check: secret or PII scans; prompt, chain and handoff
  lints; citation, quote, label and score-math checks; model trials; skill
  structure lint; rating validate/save/variance; jail-lab experiment ledgers
  (log, best-so-far, compare). Do NOT use to write prompts (jail-prompt) or
  make ratings (jail-rate).
---

# JAIL-PY-TOOLKIT

Successor to jail-py-prompt-tools + jail-py-rate-tools (merged 0.23.0 — one
install, two check families). The cores stay instruction-only per the
code-free rule; this companion holds all the code. Every script is
stdlib-only Python 3.8+, takes files (or stdin) as arguments, and exits
non-zero on failure so it drops into CI, a pre-commit hook, or the repo's
release validator (`scripts/validate-skills.py` runs the self-checks each
release).

## Prompt checks (back jail-prompt)

| Script | Backs | What it does | Exit |
|---|---|---|---|
| `scripts/secret-scan.py` | Phase 2 — Secure? | Flags hardcoded secrets / high-entropy keys (AWS, OpenAI, GitHub, Google, Slack, Stripe, JWT, PEM, secret-assignments, entropy). | 0 clean · 1 found · 2 IO |
| `scripts/prompt-lint.py` | Phase 3 — sanity check | Required skeleton sections, machine-verifiable SUCCESS TEST, concrete OUTPUT FORMAT, embedded ```json parses. | 0 pass · 1 errors · 2 IO |
| `scripts/chain-lint.py` | Chaining | Chain manifest handoffs: every stage's `requires` produced upstream; no cycles. | 0 pass · 1 errors · 2 IO |
| `scripts/truth-lint.py` | Truth-tagging | Known/Infer/Unknown claims each carry evidence ids that resolve. | 0 pass · 1 errors · 2 IO |
| `scripts/dry-run.py` | Output contract | Declared OUTPUT FORMAT vs a mock output — structural match before spending a real run. | 0 pass · 1 mismatch · 2 IO |

## Rating checks (back jail-rate-skill)

| Script | Backs | What it does | Exit |
|---|---|---|---|
| `scripts/validate-rating.py` | Rule 7 — self-verify | Rating record structure: 10 categories, scores 0.0–10.0, `overall` = rounded mean. | 0 pass · non-zero fail |
| `scripts/save-rating.py` | Rule 7 — persist | Validates, appends to `${CLAUDE_PLUGIN_DATA}/rating-history.jsonl` (fallback `~/.rate-skill/`), prints Overall delta vs previous. | 0 pass · non-zero fail |
| `scripts/variance-check.py` | Rule 3 — determinism | 2+ records of the same skill; per-category mean ± stddev; fails on drift > ±0.2. | 0 pass · non-zero drift |
| `scripts/validate-skill-structure.py` | Structure | Skill dir lint: SKILL.md present, frontmatter name+description, folder==name. | 0 pass · non-zero fail |

## Output-contract checks (back the 0.27 kernel: labels, handoff, gates, scores)

| Script | Backs | What it does | Exit |
|---|---|---|---|
| `scripts/handoff-lint.py` | JAIL-HANDOFF | Every ```yaml `JAIL-HANDOFF:` block vs the schema: required keys, enums, allowed keys, canonical key order. | 0 pass · 1 fail · 2 IO |
| `scripts/label-lint.py` | Claim labels | Bracketed/bold labels are canonical (or VALIDATED/HYPOTHESIS); `--require-evidence` demands `[n]` on every Fact. | 0 pass · 1 fail · 2 IO |
| `scripts/cite-check.py` | Citations | Every `[n]` resolves to a source line, every source is cited, each has URL/ref + ISO date. | 0 pass · 1 fail · 2 IO |
| `scripts/gate-record-lint.py` | jail-approval-gate | GATE-RECORD lines carry action, tier, approver, ISO ts, result in their enums. | 0 pass · 1 fail · 2 IO |
| `scripts/ledger-lint.py` | jail-orchestrate / jail-flow ledgers | NODE/STAGE/GATE-RECORD/PAUSE/RESUME/TRACE/CAPS ledgers: enums, GATE on first record and never lowered, real ARTIFACT + JUDGE on verified, TRY steps/attempt caps/one-step ladder, REWRITE/REWORK history, DEPS fixed + acyclic + verified first, gated nodes need an approved `node=` GATE-RECORD and block after a failure, dispatch cap, PAUSE answered by a named person before the work it covers, FANOUT counts, SUBFLOW ledgers, flow stage order, deliveries approved after verify, partial approvals, GATE-RECORD time order. `--final` = run exit test; `--root DIR` checks artifact files; `--selftest`. Shape, not truth. | 0 pass · 1 errors · 2 usage/IO/empty |
| `scripts/ledger-report.py` | jail-orchestrate / jail-flow cost | Per-node and total tokens, wall time, tool calls from TRACE lines; open PAUSEs; attempts with no TRACE. `--json`. | 0 report · 2 usage/IO/empty |
| `scripts/pii-scan.py` | jail-quarantine | PII classes (SSN, card+Luhn, ABA routing, DOB, email+phone); prints class + line only, never the value. | 0 clean · 1 found · 2 IO |
| `scripts/desc-check.py` | Skill hygiene | Description ≤ 450 chars with `Do NOT use`, core ≤ 160 lines, `metadata.version` present. | 0 pass · 1 fail · 2 IO |
| `scripts/score-check.py` | jail-rate / jail-prospect | Weights sum to 100, scores in range, Overall = Σ(score×weight) to 1 decimal. | 0 pass · 1 fail · 2 IO |
| `scripts/artifact-lint.py` | jail-prototype review pages | Single-file HTML review page checks: PROTOTYPE marking, viewport, explicit background, no outside requests or local asset files, unique `data-review-id`, exactly 3 variants + 1 switch (look), answer controls with a copy button, revisions legend. | 0 pass · 1 fail · 2 IO |
| `scripts/quote-check.py` | jail-prompt / jail-research quote-before-claim | Every Fact claim's verbatim quote appears in its saved source (ignores case, spacing, quote/dash style, HTML tags and entities); flags Facts with no quote, unknown sources, quotes too short to prove anything. Never prints source text beyond the quote. | 0 pass · 1 fail · 2 IO |
| `scripts/select-models.py` | jail-prompt model selection | Runs one prompt on 2+ candidate models over the same test items, grades every output blind with a separate grader model, prints the `selected_by` record (top score wins; tie → cheaper). Calls `claude -p`; `--dry-run` shows the call count. | 0 chosen · 1 none passed · 2 usage/IO/run |
| `scripts/readability.py` | jail-summarize | Flesch-Kincaid grade + longest sentences; fails above `--max-grade` (default 9 for owner/client briefs). | 0 pass · 1 fail · 2 IO |

`scripts/fh_patterns.py` is the shared detection library (secrets + PII) used
by `secret-scan.py`, `pii-scan.py` and the enforcement hooks; results never
contain matched values.

## Lab bookkeeping (back jail-lab; merged from jail-py-lab)
| Script | What it does | Exit |
|---|---|---|
| `scripts/lab-run.py` | Appends one experiment to an append-only JSONL ledger (`--metric VALUE` or `--metric-cmd`, last number of its output), compares to best-so-far per `--direction`, records KEEP/DISCARD; `--baseline` records #0. | 0 keep/baseline · 1 discard · 2 error |
| `scripts/lab-report.py` | Baseline → best trajectory, keep rate, kept changes, stop-condition status. | 0 ok · 2 error |
| `scripts/lab-compare.py` | Best-vs-best delta between two ledgers (`--against`) or across a span (`--from-id/--to-id`); exit code is the regression check. | 0 improved-or-equal · 1 regressed · 2 error |

Ledger lines `{"id","ts","change","hypothesis","metric","direction","verdict","best_after","evidence"}`. Never edit past lines (append a correction); one writer at a time; `--metric-cmd` runs through the shell, so trusted input only.

## Handoff shape
Calling skills record results in their own JAIL-HANDOFF block as
`checks: {<script-name>: "pass"|"fail"|"error"|"n/a", ...}` (source:
jail-py-toolkit), derived from each script's exit code — `0` → `"pass"`,
`1` → `"fail"`, `2` → `"error"` (usage/IO — the check did not run); a check
not attempted is `"n/a"`.

## Manual fallback
No code execution available → each backing skill's SKILL.md states the
manual version of every check; run those inline and label the result
"manually checked, not machine-verified".
