# Local Setup Agent

Complete all of these tasks in order. Use bash freely. Do not stop and ask questions — just do it.

---

## 1. Create the notes vault

```
mkdir -p ~/notes/{_inbox,_templates,wiki,sources,projects,daily}
```

Create these files if they don't exist:

**~/notes/CLAUDE.md** — copy from `notes-system/vault/CLAUDE.md` in this repo  
**~/notes/_index.md** — copy from `notes-system/vault/_index.md`  
**~/notes/_log.md** — copy from `notes-system/vault/_log.md`  
**~/notes/_inbox/inbox.md** — copy from `notes-system/vault/_inbox/inbox.md`  
**~/notes/_templates/wiki-page.md** — copy from `notes-system/vault/_templates/wiki-page.md`  
**~/notes/_templates/daily-note.md** — copy from `notes-system/vault/_templates/daily-note.md`  

---

## 2. Install Claude Code skills

Copy these folders to `~/.claude/skills/` (create the dir if needed):

- `notes-system/.claude/skills/capture`
- `notes-system/.claude/skills/ingest-note`
- `notes-system/.claude/skills/process-inbox`
- `notes-system/.claude/skills/wiki-query`
- `notes-system/.claude/skills/weekly-review`

---

## 3. Install and configure Syncthing

1. Check if syncthing is installed: `which syncthing`
2. If not: `sudo apt-get install -y syncthing`
3. Enable and start as user service:
   ```
   systemctl --user enable syncthing
   systemctl --user start syncthing
   ```
4. Wait until the API responds: `curl -s http://127.0.0.1:8384/rest/noauth/health`
5. Get the API key from `~/.local/state/syncthing/config.xml` or `~/.config/syncthing/config.xml` — look for `<apikey>`
6. Check what folders are already configured:
   ```
   curl -s -H "X-API-Key: KEY" http://127.0.0.1:8384/rest/config/folders
   ```
7. If `~/notes` is not already there, add it:
   ```
   curl -s -X POST -H "X-API-Key: KEY" -H "Content-Type: application/json" \
     -d '{"id":"notes","label":"notes","path":"FULL_PATH_TO_HOME/notes","type":"sendreceive","rescanIntervalS":3600}' \
     http://127.0.0.1:8384/rest/config/folders
   ```
8. Get this machine's Syncthing device ID:
   ```
   curl -s -H "X-API-Key: KEY" http://127.0.0.1:8384/rest/system/status | grep -o '"myID":"[^"]*"'
   ```

---

## 4. Report back

Print a clear summary:
- Whether vault was created or already existed
- Which skills were installed
- Syncthing status (running / not running)
- This machine's Syncthing device ID (the user needs this to connect other devices)
- Exact command to run on the Windows machine to connect it
- What the user needs to do next on their phone

---

## What NOT to do

- Do not sync any folder other than `~/notes`
- Do not touch `~/.config/Claude`, `~/.local/share/Claude`, or any app config folder
- Do not add `~` or any parent of `~/notes` to Syncthing
