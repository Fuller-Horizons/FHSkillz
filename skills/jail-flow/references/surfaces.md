# Surfaces — running jail-flow everywhere

One set of files. Install all seven skills together on every surface
(nine rows below):
jail-flow, jail-task-contract, jail-prompt, jail-orchestrate, jail-verify,
jail-approval-gate, jail-py-toolkit. A missing part still works (each stage
has an inline fallback), but the run is weaker.

| Surface | Install | Stage 3 fan-out | Checks as code | Watch out for |
|---|---|---|---|---|
| Claude Code | `/plugin marketplace add Fuller-Horizons/FHSkillz` → `/plugin install fh-skillz` (or `scripts/install.sh`) | subagents | yes (Bash, with permission) | stale plugin cache: full uninstall → reinstall → restart |
| OpenCode | `scripts/install.sh` (links `~/.claude/skills` and `~/.agents/skills`; OpenCode reads both) | built-in `general` subagent via the task tool | yes | custom subagent types may not be spawnable; use `general` |
| Codex (CLI / app) | `scripts/install.sh` (links `~/.agents/skills`), or put the skills in the repo's `.agents/skills/` | subagents — Codex spawns them when asked, or when a skill's instructions request delegation | yes | some builds don't discover `~/.agents/skills`; the repo-level `.agents/skills/` path is the reliable one. Long skill lists get descriptions shortened, so triggers are front-loaded |
| claude.ai (chat) | `scripts/build-zips.sh` → Customize → Skills → upload each zip | none → SOLO lane | yes, if "Code execution" is on | uploaded descriptions must be ≤200 characters (the zip build uses each skill's `metadata.short-description`) |
| ChatGPT | `scripts/build-zips.sh` → Skills → Create → Upload | none in chat → SOLO lane | partial | Business / Enterprise / Edu plans; zips must have readable (644) files and LF line endings — `build-zips.sh` normalizes both |
| Gemini CLI | `scripts/install.sh` (`~/.agents/skills` is an alias of `~/.gemini/skills`), or `gemini skills link <repo>/skills` | SOLO unless subagents are available | yes | activation asks for your approval the first time |
| Cursor | `scripts/install.sh` (Cursor also reads `~/.claude/skills`) | SOLO unless subagents are available | yes | none known |
| Antigravity | repo-level `.agents/skills/`, or link into `~/.gemini/config/skills` (app) / `~/.gemini/antigravity-cli/skills` (CLI) | SOLO unless subagents are available | yes | `install.sh` doesn't cover its global paths yet |
| VS Code (Copilot) | `scripts/install.sh` (reads `~/.claude/skills` and `~/.agents/skills`) | SOLO unless subagents are available | yes | from the repo's 2026-07 research; not re-verified |

## SOLO lane in practice (claude.ai, ChatGPT)
Run stage 3's waves one node at a time in the same chat. The ledger,
checks, escalation and caps are unchanged. The independent judge becomes
a separate pass that sees only the brief, criteria and artifact, recorded
`judge: self`; stage 4 still runs.

## No code execution
Every machine check (ledger-lint, secret scan, structure lint) has a
manual version stated in the skill that needs it. Label the result
"manually checked, not machine-verified".

## Sources (verified 2026-11-26)
- OpenCode skill paths: https://opencode.ai/docs/skills · subagents: https://opencode.ai/docs/agents/
- Codex skills: https://developers.openai.com/codex/skills · subagents: https://developers.openai.com/codex/subagents
- Codex `~/.agents/skills` discovery report: https://community.openai.com/t/local-skills-in-agents-skills-are-no-longer-discovered-in-new-codex-sessions/1379522
- ChatGPT skills: https://help.openai.com/en/articles/20001066 · zip permissions report: https://community.openai.com/t/all-installed-chatgpt-skills-are-visible-but-not-available-in-this-session-across-two-workspaces/1380757
- claude.ai skills + 200-char limit: https://support.claude.com/en/articles/12512180 · https://claude.com/docs/skills/how-to
- Gemini CLI skills (paths, `.agents/skills` alias, `gemini skills link`): https://geminicli.com/docs/cli/skills/
- Cursor skills (reads `.claude/skills`, `~/.claude/skills`, `.agents/skills`): https://cursor.com/docs/skills
- Antigravity skills (workspace + global paths): https://antigravity.google/docs/skills.md
- VS Code agent skills: docs/platform-pack-feasibility.md (repo, 2026-07)
