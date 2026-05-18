# Goal: Use Claude Code from your phone, anywhere

SSH into this Linux desktop from Termux on Android. Works on home wifi and on mobile data (via Tailscale). Complete all tasks below in order.

---

## Task 1 — SSH server

1. Install and start SSH server:
   ```
   sudo apt-get install -y openssh-server
   sudo systemctl enable ssh
   sudo systemctl start ssh
   ```
2. Confirm it's running: `sudo systemctl status ssh`
3. Get this machine's local IP: `hostname -I | awk '{print $1}'`
4. Get the username: `whoami`

---

## Task 2 — Tailscale (so SSH works outside home network)

1. Install Tailscale:
   ```
   curl -fsSL https://tailscale.com/install.sh | sh
   sudo tailscale up
   ```
2. The terminal will print a URL — open it in a browser and log in with Google or GitHub (free account)
3. After auth, run: `tailscale ip -4`
4. Save that IP — it works from anywhere, even on mobile data

---

## Task 3 — Notes vault

1. Create vault structure:
   ```
   mkdir -p ~/notes/{_inbox,_templates,wiki,sources,projects,daily}
   ```
2. Copy vault files from this repo (don't overwrite if they exist):
   - `notes-system/vault/CLAUDE.md` → `~/notes/CLAUDE.md`
   - `notes-system/vault/_index.md` → `~/notes/_index.md`
   - `notes-system/vault/_log.md` → `~/notes/_log.md`
   - `notes-system/vault/_inbox/inbox.md` → `~/notes/_inbox/inbox.md`
   - `notes-system/vault/_templates/wiki-page.md` → `~/notes/_templates/wiki-page.md`
   - `notes-system/vault/_templates/daily-note.md` → `~/notes/_templates/daily-note.md`

---

## Task 4 — Claude Code skills

Copy these to `~/.claude/skills/` (create dir if needed):
- `notes-system/.claude/skills/capture`
- `notes-system/.claude/skills/ingest-note`
- `notes-system/.claude/skills/process-inbox`
- `notes-system/.claude/skills/wiki-query`
- `notes-system/.claude/skills/weekly-review`

---

## Task 5 — Syncthing for notes sync (desktop ↔ phone)

1. Install if missing: `sudo apt-get install -y syncthing`
2. Start as user service:
   ```
   systemctl --user enable syncthing
   systemctl --user start syncthing
   ```
3. Wait for API: poll `curl -s http://127.0.0.1:8384/rest/noauth/health` until it responds
4. Get API key from `~/.local/state/syncthing/config.xml` or `~/.config/syncthing/config.xml` — find `<apikey>` tag
5. Add `~/notes` folder if not already there:
   ```
   curl -s -X POST -H "X-API-Key: KEY" -H "Content-Type: application/json" \
     -d '{"id":"notes","label":"notes","path":"FULL_PATH/notes","type":"sendreceive","rescanIntervalS":60}' \
     http://127.0.0.1:8384/rest/config/folders
   ```
6. Get Syncthing device ID: `curl -s -H "X-API-Key: KEY" http://127.0.0.1:8384/rest/system/status | python3 -c "import sys,json; print(json.load(sys.stdin)['myID'])"`

---

## Task 6 — Print the phone setup instructions

After completing all tasks above, print this summary with the actual values filled in:

```
=== YOUR PHONE SETUP ===

Step 1 — Install on Android:
  - Termux: https://f-droid.org/packages/com.termux/
  - Syncthing-Fork: https://f-droid.org/packages/com.github.catfriend1.syncthingandroid/
  - Obsidian: Play Store

Step 2 — SSH from Termux (on home wifi):
  ssh USERNAME@LOCAL_IP

Step 3 — SSH from Termux (anywhere, on mobile data):
  Install Tailscale on Android, log in with same account
  ssh USERNAME@TAILSCALE_IP

Step 4 — Once SSH'd in, run Claude Code:
  cd ~/notes && claude

Step 5 — Sync notes to phone:
  Open Syncthing-Fork on Android
  Add this device ID: SYNCTHING_DEVICE_ID
  Accept the connection on desktop at http://127.0.0.1:8384
  Set notes folder path on Android to: /storage/emulated/0/notes
  Open that folder as a vault in Obsidian
```
