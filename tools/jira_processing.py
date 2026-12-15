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
