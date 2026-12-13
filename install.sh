#!/usr/bin/env bash
# Install the TDD skill set into a project (Cursor).
#
#   ./install.sh <project-dir>                  skills, subagents and rule into the project
#   ./install.sh <project-dir> --global-skills  skills and subagents into ~/.cursor, rule into the project
#   ./install.sh <project-dir> --uninstall      remove skills, subagents and rule (keeps your docs, glossary, naming rule, AGENTS.md)
#
# The .cursor/skills/tdd folder and the three tdd-*.md subagents are managed by this
# script and replaced on every run (do not edit them there; edit this set and re-run).
# Your naming rule, AGENTS.md section and glossary are never overwritten.
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
PROJECT="${1:-}"
MODE="${2:-}"
AGENTS=(tdd-implementer tdd-verifier tdd-analyst tdd-curator)

if [[ -z "$PROJECT" || ! -d "$PROJECT" ]]; then
  echo "Usage: $0 <project-dir> [--global-skills | --uninstall]" >&2
  exit 2
fi
PROJECT="$(cd "$PROJECT" && pwd)"
RULES_DEST="$PROJECT/.cursor/rules"

if [[ "$MODE" == "--global-skills" ]]; then
  SKILLS_DEST="$HOME/.cursor/skills/tdd"
  AGENTS_DEST="$HOME/.cursor/agents"
else
  SKILLS_DEST="$PROJECT/.cursor/skills/tdd"
  AGENTS_DEST="$PROJECT/.cursor/agents"
fi

if [[ "$MODE" == "--uninstall" ]]; then
  for base in "$PROJECT/.cursor" "$HOME/.cursor"; do
    if [[ -d "$base/skills/tdd" ]]; then
      read -r -p "Remove $base/skills/tdd and its tdd subagents? [y/N] " a
      if [[ "$a" == "y" || "$a" == "Y" ]]; then
        rm -rf "$base/skills/tdd"
        for a2 in "${AGENTS[@]}"; do rm -f "$base/agents/$a2.md"; done
        echo "✓ removed skills and subagents from $base"
      fi
    fi
  done
  rm -f "$RULES_DEST/tdd-guardrails.mdc" "$RULES_DEST/tdd-core.mdc"
  echo "✓ removed the guardrails rule"
  echo "Kept: docs/tdd, docs/solutions, CONCEPTS.md, CODING_STANDARDS.md, naming-conventions.mdc, AGENTS.md (remove its TDD section by hand if you want)."
  exit 0
fi

mkdir -p "$RULES_DEST" "$AGENTS_DEST" "$PROJECT/docs/tdd" "$PROJECT/docs/solutions"

# 1. Skills: replace the managed folder so renamed or removed skills do not linger
rm -rf "$SKILLS_DEST"
mkdir -p "$SKILLS_DEST"
cp -R "$HERE/skills/." "$SKILLS_DEST/"
find "$SKILLS_DEST" -name "*.py" -exec chmod +x {} +
echo "✓ skills      → $SKILLS_DEST ($(ls "$SKILLS_DEST" | wc -l | tr -d ' ') skills)"

# 2. Subagents (flat files: Cursor treats any .md under .cursor/agents as a subagent)
for a in "${AGENTS[@]}"; do cp "$HERE/agents/$a.md" "$AGENTS_DEST/$a.md"; done
echo "✓ subagents   → $AGENTS_DEST (${AGENTS[*]})"

# 3. Rules: guardrails always updated (old larger rule removed); naming rule only if absent
rm -f "$RULES_DEST/tdd-core.mdc"
cp "$HERE/rules/tdd-guardrails.mdc" "$RULES_DEST/tdd-guardrails.mdc"
echo "✓ rule        → $RULES_DEST/tdd-guardrails.mdc"
if [[ -e "$RULES_DEST/naming-conventions.mdc" ]]; then
  echo "• naming rule exists, left unchanged"
else
  cp "$HERE/rules/naming-conventions.mdc" "$RULES_DEST/naming-conventions.mdc"
  echo "✓ naming rule → $RULES_DEST/naming-conventions.mdc  (/tdd-setup-repo can tailor it)"
fi

# 4. AGENTS.md section (append once)
if [[ -f "$PROJECT/AGENTS.md" ]] && grep -q "^## TDD workflow" "$PROJECT/AGENTS.md"; then
  echo "• AGENTS.md already has a TDD workflow section, left unchanged"
else
  { [[ -f "$PROJECT/AGENTS.md" ]] && echo; cat "$HERE/AGENTS.tdd.md"; } >> "$PROJECT/AGENTS.md"
  echo "✓ AGENTS.md   → TDD workflow section added (/tdd-setup-repo fills the <TODO> lines)"
fi

# 5. Concepts (only if absent). CODING_STANDARDS.md is optional: /tdd-setup-repo offers it.
if [[ -e "$PROJECT/CONCEPTS.md" ]]; then
  echo "• CONCEPTS.md exists, left unchanged"
else
  cp "$HERE/CONCEPTS.template.md" "$PROJECT/CONCEPTS.md"
  echo "✓ concepts    → CONCEPTS.md  (/tdd-setup-repo can seed it from your entities)"
fi
[[ -e "$PROJECT/docs/GLOSSARY.md" ]] && echo "• docs/GLOSSARY.md found: move its terms into CONCEPTS.md"

echo
echo "Restart Cursor, then in Agent mode:  /tdd-setup-repo"
echo "Start a story:                       /tdd-run-ticket PROJ-123"
echo "Lost? Any time:                      /tdd-help"
