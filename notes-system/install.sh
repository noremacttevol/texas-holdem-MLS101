#!/bin/bash
set -e

VAULT="$HOME/notes"
SKILLS="$HOME/.claude/skills"
REPO="$(cd "$(dirname "$0")/.." && pwd)"

echo "=== Notes system setup ==="

# 1. Vault
mkdir -p "$VAULT"/{_inbox,_templates,wiki,sources,projects,daily}
for f in vault/CLAUDE.md vault/_index.md vault/_log.md vault/_inbox/inbox.md vault/_templates/wiki-page.md vault/_templates/daily-note.md; do
  dest="$VAULT/${f#vault/}"
  [ -f "$dest" ] || cp "$REPO/notes-system/$f" "$dest" && echo "  created $dest"
done

# 2. Skills
mkdir -p "$SKILLS"
for skill in capture ingest-note process-inbox wiki-query weekly-review; do
  [ -d "$SKILLS/$skill" ] || cp -r "$REPO/notes-system/.claude/skills/$skill" "$SKILLS/$skill" && echo "  skill: /$skill"
done

# 3. Syncthing
if ! command -v syncthing &>/dev/null; then
  echo "  installing syncthing..."
  sudo apt-get install -y syncthing
fi

systemctl --user enable syncthing 2>/dev/null || true
systemctl --user start syncthing 2>/dev/null || true
sleep 2

# 4. Add ~/notes folder to Syncthing (if not already there)
API="http://127.0.0.1:8384"
KEY=$(cat "$HOME/.local/state/syncthing/config.xml" 2>/dev/null | grep -o '<apikey>[^<]*' | head -1 | cut -d'>' -f2 \
   || cat "$HOME/.config/syncthing/config.xml" 2>/dev/null | grep -o '<apikey>[^<]*' | head -1 | cut -d'>' -f2)

if [ -n "$KEY" ]; then
  EXISTING=$(curl -sf -H "X-API-Key: $KEY" "$API/rest/config/folders" | grep -o '"path":"[^"]*"' || true)
  if echo "$EXISTING" | grep -q "$VAULT"; then
    echo "  syncthing: $VAULT already configured"
  else
    curl -sf -X POST -H "X-API-Key: $KEY" -H "Content-Type: application/json" \
      -d "{\"id\":\"notes\",\"label\":\"notes\",\"path\":\"$VAULT\",\"type\":\"sendreceive\",\"rescanIntervalS\":3600}" \
      "$API/rest/config/folders" && echo "  syncthing: added $VAULT"
  fi
else
  echo "  syncthing running — open http://127.0.0.1:8384 and add folder: $VAULT"
fi

echo ""
echo "=== Done ==="
echo "  Vault:    $VAULT"
echo "  Skills:   $SKILLS"
echo "  Syncthing: http://127.0.0.1:8384"
echo ""
echo "Next: open http://127.0.0.1:8384 and add your other devices"
echo "Then: cd $VAULT && claude"
