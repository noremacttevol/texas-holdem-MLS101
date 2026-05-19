Edit an existing entry in `vault/_inbox/inbox.md` in the `noremacttevol/brain` GitHub repo.

## Steps

1. Use `mcp__github__get_file_contents` with `owner=noremacttevol`, `repo=brain`, `path=vault/_inbox/inbox.md`. Capture the `sha`.

2. Decode the base64 `content` field and display the current inbox contents so the user can see what's there.

3. Parse `$ARGUMENTS` to understand the edit intent:
   - If `$ARGUMENTS` is a specific instruction (e.g. "change the note about X to say Y"), apply that edit directly.
   - If `$ARGUMENTS` is empty or vague, ask the user: "Which entry would you like to edit, and what should it say?"
   - Apply only the change requested — do not reformat or modify other entries.

4. Show a diff of what changed (old vs. new text) and ask the user to confirm before writing.

5. On confirmation, use `mcp__github__create_or_update_file` with:
   - `owner=noremacttevol`
   - `repo=brain`
   - `path=vault/_inbox/inbox.md`
   - `message=inbox: edit note`
   - `content=` the updated markdown encoded as base64
   - `sha=` the sha from step 1

6. Confirm success with the commit SHA.
