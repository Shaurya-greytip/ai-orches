#!/usr/bin/env bash
# Install the ai-orchestrator skill set for Cursor, once per machine.
#
#   ./install.sh                       skills and subagents into ~/.cursor (or $CURSOR_HOME)
#   ./install.sh --dry-run             show what would change, change nothing
#   ./install.sh --to-harness <dir>    put the set into a harness repo instead (<dir>/skills, <dir>/agents)
#   ./install.sh --uninstall [--yes]   remove the skills folder and the four orch-* subagents
#
# Each repo is then set up from inside Cursor with /setting-up-a-repo, which writes that
# repo's rule, AGENTS.md section, CONCEPTS.md and work folders. This script never touches a repo.
#
# The skills/ai-orchestrator folder and the four orch-*.md subagents are managed: they are
# replaced on every run, so edit this set and re-run, never the installed copy.
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
VERSION="$(cat "$HERE/VERSION" 2>/dev/null || echo dev)"
AGENTS=(orch-implementer orch-verifier orch-analyst orch-curator)
OLD_AGENTS=(tdd-implementer tdd-verifier tdd-analyst tdd-curator)

DRY=0; UNINSTALL=0; YES=0; HARNESS=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --dry-run) DRY=1 ;;
    --uninstall) UNINSTALL=1 ;;
    --yes|-y) YES=1 ;;
    --to-harness) HARNESS="${2:-}"; shift
      [[ -n "$HARNESS" && -d "$HARNESS" ]] || { echo "--to-harness needs an existing folder" >&2; exit 2; } ;;
    -h|--help) sed -n '2,13p' "$0"; exit 0 ;;
    *) echo "Unknown option: $1 (try --help)" >&2; exit 2 ;;
  esac
  shift
done

if [[ -n "$HARNESS" ]]; then BASE="$(cd "$HARNESS" && pwd)"; else BASE="${CURSOR_HOME:-$HOME/.cursor}"; fi
SKILLS_DEST="$BASE/skills/ai-orchestrator"
AGENTS_DEST="$BASE/agents"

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

if [[ $UNINSTALL -eq 1 ]]; then
  if [[ $DRY -eq 0 && $YES -eq 0 ]]; then
    if [[ ! -t 0 ]]; then echo "Not a terminal: add --yes to uninstall." >&2; exit 2; fi
    read -r -p "Remove $SKILLS_DEST and the four orch-* subagents? Repos are left alone. [y/N] " a
    [[ "$a" == "y" || "$a" == "Y" ]] || { say "Nothing removed."; exit 0; }
  fi
  run rm -rf "$SKILLS_DEST"
  for a in "${AGENTS[@]}"; do run rm -f "$AGENTS_DEST/$a.md"; done
  old_layout
  say "✓ removed. Each repo keeps its docs, rule and AGENTS.md section; delete .cursor/rules/orch-guardrails.mdc there to switch the rule off."
  exit 0
fi

old_layout

# 1. Skills: replace the managed folder so renamed or removed skills do not linger
run mkdir -p "$BASE/skills"
run rm -rf "$SKILLS_DEST"
run mkdir -p "$SKILLS_DEST"
run cp -R "$HERE/skills/." "$SKILLS_DEST/"
run cp "$HERE/VERSION" "$SKILLS_DEST/VERSION"
if [[ $DRY -eq 0 ]]; then
  find "$SKILLS_DEST" -name "*.py" -exec chmod +x {} +
  n=$(find "$SKILLS_DEST" -mindepth 2 -maxdepth 2 -name SKILL.md | wc -l | tr -d ' ')
else
  n=$(find "$HERE/skills" -mindepth 2 -maxdepth 2 -name SKILL.md | wc -l | tr -d ' ')
fi
say "✓ skills    → $SKILLS_DEST ($n skills)"

# 2. Subagents: flat files (Cursor treats every .md under agents/ as a subagent)
run mkdir -p "$AGENTS_DEST"
for a in "${AGENTS[@]}"; do run cp "$HERE/agents/$a.md" "$AGENTS_DEST/$a.md"; done
say "✓ subagents → $AGENTS_DEST (${AGENTS[*]})"

# 3. Skills that compete with these flows
for d in "$BASE/skills" "$HOME/.claude/skills" "$HOME/.codex/skills"; do
  [[ -d "$d" ]] || continue
  for c in test-driven-development tdd writing-plans executing-plans; do
    hit=$(find "$d" -maxdepth 3 -type d -name "$c" 2>/dev/null | grep -v "/ai-orchestrator/" | head -1 || true)
    [[ -n "$hit" ]] && say "• competing skill: $hit (/setting-up-a-repo explains the options)"
  done
done

echo
if [[ -n "$HARNESS" ]]; then
  say "Commit the harness repo and run its install."
  say "If the harness mirrors ~/.cursor/skills with rsync --delete, a separately installed"
  say "skills/ai-orchestrator would be removed: keep the set in the harness only."
else
  say "Restart Cursor. Then in each repo, in Agent mode:  /setting-up-a-repo"
  say "Lost at any point:                                  /using-ai-orchestrator"
fi
