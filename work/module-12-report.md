# Module 12 Completion Report

## Instruction File
- Filename: instructions/use-jira.agent.md

````markdown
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
````

## Script File
- Filename: tools/jira_processing.py
- Language: Python

````python
import argparse
import json
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any, Optional


def _jql_string(value: str) -> str:
    value = value.strip()
    if not value or any(
        ord(character) < 32 or ord(character) == 127 for character in value
    ):
        raise ValueError(
            "JQL values must be non-empty and contain no control characters"
        )
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def _parse_jql_value(value: str) -> str:
    try:
        _jql_string(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError(str(error)) from error
    return value.strip()


def _parse_date(value: str) -> date:
    try:
        parsed_date = date.fromisoformat(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError(
            "must be a valid ISO date (YYYY-MM-DD)"
        ) from error
    if parsed_date.isoformat() != value:
        raise argparse.ArgumentTypeError("must use YYYY-MM-DD date format")
    return parsed_date


def build_jql(
    project: Optional[str] = None,
    status: Optional[str] = None,
    assignee: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
) -> str:
    clauses = []
    if project:
        clauses.append(f"project = {_jql_string(project)}")
    if status:
        clauses.append(f"status = {_jql_string(status)}")
    if assignee:
        clauses.append(f"assignee = {_jql_string(assignee)}")
    if start_date:
        clauses.append(f'created >= "{start_date.isoformat()}"')
    if end_date:
        clauses.append(f'created <= "{end_date.isoformat()}"')
    if not clauses:
        raise ValueError("provide at least one JQL filter")
    if start_date and end_date and start_date > end_date:
        raise ValueError("start date must not be later than end date")
    return " AND ".join(clauses) + " ORDER BY updated DESC"


def _single_line(value: Any, fallback: str) -> str:
    text = str(value).strip() if value is not None else ""
    return " ".join(text.split()) or fallback


def _issue_status(issue: dict[str, Any]) -> tuple[str, str]:
    fields = issue.get("fields")
    fields = fields if isinstance(fields, dict) else {}
    status = fields.get("status")
    status = status if isinstance(status, dict) else {}
    category = status.get("statusCategory")
    category = category if isinstance(category, dict) else {}
    name = _single_line(status.get("name"), "Unknown status")
    normalized_name = name.casefold()
    category_key = str(category.get("key", "")).casefold()

    if category_key == "done" or normalized_name in {
        "closed",
        "complete",
        "completed",
        "done",
        "resolved",
    }:
        section = "Done"
    elif category_key == "new" or normalized_name in {
        "backlog",
        "new",
        "open",
        "to do",
        "to-do",
    }:
        section = "To Do"
    else:
        section = "In Progress"
    return name, section


def render_status_report(issues: list[dict[str, Any]]) -> str:
    sections: dict[str, list[str]] = {
        "Done": [],
        "In Progress": [],
        "To Do": [],
    }
    for issue in issues:
        fields = issue.get("fields")
        fields = fields if isinstance(fields, dict) else {}
        status_name, section = _issue_status(issue)
        assignee = fields.get("assignee")
        if isinstance(assignee, dict):
            assignee = assignee.get("displayName")
        key = _single_line(issue.get("key"), "Unknown issue")
        summary = _single_line(fields.get("summary"), "(no summary)")
        assignee_name = _single_line(assignee, "Unassigned")
        sections[section].append(
            f"- **{key}**: {summary} — {status_name}; assignee: {assignee_name}"
        )

    lines = ["# Jira Status Report"]
    for title, items in sections.items():
        lines.extend(["", f"## {title}", ""])
        lines.extend(items or ["- None"])
    return "\n".join(lines) + "\n"


def load_issues(path: Path) -> list[dict[str, Any]]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except OSError as error:
        raise ValueError(f"cannot read issues file: {error}") from error
    except json.JSONDecodeError as error:
        raise ValueError(f"invalid JSON in issues file: {error}") from error

    issues = payload.get("issues") if isinstance(payload, dict) else payload
    if not isinstance(issues, list) or any(
        not isinstance(issue, dict) for issue in issues
    ):
        raise ValueError(
            "issues JSON must be a list of issue objects or an object with an "
            '"issues" list'
        )
    return issues


def parse_story_points(value: str) -> Decimal:
    try:
        points = Decimal(value)
    except InvalidOperation as error:
        raise argparse.ArgumentTypeError("must be a number") from error
    if not points.is_finite() or points < 0:
        raise argparse.ArgumentTypeError("must be a finite, non-negative number")
    return points


def calculate_velocity(story_points: list[Decimal]) -> Decimal:
    return sum(story_points, Decimal(0))


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build Jira JQL, format issue reports, or total sprint story points."
    )
    commands = parser.add_subparsers(dest="command", required=True)

    jql_parser = commands.add_parser("jql", help="construct a JQL query")
    jql_parser.add_argument("--project", type=_parse_jql_value)
    jql_parser.add_argument("--status", type=_parse_jql_value)
    jql_parser.add_argument("--assignee", type=_parse_jql_value)
    jql_parser.add_argument("--start-date", type=_parse_date)
    jql_parser.add_argument("--end-date", type=_parse_date)

    report_parser = commands.add_parser(
        "report", help="format Jira issues as Markdown"
    )
    report_parser.add_argument("issues_json", type=Path)

    velocity_parser = commands.add_parser(
        "velocity", help="sum story point values for a sprint"
    )
    velocity_parser.add_argument("story_points", nargs="+", type=parse_story_points)

    args = parser.parse_args()
    if args.command == "jql":
        try:
            print(
                build_jql(
                    project=args.project,
                    status=args.status,
                    assignee=args.assignee,
                    start_date=args.start_date,
                    end_date=args.end_date,
                )
            )
        except ValueError as error:
            parser.error(str(error))
    elif args.command == "report":
        try:
            print(render_status_report(load_issues(args.issues_json)), end="")
        except ValueError as error:
            parser.error(str(error))
    else:
        velocity = calculate_velocity(args.story_points)
        print(f"Sprint velocity: {format(velocity.normalize(), 'f')} story points")


if __name__ == "__main__":
    main()
````

## Script Execution Output

```text
usage: jira_processing.py [-h] {jql,report,velocity} ...

Build Jira JQL, format issue reports, or total sprint story points.

positional arguments:
  {jql,report,velocity}
    jql                 construct a JQL query
    report              format Jira issues as Markdown
    velocity            sum story point values for a sprint

optional arguments:
  -h, --help            show this help message and exit
```
