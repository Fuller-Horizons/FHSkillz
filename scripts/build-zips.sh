#!/usr/bin/env bash
# Packages every skill into dist/<name>.zip for upload surfaces (claude.ai
# Customize → Skills, ChatGPT Skills → Upload). Each archive's ROOT is the
# skill folder (<name>/SKILL.md). Files are stored 0644 with LF endings, and
# descriptions over claude.ai's 200-char limit use metadata.short-description.
# Usage: scripts/build-zips.sh [--only <name> ...]
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
exec python3 "$ROOT/scripts/build_zips.py" --repo "$ROOT" "$@"
