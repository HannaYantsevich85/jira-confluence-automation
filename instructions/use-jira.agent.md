# Use Jira Processing

Use `tools/jira_processing.py` for local Jira-related tasks that need a JQL query string, a Markdown status report from exported issue data, or the total story points for one sprint. The script does not connect to Jira, fetch issues, or execute JQL.

Run commands from the repository root with Python 3:

```bash
python3 tools/jira_processing.py <subcommand> ...
```

## Construct a JQL Query

Use the `jql` subcommand with one or more filters:

```bash
python3 tools/jira_processing.py jql --project OPS --status "In Progress" --assignee "Jane Doe" --start-date 2026-01-01 --end-date 2026-01-31
```

- Available filters are `--project`, `--status`, `--assignee`, `--start-date`, and `--end-date`.
- Dates use `YYYY-MM-DD` and filter the issue `created` date inclusively. If both are given, the start date must not be later than the end date.
- At least one filter is required. The script prints the query, ordered by most recently updated; it does not run it.

## Format a Status Report

Use `report` with a path to a UTF-8 JSON file containing either a list of Jira issue objects or an object with an `issues` list:

```bash
python3 tools/jira_processing.py report issues.json
```

The script prints Markdown to standard output with `Done`, `In Progress`, and `To Do` sections. It groups issues by Jira status category when available, uses common status names as a fallback, and includes each issue key, summary, status, and assignee. Missing values are shown with fallback text.

## Calculate Sprint Velocity

Use `velocity` followed by one or more non-negative, finite story-point values. Decimal values are accepted:

```bash
python3 tools/jira_processing.py velocity 5 3.5 8
```

The script prints the sum as `Sprint velocity: <total> story points`. Treat the result as the total of the supplied values for one sprint, not an average across sprints.

## Presenting Results

- For JQL, return the exact query printed and make clear that it has not been executed.
- For reports, preserve the section headings and issue details; do not claim information that is absent from the input JSON.
- For velocity, report the exact printed total and identify it as the sum of the supplied story points.
- Ask for missing inputs rather than assuming a project, date range, issue data, or story-point values.
