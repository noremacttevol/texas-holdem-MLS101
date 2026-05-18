Archive processed entries from `vault/_inbox/inbox.md` in the `noremacttevol/brain` GitHub repo.

## Steps

1. Use `mcp__github__get_file_contents` with `owner=noremacttevol`, `repo=brain`, `path=vault/_inbox/inbox.md`. Capture the `sha`.

2. Decode the base64 `content` field and display all current entries.

3. Parse `$ARGUMENTS` to determine what to clear:
   - `all` — mark every entry for removal after archiving
   - A keyword or phrase — remove only entries that contain it (case-insensitive); show which ones matched and ask for confirmation
   - Empty — ask the user: "Clear all entries, or a specific one? (Provide a keyword or 'all')"

4. Before removing anything, check if `vault/_inbox/archive.md` exists:
   - Use `mcp__github__get_file_contents` with `path=vault/_inbox/archive.md`
   - If it exists, decode it and capture its `sha`. If it doesn't exist (404), start with an empty string and no sha.

5. Prepend the cleared entries to `vault/_inbox/archive.md` with a dated section header:
   ```
   ## Archived <YYYY-MM-DD>
   
   <entries here>
   
   ```
   Then use `mcp__github__create_or_update_file` to write the updated archive (include `sha` if the file already existed).

6. Rebuild `vault/_inbox/inbox.md` with the cleared entries removed. Keep the original header (everything before the first `---`) intact. Use `mcp__github__create_or_update_file` to write it back with `sha` from step 1 and commit message `inbox: clear entries`.

7. Confirm: show how many entries were archived and print the two commit SHAs (archive + inbox).
