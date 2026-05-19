Add a new note to `vault/_inbox/inbox.md` in the `noremacttevol/brain` GitHub repo.

## Steps

1. Use `mcp__github__get_file_contents` with `owner=noremacttevol`, `repo=brain`, `path=vault/_inbox/inbox.md` to read the current inbox. Capture the `sha` from the response — you'll need it to update the file.

2. Decode the base64 `content` field to get the current markdown text.

3. Get the current date and time (ISO 8601, e.g. `2026-05-18 14:32`).

4. Append a new entry at the bottom of the file in this format:
   ```
   
   ---
   
   **$ARGUMENTS**
   
   _Added: <timestamp>_
   ```
   If `$ARGUMENTS` is empty, ask the user what note they'd like to add before proceeding.

5. Use `mcp__github__create_or_update_file` with:
   - `owner=noremacttevol`
   - `repo=brain`
   - `path=vault/_inbox/inbox.md`
   - `message=inbox: add note`
   - `content=` the updated markdown encoded as base64
   - `sha=` the sha captured in step 1

6. Confirm success by printing the note that was added and the commit SHA.
