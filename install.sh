#!/usr/bin/env bash
set -euo pipefail

TARGET="${1:-antigravity}"
PROJECT_DIR="${2:-}"
REPO_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
SKILL_SRC="$REPO_ROOT/skills/dual-agent-workbench"

install_antigravity() {
  local dst="$HOME/.gemini/config/plugins/dual-agent-workbench"
  mkdir -p "$dst/rules" "$dst/skills/dual-agent-workbench"
  cp "$REPO_ROOT/plugin.json" "$dst/plugin.json"
  cp "$REPO_ROOT/README.md" "$dst/README.md"
  cp "$REPO_ROOT/rules/AGENTS.md" "$dst/rules/AGENTS.md"
  cp -R "$SKILL_SRC/." "$dst/skills/dual-agent-workbench/"
  echo "[OK] Antigravity plugin installed -> $dst"
}

install_codex() {
  local dst="${PROJECT_DIR:+$PROJECT_DIR/.agents/skills/dual-agent-workbench}"
  dst="${dst:-$HOME/.codex/skills/dual-agent-workbench}"
  mkdir -p "$dst"
  cp -R "$SKILL_SRC/." "$dst/"
  echo "[OK] Codex CLI skill installed -> $dst"
}

install_claude() {
  local dst="${PROJECT_DIR:+$PROJECT_DIR/.claude/skills/dual-agent-workbench}"
  dst="${dst:-$HOME/.claude/skills/dual-agent-workbench}"
  mkdir -p "$dst"
  cp -R "$SKILL_SRC/." "$dst/"
  echo "[OK] Claude Code skill installed -> $dst"
}

install_cursor() {
  local root="${PROJECT_DIR:-$HOME}"
  mkdir -p "$root/.cursor/rules" "$root/.cursor/skills/dual-agent-workbench"
  cp "$REPO_ROOT/.cursor/rules/dual-agent-workbench.mdc" "$root/.cursor/rules/dual-agent-workbench.mdc"
  cp -R "$SKILL_SRC/." "$root/.cursor/skills/dual-agent-workbench/"
  echo "[OK] Cursor rule + skill installed -> $root/.cursor"
}

install_gemini() {
  local dst="${PROJECT_DIR:+$PROJECT_DIR/.gemini/skills/dual-agent-workbench}"
  dst="${dst:-$HOME/.gemini/skills/dual-agent-workbench}"
  mkdir -p "$dst"
  cp -R "$SKILL_SRC/." "$dst/"
  echo "[OK] Gemini CLI skill installed -> $dst"
}

case "$TARGET" in
  antigravity) install_antigravity ;;
  codex)       install_codex ;;
  claude)      install_claude ;;
  cursor)      install_cursor ;;
  gemini)      install_gemini ;;
  all)
    install_antigravity
    install_codex
    install_claude
    install_cursor
    install_gemini
    ;;
  *)
    echo "Usage: $0 [antigravity|codex|claude|cursor|gemini|all] [project_dir]" >&2
    exit 2
    ;;
esac
