#!/bin/bash
# Sets up ~/notes as a git clone of this repo's vault/ folder,
# and installs Claude Code skills. Run from repo root.
set -e

REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VAULT="$HOME/notes"
SKILLS="$HOME/.claude/skills"
REPO_URL="https://github.com/noremacttevol/texas-holdem.git"

echo "=== Notes system setup ==="

# Clone repo into ~/notes-repo if not there, then symlink vault
if [ ! -d "$HOME/notes-repo/.git" ]; then
  echo "  cloning repo..."
  git clone "$REPO_URL" "$HOME/notes-repo"
fi

# Make ~/notes point to the vault/ folder inside the clone
if [ ! -e "$VAULT" ]; then
  ln -s "$HOME/notes-repo/vault" "$VAULT"
  echo "  linked: $VAULT → ~/notes-repo/vault"
else
  echo "  skipped (exists): $VAULT"
fi

# Install skills
mkdir -p "$SKILLS"
for skill in capture ingest-note process-inbox wiki-query weekly-review; do
  src="$REPO_ROOT/notes-system/.claude/skills/$skill"
  dst="$SKILLS/$skill"
  if [ ! -d "$dst" ]; then
    cp -r "$src" "$dst"
    echo "  skill installed: /$skill"
  else
    echo "  skill skipped (exists): /$skill"
  fi
done

echo ""
echo "=== Done ==="
echo ""
echo "Your notes vault: $VAULT"
echo "  (syncs with GitHub automatically via git push/pull)"
echo ""
echo "To use:"
echo "  cd ~/notes && claude"
echo ""
echo "Obsidian:"
echo "  Install obsidian-git plugin"
echo "  Open ~/notes-repo as vault (not ~/notes)"
echo "  obsidian-git will auto pull/push to GitHub"
echo ""
echo "Phone:"
echo "  Open claude.ai — this repo's CLAUDE.md tells it exactly what to do"
echo "  Say 'capture: [your thought]' and Claude writes it to GitHub directly"
