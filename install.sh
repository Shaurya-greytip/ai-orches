#!/usr/bin/env bash
# Install the ai-orchestrator skill set for Cursor, once per machine.
#
#   ./install.sh                       skills and subagents into ~/.cursor (or $CURSOR_HOME)
#   ./install.sh --plugin              the same set as a local Cursor plugin instead (~/.cursor/plugins/local)
#   ./install.sh --dry-run             show what would change, change nothing
#   ./install.sh --to-harness <dir>    put the set into a harness repo instead (<dir>/skills, <dir>/agents)
#   ./install.sh --uninstall [--yes]   remove the set, however it was installed
#
# Each repo is then set up from inside Cursor with /setup-repo, which writes that
# repo's rule, AGENTS.md section, CONCEPTS.md and work folders. This script never touches a repo.
#
# The skills/ai-orchestrator folder and the four orch-*.md subagents are managed: they are
# replaced on every run, so edit this set and re-run, never the installed copy.
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
VERSION="$(cat "$HERE/VERSION" 2>/dev/null || echo dev)"
AGENTS=(orch-implementer orch-verifier orch-analyst orch-curator)
OLD_AGENTS=(tdd-implementer tdd-verifier tdd-analyst tdd-curator)

DRY=0; UNINSTALL=0; YES=0; HARNESS=""; PLUGIN=0
while [[ $# -gt 0 ]]; do
  case "$1" in
    --dry-run) DRY=1 ;;
    --plugin) PLUGIN=1 ;;
    --uninstall) UNINSTALL=1 ;;
    --yes|-y) YES=1 ;;
    --to-harness) HARNESS="${2:-}"; shift
      [[ -n "$HARNESS" && -d "$HARNESS" ]] || { echo "--to-harness needs an existing folder" >&2; exit 2; } ;;
    -h|--help) sed -n '2,14p' "$0"; exit 0 ;;
    *) echo "Unknown option: $1 (try --help)" >&2; exit 2 ;;
  esac
  shift
done

if [[ $PLUGIN -eq 1 && -n "$HARNESS" ]]; then echo "--plugin and --to-harness do not go together" >&2; exit 2; fi
if [[ -n "$HARNESS" ]]; then BASE="$(cd "$HARNESS" && pwd)"; else BASE="${CURSOR_HOME:-$HOME/.cursor}"; fi
SKILLS_DEST="$BASE/skills/ai-orchestrator"
AGENTS_DEST="$BASE/agents"
PLUGIN_DEST="$BASE/plugins/local/ai-orchestrator"

run() { if [[ $DRY -eq 1 ]]; then echo "  would: $*"; else "$@"; fi; }
say() { echo "$@"; }

[[ $DRY -eq 1 ]] && say "Dry run: nothing will change."
say "Target: $BASE  (ai-orchestrator $VERSION)"

# Old layout (the earlier "tdd" set): skills/tdd and tdd-*.md subagents
old_layout() {
  if [[ -f "$BASE/skills/tdd/tdd-run-ticket/SKILL.md" ]]; then
    say "• old set found: $BASE/skills/tdd → removing (replaced by skills/ai-orchestrator)"
    run rm -rf "$BASE/skills/tdd"
  fi
  for a in "${OLD_AGENTS[@]}"; do
    if [[ -f "$AGENTS_DEST/$a.md" ]] && grep -q "TDD" "$AGENTS_DEST/$a.md"; then
      say "• old subagent $a.md → removing (replaced by orch-*)"
      run rm -f "$AGENTS_DEST/$a.md"
    fi
  done
  return 0
}

# Cursor loads the plain install and the plugin side by side, so only one may stay.
remove_plain() {
  [[ -d "$SKILLS_DEST" ]] || return 0
  say "• plain install found: $SKILLS_DEST and the orch-* subagents → removing"
  run rm -rf "$SKILLS_DEST"
  for a in "${AGENTS[@]}"; do run rm -f "$AGENTS_DEST/$a.md"; done
}
remove_plugin() {
  [[ -e "$PLUGIN_DEST" || -L "$PLUGIN_DEST" ]] || return 0
  say "• plugin found: $PLUGIN_DEST → removing"
  run rm -rf "$PLUGIN_DEST"
}

if [[ $UNINSTALL -eq 1 ]]; then
  if [[ $DRY -eq 0 && $YES -eq 0 ]]; then
    if [[ ! -t 0 ]]; then echo "Not a terminal: add --yes to uninstall." >&2; exit 2; fi
    read -r -p "Remove ai-orchestrator (skills, orch-* subagents, local plugin) from $BASE? Repos are left alone. [y/N] " a
    [[ "$a" == "y" || "$a" == "Y" ]] || { say "Nothing removed."; exit 0; }
  fi
  run rm -rf "$SKILLS_DEST"
  for a in "${AGENTS[@]}"; do run rm -f "$AGENTS_DEST/$a.md"; done
  remove_plugin
  old_layout
  say "✓ removed. Each repo keeps its docs, rule and AGENTS.md section; delete .cursor/rules/orch-guardrails.mdc there to switch the rule off."
  exit 0
fi

old_layout

count_skills() { find "$1" -mindepth 2 -maxdepth 2 -name SKILL.md | wc -l | tr -d ' '; }

if [[ $PLUGIN -eq 1 ]]; then
  # A copy, not a symlink: Cursor skips links that point outside plugins/local.
  remove_plain
  run rm -rf "$PLUGIN_DEST"
  run mkdir -p "$PLUGIN_DEST"
  for f in .cursor-plugin skills agents README.md CHANGELOG.md VERSION; do run cp -R "$HERE/$f" "$PLUGIN_DEST/"; done
  if [[ $DRY -eq 0 ]]; then
    find "$PLUGIN_DEST" -name __pycache__ -prune -exec rm -rf {} +
    find "$PLUGIN_DEST/skills" -name "*.py" -exec chmod +x {} +
  fi
  say "✓ plugin    → $PLUGIN_DEST ($(count_skills "$HERE/skills") skills, ${#AGENTS[@]} subagents)"
else
  # 1. Skills: replace the managed folder so renamed or removed skills do not linger
  remove_plugin
  run mkdir -p "$BASE/skills"
  run rm -rf "$SKILLS_DEST"
  run mkdir -p "$SKILLS_DEST"
  run cp -R "$HERE/skills/." "$SKILLS_DEST/"
  run cp "$HERE/VERSION" "$SKILLS_DEST/VERSION"
  if [[ $DRY -eq 0 ]]; then find "$SKILLS_DEST" -name "*.py" -exec chmod +x {} +; fi
  say "✓ skills    → $SKILLS_DEST ($(count_skills "$HERE/skills") skills)"

  # 2. Subagents: flat files (Cursor treats every .md under agents/ as a subagent)
  run mkdir -p "$AGENTS_DEST"
  for a in "${AGENTS[@]}"; do run cp "$HERE/agents/$a.md" "$AGENTS_DEST/$a.md"; done
  say "✓ subagents → $AGENTS_DEST (${AGENTS[*]})"
fi

# A copy added by URL or from a marketplace is Cursor's to remove
if [[ -d "$BASE/plugins/cache" ]]; then
  hit=$(find "$BASE/plugins/cache" -maxdepth 7 -path "*/skills/what-to-do/SKILL.md" 2>/dev/null | head -1 || true)
  [[ -n "$hit" ]] && say "• ai-orchestrator is also installed as a marketplace plugin (${hit%/skills/*}): remove it in Cursor under Customize, or every command shows twice"
fi

# 3. Skills that compete with these flows
for d in "$BASE/skills" "$HOME/.claude/skills" "$HOME/.codex/skills"; do
  [[ -d "$d" ]] || continue
  for c in test-driven-development tdd writing-plans executing-plans; do
    hit=$(find "$d" -maxdepth 3 -type d -name "$c" 2>/dev/null | grep -v "/ai-orchestrator/" | head -1 || true)
    [[ -n "$hit" ]] && say "• competing skill: $hit (/setup-repo explains the options)"
  done
done

echo
if [[ -n "$HARNESS" ]]; then
  say "Commit the harness repo and run its install."
  say "If the harness mirrors ~/.cursor/skills with rsync --delete, a separately installed"
  say "skills/ai-orchestrator would be removed: keep the set in the harness only."
else
  if [[ $PLUGIN -eq 1 ]]; then say "Check it in Cursor: Customize lists ai-orchestrator. Nothing there? An Enterprise admin has to allow local plugins."; fi
  say "Restart Cursor. Then in each repo, in Agent mode:  /setup-repo"
  say "Lost at any point:                                  /what-to-do"
fi
