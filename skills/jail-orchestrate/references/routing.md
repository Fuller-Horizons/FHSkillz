# Routing reference — jail-orchestrate

Advisory. Model names go stale; re-check them each release. Tiers are the
stable contract; the families below are examples as of 2026-11.

| Node kind | Start tier / effort | Escalate to |
|---|---|---|
| Plan, decompose, judge, merge | frontier / high | same route (top rung), then blocked + surface |
| Irreversible or high-stakes action | frontier / high | same route (top rung), then blocked + surface |
| Research: fact lookup (prices, dates, specs) | fast / med | fast / high |
| Research: synthesis, contested, or judgment-heavy | frontier / med | frontier / high |
| Bulk implementation, drafting | fast / med | fast / high |
| Mechanical: format, rename, extract | fast / low | fast / med |

**Ladder:** effort steps first (low → med → high), then tier (fast →
frontier). One step per retry, one retry per node — the "Escalate to"
column is that one step. A node already at `frontier/high` retries on the
same route. A second failure is `blocked` and surfaced; there is no third
attempt. Every frontier start records `WHY:` in the ledger.

**Example families (2026-11):**
- frontier — Claude Opus, GPT frontier models, Gemini Pro
- fast — Claude Sonnet / Haiku, GPT mini models, Gemini Flash

**Harness choice (when the surface allows):** repo/coding nodes → a coding
harness (Claude Code, Codex, OpenCode); pure text nodes → a plain chat or
API call. Prefer harnesses the user already pays for over metered API keys.

**No selector available:** record `ROUTE: n/a`; the ledger, checks and
escalation rules still apply (escalation then means a sharper brief or a
deeper pass, not a different model).
