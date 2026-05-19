Read and display the current contents of `vault/_inbox/inbox.md` from the `noremacttevol/brain` GitHub repo.

## Steps

1. Use `mcp__github__get_file_contents` with `owner=noremacttevol`, `repo=brain`, `path=vault/_inbox/inbox.md`.

2. Decode the base64 `content` field.

3. Display the full markdown content clearly to the user.

4. After displaying, show a summary line: total number of `---` delimiters (entries) and the date of the most recent entry.

If `$ARGUMENTS` is provided, treat it as a search/filter term and only show entries that contain it (case-insensitive). State how many entries matched out of the total.
