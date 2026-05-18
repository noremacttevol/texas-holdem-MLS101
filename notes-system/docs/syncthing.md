# Syncthing Setup — Notes Vault Only

**One rule above all else:** Syncthing only ever touches `~/notes`. Never `~`, never `~/.config`, never `~/.local`.

If Syncthing is already installed on your machine, run the audit step first before adding anything.

---

## Step 1 — Linux desktop

### Install (if not already installed)

```bash
sudo apt install syncthing
```

### Run as a user service (NOT root)

```bash
systemctl --user enable syncthing
systemctl --user start syncthing
```

Confirm it's running:

```bash
systemctl --user status syncthing
```

### Audit any existing folders before adding yours

Open http://127.0.0.1:8384 in your browser.

Look at the **Folders** panel on the left. If you see any folder other than what you intentionally added, **remove it before continuing**. The only folder Syncthing should ever manage is your notes vault.

### Add the notes folder

In the web UI:
1. Click **Add Folder**
2. **Folder Label**: `notes`
3. **Folder Path**: `/home/YOUR_USERNAME/notes` (use the full path, not `~/notes`)
4. Click **Save**

The folder will appear as "Unshared" until you connect a second device.

---

## Step 2 — Windows laptop

Download from https://syncthing.net and run the installer. Syncthing opens a browser window at http://127.0.0.1:8384 automatically.

### Add the notes folder on Windows

1. Click **Add Folder**
2. **Folder Label**: `notes`
3. **Folder Path**: `C:\Users\YOUR_USERNAME\notes`
4. Click **Save** — don't share yet

### Connect the two computers

You need to add each machine as a "device" to the other.

**On Linux** (http://127.0.0.1:8384):
1. Click **Add Remote Device**
2. Open the Windows Syncthing UI and copy the Device ID from **Actions → Show ID**
3. Paste it into the Linux Add Remote Device dialog
4. Click **Save**

**On Windows** — you'll get a prompt asking if you want to add the Linux device. Accept it.

### Share the folder between them

**On Linux**:
1. Click the notes folder → **Edit**
2. Go to the **Sharing** tab
3. Check the Windows device
4. Click **Save**

**On Windows** — you'll get a prompt asking if you want to sync the `notes` folder. Accept it and set the path to `C:\Users\YOUR_USERNAME\notes`.

Wait ~30 seconds. Both devices should show the folder as **Up to Date**.

---

## Step 3 — Android phone

Install **Syncthing-Fork** from F-Droid or Google Play (search "Syncthing-Fork" — it's the actively maintained fork).

### Connect to Linux

1. In Syncthing-Fork, tap **+** → **Add Device**
2. Scan the QR code from the Linux web UI (**Actions → Show ID** has a QR button)
3. Save

**On Linux** — accept the connection request from Android.

### Add the folder on Android

**On Linux**:
1. Edit the notes folder → Sharing tab → check Android device → Save

**On Android** — you'll get a notification to add the shared folder. Tap it:
- Set the local path to somewhere accessible, e.g. `/storage/emulated/0/notes` or a path in your internal storage you can find in Obsidian
- Tap **Save**

Open Obsidian on Android → **Open folder as vault** → navigate to that path.

---

## Step 4 — Verify sync is working

On Linux, create a test file:

```bash
echo "sync test $(date)" > ~/notes/sync-test.md
```

Within 30 seconds it should appear on Windows at `C:\Users\YOU\notes\sync-test.md` and on Android in Obsidian.

Delete the test file when confirmed:

```bash
rm ~/notes/sync-test.md
```

---

## Ongoing: starting Syncthing

Syncthing runs automatically as a user service on Linux (you enabled it with `systemctl --user enable`). On Windows it starts with a tray icon at login. On Android it runs in the background per Syncthing-Fork settings.

You don't need to do anything — just open your notes.

---

## What Syncthing should NEVER be syncing

Check http://127.0.0.1:8384 occasionally. The Folders list should contain **only** your notes folder. If you see any of these, remove them immediately:

- `~` or your home directory
- `~/.config` or any dotfolder
- `~/.local`
- Any system path
- Anything you didn't intentionally add

These are the things that can overwrite application data (like browser history, app state, etc.) when synced from a device that has a clean install.
