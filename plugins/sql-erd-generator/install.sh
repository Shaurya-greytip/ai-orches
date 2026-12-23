#!/usr/bin/env bash
# Install sql-erd-generator as a local Cursor plugin, once per machine.
#
#   ./install.sh               copy it to ~/.cursor/plugins/local (or $CURSOR_HOME/plugins/local)
#   ./install.sh --uninstall   remove that copy
#
# The copy is replaced on every run: edit this folder and run again, never the copy.
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
DEST="${CURSOR_HOME:-$HOME/.cursor}/plugins/local/sql-erd-generator"

case "${1:-}" in
  "") ;;
  --uninstall) rm -rf "$DEST"; echo "✓ removed $DEST"; exit 0 ;;
  -h|--help) sed -n '2,7p' "$0"; exit 0 ;;
  *) echo "Unknown option: $1 (try --help)" >&2; exit 2 ;;
esac

# A copy, not a symlink: Cursor skips links that point outside plugins/local.
rm -rf "$DEST"
mkdir -p "$DEST"
cp -R "$HERE/.cursor-plugin" "$HERE/skills" "$HERE/README.md" "$DEST/"
find "$DEST" -name __pycache__ -prune -exec rm -rf {} +
echo "✓ plugin → $DEST"
echo "Restart Cursor. Then, in an Agent chat, mention your .sql files and ask for an ERD."
