#!/usr/bin/env bash
# Install the `accroche` Agent Skill across Cursor, Codex, Antigravity,
# Claude Code, and any tool supporting the open SKILL.md standard.
#
# Usage:
#   ./scripts/install_skill.sh [all|agents|cursor|codex|claude|antigravity ...]
#
# With no arguments, builds dist/accroche-skill.zip, attempts ~/.agents/skills,
# and installs into any detected agent config directory (~/.cursor, ~/.codex,
# ~/.claude, ~/.gemini).

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
SKILL_SRC="$PROJECT_DIR/skills/accroche"
DIST_ZIP="$PROJECT_DIR/dist/accroche-skill.zip"

chmod +x "$SKILL_SRC/scripts/hook_lint.py"

# 1. Build portable Agent Skill ZIP (works for desktop/web skill imports)
mkdir -p "$PROJECT_DIR/dist"
rm -f "$DIST_ZIP"
if command -v zip >/dev/null 2>&1; then
  (cd "$PROJECT_DIR/skills" && zip -rq "$DIST_ZIP" accroche -x '*/__pycache__/*' '*.pyc')
else
  python3 - "$PROJECT_DIR/skills" "$DIST_ZIP" <<'PY'
import sys
import zipfile
from pathlib import Path

skills_dir = Path(sys.argv[1])
out_zip = Path(sys.argv[2])
with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
    for path in sorted((skills_dir / "accroche").rglob("*")):
        if path.is_file() and "__pycache__" not in path.parts:
            zf.write(path, path.relative_to(skills_dir))
PY
fi
echo "Built Agent Skill ZIP: $DIST_ZIP"

install_target() {
  local label="$1"
  local dest_dir="$2"
  local tmp_dir="$dest_dir/accroche.tmp.$$"

  if mkdir -p "$dest_dir" 2>/dev/null && cp -R "$SKILL_SRC" "$tmp_dir" 2>/dev/null; then
    rm -rf "$dest_dir/accroche"
    mv "$tmp_dir" "$dest_dir/accroche"
    echo "Installed $label skill: $dest_dir/accroche"
  else
    rm -rf "$tmp_dir" 2>/dev/null || true
    echo "Skipped $label ($dest_dir) (run outside sandbox to install globally)"
  fi
}

# 2. Install into requested or auto-detected agent skill directories
if [ "$#" -gt 0 ]; then
  for target in "$@"; do
    case "$target" in
      all)
        install_target "shared agents" "$HOME/.agents/skills"
        install_target "Cursor" "$HOME/.cursor/skills"
        install_target "Codex" "$HOME/.codex/skills"
        install_target "Claude Code" "$HOME/.claude/skills"
        install_target "Antigravity" "$HOME/.gemini/config/skills"
        ;;
      agents)
        install_target "shared agents" "$HOME/.agents/skills"
        ;;
      cursor)
        install_target "Cursor" "$HOME/.cursor/skills"
        ;;
      codex)
        install_target "Codex" "$HOME/.codex/skills"
        ;;
      claude)
        install_target "Claude Code" "$HOME/.claude/skills"
        ;;
      antigravity)
        install_target "Antigravity" "$HOME/.gemini/config/skills"
        ;;
      *)
        echo "Unknown target: $target (expected: all|agents|cursor|codex|claude|antigravity)" >&2
        exit 1
        ;;
    esac
  done
else
  # Always try the cross-agent standard location
  install_target "shared agents" "$HOME/.agents/skills"

  # Auto-install into any agent whose parent config dir already exists
  [ -d "$HOME/.cursor" ] && install_target "Cursor" "$HOME/.cursor/skills"
  [ -d "$HOME/.codex" ] && install_target "Codex" "$HOME/.codex/skills"
  [ -d "$HOME/.claude" ] && install_target "Claude Code" "$HOME/.claude/skills"
  [ -d "$HOME/.gemini" ] && install_target "Antigravity" "$HOME/.gemini/config/skills"
fi

echo ""
echo "Done! Next:"
echo "  - Cursor / Codex / Antigravity / Claude Code: invoke /accroche or ask your agent to write or audit a hook"
echo "  - Desktop/web apps with zip skill import: upload $DIST_ZIP"
echo "  - Repo-local install: copy skills/accroche into your project's .agents/skills/ (or .cursor/skills/)"
