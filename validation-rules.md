# Validation Rules

Use these checks for every file type before considering work complete:

1. **Confirm scope and location.** Verify the file is in the requested path and contains only changes needed for the task.
2. **Check syntax and format.** Parse or validate it with the appropriate tool, such as a compiler, linter, JSON/YAML parser, or Markdown checker.
3. **Check required content.** Confirm required sections, keys, fields, values, and data types are present and correctly named.
4. **Verify references.** Check that links, paths, imports, identifiers, and referenced resources resolve and point to the intended targets.
5. **Check sensitive content.** Ensure the file contains no accidentally exposed credentials, tokens, private data, or unrelated personal information.
6. **Run relevant validation and inspect changes.** Run the smallest applicable test or validation command, then review the diff for unintended edits or behavior changes.
