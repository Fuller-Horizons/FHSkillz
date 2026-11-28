# FHSkillz skill graph — routing registry

The plugin's routing map: what each skill consumes/produces, which skills it
may invoke, and its risk posture. Invocation is by **name** (model-invoked;
no hard runtime dependency): a skill that references another gracefully
degrades to the named inline fallback when the target isn't installed.
Chains are **directed and acyclic** — a skill never invokes anything that
invokes it back in the same run; iteration happens only through jail-lab's
bounded loop, jail-flow's capped rework loops (one brief rewrite per node,
one verify rework per run — the conductor routes; the parts never call
back), or a human checkpoint. Handoffs use the JAIL-HANDOFF block
(docs/JAIL-CONSTITUTION.md); downstream skills consume the block, not prose.

## Layer 1 — Reasoning kernel

| Skill | Consumes | Produces | May invoke | Invoked by | Data sensitivity | Failure behavior |
|---|---|---|---|---|---|---|
| jail-task-contract | raw request | task contract | jail-prompt (prompt deliverables) | everything | low | blocking ambiguity → stop + ask |
| jail-questionnaire | facts or decisions only another person holds | questionnaire + coverage map; returned answers as User-provided | jail-quarantine (regulated answers) | jail-task-contract, jail-decide, jail-prospect, jail-bmc | low | recipient or needs unknown → ask about the send; sending needs approval |
| jail-research | contract / question | evidence packet | jail-orchestrate (parallel streams), jail-quarantine (inbound data) | jail-decide, frameworks, jail-rate | medium (external fetches) | unanswerable → Unknowns in packet |
| jail-verify | any deliverable + its contract | verdict + ranked fixes | — (terminal check; independence required) | everything | low | missing contract → verify vs request verbatim, flagged |
| jail-decide | evidence packet / analysis | decision package | jail-research (gaps), jail-red-team (contested) | frameworks, jail-plan | low | thin evidence → assumption-labeled or route back |
| jail-red-team | draft plan/claim/analysis | ranked findings + verdict | — | jail-decide, frameworks, jail-prompt (high-stakes) | low | nothing found → "holds" is valid |
| jail-council | consequential/contested question | evidence-decided synthesis + dissent register + audit appendix | jail-research (verification round), jail-verify (post-synthesis check) | jail-verify, jail-decide, jail-rate, jail-prompt (high-stakes escalations) | low | <2 independent members → declare Tier C or stop; unanswerable → STOP |
| jail-orchestrate | parallelizable plan or jail-prompt briefs | integrated result + routed ledger | jail-research (per stream), jail-py-toolkit (deterministic checks), jail-verify (merge) | jail-task-contract, jail-research, jail-prompt | inherits streams' | node unverified → not complete; 2nd failure → blocked; bad brief → back to author; resume from ledger |
| jail-approval-gate | intended actions | tiered inventory + approvals | jail-quarantine (sensitive classes) | any acting skill | high | unclassified → PER-ACTION; no response → not approved |
| jail-quarantine | inbound/bulk/sensitive data | adopted data + halt report | jail-approval-gate | jail-research, jail-memory, extraction tasks | high | safe path unavailable → skip (fail closed) |
| jail-memory | lessons/decisions/context | governed memory entries | jail-approval-gate (durable writes) | jail-task-contract (retrieval), jail-cpr | medium | gate fails → don't store + say why |
| jail-lab | improvable artifact + metric | experiment ledger + best | jail-py-toolkit lab scripts (bookkeeping) | jail-plan, skill iteration | low | no metric → refuse or route to jail-rate |
| jail-diagnose | reported defect | confirmed cause + minimal fix + regression case | jail-verify (consequential fixes), jail-memory (root-cause lessons) | user, jail-verify (failing deliverables) | low | no loop constructible → STOP + ask for artifacts/access |
| jail-prototype | design question | verdict + evidence; artifact archived off-main | jail-decide (verdicts as evidence), jail-memory (ADR) | jail-decide, jail-bmc (experiments) | low | question unnamed → refuse to start |
| jail-handoff | ending/overflowing session | handoff doc (state, decisions, refs, next, skills) | jail-memory (durable lessons), jail-quarantine (redaction classes) | user, jail-plan, jail-orchestrate | medium (travels) | secrets present → redact before write |
| jail-plan | decision/recommendation (OPERATE) OR foggy multi-session goal (MAP) | OPERATE: 13-field operating workflow · MAP: decision-ticket map → cleared way | jail-verify (readiness), jail-lab (metric), jail-research, jail-prototype, jail-decide, jail-council, jail-handoff | jail-decide, frameworks, user | low | destination unnameable → jail-red-team/jail-prompt |
| jail-skill-miner | codebase/history | candidate table → skills | jail-rate-skill (QA), jail-approval-gate (author stop) | user | low | unverified citation → dropped |
| jail-prompt | vague goal | engineered prompt / delegation set / STOP | jail-py-toolkit, jail-orchestrate (runs a delegation set), any skill via auto-triage | jail-task-contract | low | flawed premise → STOP |
| jail-flow | end-to-end job | verified result + stage/node ledger | jail-approval-gate (once the contract is drafted, again at the stage 2→3 boundary; deliveries gated again after verify), jail-task-contract → jail-prompt → jail-orchestrate → jail-verify (in order; inline fallback per stage), jail-py-toolkit (ledger-lint); conductor only — routes brief blocks back to jail-prompt and verify failures back to jail-orchestrate (capped) | user |

## Layer 2 — Workflow skills

| Skill | Consumes | Produces | May invoke | Invoked by |
|---|---|---|---|---|
| jail-summarize | any complex material | decision-ready brief | — (voice layer) | frameworks, jail-decide, kernel chains |
| jail-rate | any ratable subject | 0–10 scorecard, cited | jail-research (evidence), jail-rate-skill / jail-prospect (handoffs) | jail-decide (option scoring) |
| jail-rate-skill | AI skill directory | 10-category matrix + record | jail-py-toolkit, skill-creator (behavioral) | jail-skill-miner |
| jail-prospect | company name | prospect brief | — | jail-research (domain handoff) |

## Layer 3 — Domain packs

| Skill | Chain (in order; inline fallback per step) |
|---|---|
| jail-strategy | task-contract → ONE research sweep → classify (INTERNAL sort rules and/or MACRO 6 dims) → interaction pass (full sweep) → red-team → TOWS/implications+tripwires → decide → summarize → verify · tripwires → jail-memory |
| jail-bmc | task-contract → research → 9 blocks → coherence pass → red-team → assumption-ranking/experiments → decide → summarize → verify |
| jail-cpr | DESIGN: task-contract → memory retrieval → CPR (summarize voice) → agenda-from-Results → verify → render DOCX/PDF · COMMIT: task-contract (period+domains) → memory retrieval → CPR, no agenda → verify → render · DEBRIEF: extract → Results audit → route |

Wave 3 (planned, not shipped): docs/ROADMAP-wave3-domain-packs.md.

## Anti-patterns the graph forbids
- **Circular invocation** — chains are DAGs; verify/red-team never invoke
  their producer in the same run.
- **Unbounded recursion** — jail-orchestrate depth cap (1 without explicit
  approval) is the only fan-out mechanism.
- **Duplicate research** — one evidence packet per run; downstream skills
  cite it rather than re-searching (gaps route back to jail-research, which
  appends).
- **Silent overrides** — a downstream skill disagreeing with an upstream
  verified finding surfaces the conflict (jail-research contradiction rule);
  it never quietly rewrites it.
- **Unstructured handoffs** — kernel skills end with JAIL-HANDOFF; a
  downstream skill missing a required key stops and asks, it doesn't
  improvise.
- **Approval laundering** — tiers travel through delegation
  (jail-approval-gate ∘ jail-orchestrate).
