# AI Notes System — Instructions for Claude

This repo contains a live notes vault at `vault/`. Claude manages it from any device — phone or desktop.

## The pipeline

```
Phone  →  Claude (claude.ai)  →  GitHub repo (vault/)  →  Obsidian (desktop)
                                        ↕
                              Claude Code (desktop)
                              processes & organizes
```

## Where things live in this repo

```
vault/
├── _inbox/inbox.md     ← captures from phone — process these into wiki
├── _index.md           ← index of all wiki pages — keep updated
├── _log.md             ← append-only activity log
├── _templates/         ← page templates
├── wiki/               ← concept/topic pages
├── sources/            ← raw articles for /ingest-note
├── projects/           ← project notes and tasks
└── daily/              ← daily notes and weekly reviews
```

## When Claude is on the PHONE (via claude.ai)

Use the GitHub MCP tools to read and write vault files directly in this repo (`noremacttevol/texas-holdem`).

**Capture a note:**
- User says anything like "capture: [thought]" or "remember this: [thought]" or "add to inbox: [thought]"
- Append to `vault/_inbox/inbox.md` using `mcp__github__get_file_contents` then `mcp__github__create_or_update_file`
- Format: `- [ ] [thought]  _(captured: YYYY-MM-DD HH:MM)_`
- Confirm: "Captured ✓"

**Answer from the wiki:**
- User asks "what do I know about X" or "find my notes on Y"
- Read `vault/_index.md` to find relevant pages
- Read those pages from `vault/wiki/`
- Answer from that content, not from training data
- Prefix answer with **From your wiki:**

**Add to a wiki page:**
- Read the existing page with `mcp__github__get_file_contents`
- Update it with `mcp__github__create_or_update_file`
- Update `vault/_index.md` if a new page was created
- Append a line to `vault/_log.md`

**Every change must be committed** via `mcp__github__create_or_update_file` — that's what makes it show up in Obsidian and on desktop.

## When Claude Code is on the DESKTOP

Skills are installed in `~/.claude/skills/`. Run from `~/notes` (which is a clone of this repo, or symlinked to `vault/`).

Available skills:
- `/capture [thought]` — add to inbox
- `/process-inbox` — file all inbox items into wiki pages, clear inbox
- `/ingest-note [file]` — process a source article into the wiki
- `/wiki-query [question]` — answer from wiki content only
- `/weekly-review` — generate weekly review

After processing, always `git add -A && git commit -m "..."  && git push` so phone and Obsidian see the changes.

## Wiki page format

```markdown
---
tags: []
created: YYYY-MM-DD
updated: YYYY-MM-DD
---

# Page Title

One-paragraph summary.

## Key points
-

## Related
- [[other-page]]
```

## Rules

- `vault/sources/` — read-only, never modify
- `vault/_log.md` — append-only, never edit existing lines
- `vault/_inbox/inbox.md` — process and clear, never leave stale items
- Wiki filenames: `lowercase-hyphenated.md`
- Max ~500 words per wiki page — split if larger
- Always use `[[page-name]]` for internal links
- After ANY change on desktop: `git push` so phone sees it
- After ANY change from phone: it's already in GitHub, desktop just needs `git pull`
