#!/usr/bin/env bash
# Clones FHSkillz and symlinks every skill into ~/.claude/skills/.
# Links into ~/.claude/skills (Claude Code, OpenCode, VS Code) and
# ~/.agents/skills (Codex, OpenCode, Gemini CLI).
set -euo pipefail
REPO="https://github.com/Fuller-Horizons/FHSkillz.git"
SRC="${FH_SKILLZ_DIR:-$HOME/.fh-skillz}"
DEST="${1:-$HOME/.claude/skills}"   # pass .claude/skills to scope to a project
mkdir -p "$DEST"
if [ -d "$SRC/.git" ]; then git -C "$SRC" pull --ff-only; else git clone "$REPO" "$SRC"; fi
# Second target: ~/.agents/skills — read by Codex, OpenCode, Gemini CLI and
# other Agent Skills tools. Set FH_AGENTS_DIR="" to skip it.
AGENTS="${FH_AGENTS_DIR-$HOME/.agents/skills}"
[ -n "$AGENTS" ] && mkdir -p "$AGENTS"
for d in "$SRC"/skills/*/; do
  name="$(basename "$d")"
  ln -sfn "$d" "$DEST/$name"
  echo "linked $name -> $DEST/$name"
  if [ -n "$AGENTS" ]; then
    ln -sfn "$d" "$AGENTS/$name"
    echo "linked $name -> $AGENTS/$name"
  fi
done
echo "Done. Restart your agent (Claude Code, OpenCode, Codex) to load."
