from __future__ import annotations

import argparse
import base64
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from email.utils import getaddresses
from pathlib import Path
from typing import Any
from urllib.parse import urlparse
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


ROOT = Path(__file__).resolve().parent
GRAPH_SCOPES = ["https://graph.microsoft.com/Mail.ReadWrite"]
JIRA_FIELDS = (
    "summary,status,assignee,priority,duedate,created,updated,"
    "resolutiondate,issuetype,project,labels"
)
KEY_PATTERN = re.compile(r"[A-Za-z][A-Za-z0-9_]*\Z")


class ConfigurationError(ValueError):
    pass


@dataclass(frozen=True)
class Config:
    site_url: str
    atlassian_email: str
    atlassian_api_token: str
    jira_project_keys: tuple[str, ...]
    confluence_space_keys: tuple[str, ...]
    recipients: tuple[str, ...]
    msal_client_id: str
    msal_tenant_id: str
    timezone_name: str

    @classmethod
    def from_environment(cls) -> "Config":
        required = (
            "ATLASSIAN_SITE_URL",
            "ATLASSIAN_EMAIL",
            "ATLASSIAN_API_TOKEN",
            "JIRA_PROJECT_KEYS",
            "CONFLUENCE_SPACE_KEYS",
            "REPORT_RECIPIENTS",
            "MSAL_CLIENT_ID",
        )
        missing = [key for key in required if not os.environ.get(key, "").strip()]
        if missing:
            raise ConfigurationError(
                "Set the following values in weekly_status/.env: "
                + ", ".join(missing)
            )

        site_url = os.environ["ATLASSIAN_SITE_URL"].rstrip("/")
        parsed_url = urlparse(site_url)
        if parsed_url.scheme != "https" or not parsed_url.netloc or parsed_url.path:
            raise ConfigurationError(
                "ATLASSIAN_SITE_URL must be an HTTPS site origin, "
                "for example https://example.atlassian.net"
            )

        try:
            timezone_name = os.environ.get("REPORT_TIMEZONE", "Europe/Warsaw")
            ZoneInfo(timezone_name)
        except ZoneInfoNotFoundError as error:
            raise ConfigurationError(
                f"Unknown REPORT_TIMEZONE: {timezone_name}"
            ) from error

        return cls(
            site_url=site_url,
            atlassian_email=os.environ["ATLASSIAN_EMAIL"].strip(),
            atlassian_api_token=os.environ["ATLASSIAN_API_TOKEN"].strip(),
            jira_project_keys=_parse_keys(
                os.environ["JIRA_PROJECT_KEYS"], "JIRA_PROJECT_KEYS"
            ),
            confluence_space_keys=_parse_keys(
                os.environ["CONFLUENCE_SPACE_KEYS"], "CONFLUENCE_SPACE_KEYS"
            ),
            recipients=_parse_recipients(os.environ["REPORT_RECIPIENTS"]),
            msal_client_id=os.environ["MSAL_CLIENT_ID"].strip(),
            msal_tenant_id=os.environ.get("MSAL_TENANT_ID", "organizations").strip(),
            timezone_name=timezone_name,
        )


def _parse_keys(value: str, name: str) -> tuple[str, ...]:
    keys = tuple(part.strip() for part in value.split(",") if part.strip())
    if not keys or any(not KEY_PATTERN.fullmatch(key) for key in keys):
        raise ConfigurationError(
            f"{name} must be a comma-separated list of valid Jira project "
            "or Confluence space keys."
        )
    return keys


def _parse_recipients(value: str) -> tuple[str, ...]:
    recipients = tuple(
        address.strip()
        for _, address in getaddresses([value])
        if address.strip()
    )
    if not recipients or any(
        "@" not in address or "\r" in address or "\n" in address
        for address in recipients
    ):
        raise ConfigurationError(
            "REPORT_RECIPIENTS must contain one or more valid email addresses."
        )
    return recipients


def build_jira_jql(
    project_keys: tuple[str, ...], start: datetime
) -> str:
    projects = ", ".join(project_keys)
    start_text = start.strftime("%Y-%m-%d %H:%M")
    return (
        f"project in ({projects}) AND "
        f'(created >= "{start_text}" OR updated >= "{start_text}" OR '
        "statusCategory != Done) ORDER BY updated DESC"
    )


def build_confluence_cql(space_keys: tuple[str, ...], start: datetime) -> str:
    spaces = ", ".join(space_keys)
    return (
        f"space in ({spaces}) AND type = page "
        f'AND lastmodified >= "{start.date().isoformat()}"'
    )


def _request_json(
    url: str, headers: dict[str, str], payload: dict[str, Any] | None = None
) -> dict[str, Any]:
    body = json.dumps(payload).encode("utf-8") if payload is not None else None
    request_headers = {"Accept": "application/json", **headers}
    if body is not None:
        request_headers["Content-Type"] = "application/json"
    request = urllib.request.Request(
        url, data=body, headers=request_headers, method="POST" if body else "GET"
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            result = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8", errors="replace")[:500]
        raise RuntimeError(
            f"HTTP {error.code} from {url}: {detail or error.reason}"
        ) from error
    except urllib.error.URLError as error:
        raise RuntimeError(f"Could not connect to {url}: {error.reason}") from error
    except json.JSONDecodeError as error:
        raise RuntimeError(f"Invalid JSON response from {url}") from error

    if not isinstance(result, dict):
        raise RuntimeError(f"Expected a JSON object from {url}")
    return result


def _atlassian_headers(config: Config) -> dict[str, str]:
    credentials = f"{config.atlassian_email}:{config.atlassian_api_token}"
    encoded = base64.b64encode(credentials.encode("utf-8")).decode("ascii")
    return {"Authorization": f"Basic {encoded}"}


def fetch_jira_issues(
    config: Config, start: datetime
) -> list[dict[str, Any]]:
    endpoint = f"{config.site_url}/rest/api/3/search/jql"
    headers = _atlassian_headers(config)
    issues: list[dict[str, Any]] = []
    next_page_token: str | None = None

    while True:
        params: dict[str, str | int] = {
            "jql": build_jira_jql(config.jira_project_keys, start),
            "fields": JIRA_FIELDS,
            "maxResults": 100,
        }
        if next_page_token:
            params["nextPageToken"] = next_page_token
        url = f"{endpoint}?{urllib.parse.urlencode(params)}"
        result = _request_json(url, headers)
        page = result.get("issues", [])
        if not isinstance(page, list):
            raise RuntimeError("Jira search response did not contain an issues list.")
        issues.extend(issue for issue in page if isinstance(issue, dict))
        next_page_token = result.get("nextPageToken")
        if result.get("isLast") is True or not next_page_token or not page:
            break
    return issues


def fetch_confluence_pages(
    config: Config, start: datetime
) -> list[dict[str, Any]]:
    endpoint = f"{config.site_url}/wiki/rest/api/content/search"
    headers = _atlassian_headers(config)
    pages: list[dict[str, Any]] = []
    offset = 0

    while True:
        params = {
            "cql": build_confluence_cql(config.confluence_space_keys, start),
            "limit": 100,
            "start": offset,
            "expand": "space,version",
        }
        url = f"{endpoint}?{urllib.parse.urlencode(params)}"
        result = _request_json(url, headers)
        page = result.get("results", [])
        if not isinstance(page, list):
            raise RuntimeError(
                "Confluence search response did not contain a results list."
            )
        pages.extend(item for item in page if isinstance(item, dict))
        if len(page) < 100:
            break
        offset += len(page)
    return pages


def _parse_datetime(value: Any, timezone: ZoneInfo) -> datetime | None:
    if not isinstance(value, str) or not value:
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=timezone)
    return parsed.astimezone(timezone)


def _is_done(issue: dict[str, Any]) -> bool:
    fields = issue.get("fields") or {}
    status = fields.get("status") or {}
    category = status.get("statusCategory") or {}
    if str(category.get("key", "")).lower() == "done":
        return True
    return str(status.get("name", "")).lower() in {
        "closed",
        "complete",
        "completed",
        "done",
        "resolved",
    }


def _is_blocked(issue: dict[str, Any]) -> bool:
    fields = issue.get("fields") or {}
    status = fields.get("status") or {}
    labels = {str(label).lower() for label in (fields.get("labels") or [])}
    return (
        "block" in str(status.get("name", "")).lower()
        or bool(labels.intersection({"blocker", "blocked"}))
    )


def _issue_date(issue: dict[str, Any], field: str, timezone: ZoneInfo) -> date | None:
    fields = issue.get("fields") or {}
    value = fields.get(field)
    if field == "duedate" and isinstance(value, str):
        try:
            return date.fromisoformat(value)
        except ValueError:
            return None
    parsed = _parse_datetime(value, timezone)
    return parsed.date() if parsed else None


def _item_url(config: Config, issue: dict[str, Any]) -> str:
    key = str(issue.get("key", ""))
    return f"{config.site_url}/browse/{urllib.parse.quote(key, safe='')}"


def _format_issue(config: Config, issue: dict[str, Any]) -> str:
    fields = issue.get("fields") or {}
    status = fields.get("status") or {}
    assignee = fields.get("assignee") or {}
    priority = fields.get("priority") or {}
    key = str(issue.get("key", "Unknown issue"))
    summary = str(fields.get("summary", "(no summary)"))
    status_name = str(status.get("name", "Unknown status"))
    assignee_name = str(assignee.get("displayName", "Unassigned"))
    priority_text = (
        f"; priority {priority['name']}" if priority.get("name") else ""
    )
    due = fields.get("duedate")
    due_text = f"; due {due}" if due else ""
    return (
        f"- {key}: {summary} "
        f"({status_name}; {assignee_name}{priority_text}{due_text})\n"
        f"  {_item_url(config, issue)}"
    )


def _list_section(
    title: str, items: list[dict[str, Any]], formatter: Any
) -> list[str]:
    lines = [title.upper()]
    if not items:
        lines.append("- None identified in the configured data.")
        return lines
    lines.extend(formatter(item) for item in items[:10])
    if len(items) > 10:
        lines.append(f"- …and {len(items) - 10} more.")
    return lines


def render_report(
    config: Config,
    issues: list[dict[str, Any]],
    pages: list[dict[str, Any]],
    start: datetime,
    end: datetime,
) -> str:
    timezone = ZoneInfo(config.timezone_name)
    end_day = end.date()
    future_day = end_day + timedelta(days=7)
    filtered_pages = []
    for page in pages:
        version = page.get("version") or {}
        updated = _parse_datetime(version.get("when"), timezone)
        if updated is None:
            raise RuntimeError(
                "Confluence search returned a page without a version timestamp."
            )
        if start <= updated <= end:
            filtered_pages.append(page)

    updated_issues = [
        issue
        for issue in issues
        if (updated := _parse_datetime(
            (issue.get("fields") or {}).get("updated"), timezone
        ))
        and start <= updated <= end
    ]
    created_count = sum(
        1
        for issue in issues
        if (created := _parse_datetime(
            (issue.get("fields") or {}).get("created"), timezone
        ))
        and start <= created <= end
    )
    updated_issue_keys = {str(issue.get("key", "")) for issue in updated_issues}
    completed = []
    for issue in issues:
        if not _is_done(issue):
            continue
        resolved = _parse_datetime(
            (issue.get("fields") or {}).get("resolutiondate"), timezone
        )
        if (
            resolved and start <= resolved <= end
        ) or str(issue.get("key", "")) in updated_issue_keys:
            completed.append(issue)
    active = [issue for issue in updated_issues if not _is_done(issue)]
    blockers = [issue for issue in issues if not _is_done(issue) and _is_blocked(issue)]
    overdue = [
        issue
        for issue in issues
        if not _is_done(issue)
        and (due := _issue_date(issue, "duedate", timezone))
        and due < end_day
    ]
    due_soon = [
        issue
        for issue in issues
        if not _is_done(issue)
        and (due := _issue_date(issue, "duedate", timezone))
        and end_day <= due <= future_day
    ]
    risks_by_key = {
        str(issue.get("key", id(issue))): issue for issue in overdue + due_soon
    }
    risks = list(risks_by_key.values())

    page_lines = []
    for page in filtered_pages[:10]:
        title = str(page.get("title", "(untitled page)"))
        page_id = str(page.get("id", ""))
        webui = (page.get("_links") or {}).get("webui")
        if webui:
            url = urllib.parse.urljoin(f"{config.site_url}/", webui)
        else:
            url = f"{config.site_url}/wiki/pages/viewpage.action?pageId={page_id}"
        page_lines.append(f"- {title}\n  {url}")

    lines = [
        "WEEKLY STAKEHOLDER STATUS",
        (
            f"Reporting window: {start.strftime('%Y-%m-%d %H:%M %Z')} to "
            f"{end.strftime('%Y-%m-%d %H:%M %Z')} (rolling 7 days)"
        ),
        "",
        "AT A GLANCE",
        f"- Jira projects: {', '.join(config.jira_project_keys)}",
        f"- Confluence spaces: {', '.join(config.confluence_space_keys)}",
        f"- Issues created: {created_count}",
        f"- Issues updated: {len(updated_issues)}",
        f"- Issues completed: {len(completed)}",
        f"- Open blockers: {len(blockers)}",
        f"- Overdue open issues: {len(overdue)}",
        f"- Open issues due in the next 7 days: {len(due_soon)}",
        f"- Confluence pages updated: {len(filtered_pages)}",
        "",
    ]
    lines.extend(
        _list_section(
            "Completed this period",
            completed,
            lambda issue: _format_issue(config, issue),
        )
    )
    lines.append("")
    lines.extend(
        _list_section(
            "Active issues updated this period",
            active,
            lambda issue: _format_issue(config, issue),
        )
    )
    lines.append("")
    lines.extend(
        _list_section(
            "Blockers",
            blockers,
            lambda issue: _format_issue(config, issue),
        )
    )
    lines.append("")
    lines.extend(
        _list_section(
            "Delivery risks: overdue or due soon",
            risks,
            lambda issue: _format_issue(config, issue),
        )
    )
    lines.extend(["", "CONFLUENCE PAGES UPDATED"])
    lines.extend(page_lines or ["- None identified in the configured data."])
    if len(filtered_pages) > 10:
        lines.append(f"- And {len(filtered_pages) - 10} more.")
    return "\n".join(lines)


def _graph_access_token(config: Config) -> str:
    try:
        import msal
    except ImportError as error:
        raise RuntimeError(
            "MSAL is not installed. Run: python -m pip install -r requirements.txt"
        ) from error

    cache_path = (
        Path.home()
        / "Library"
        / "Application Support"
        / "Weekly Status Report"
        / "msal_token_cache.json"
    )
    cache = msal.SerializableTokenCache()
    if cache_path.exists():
        cache.deserialize(cache_path.read_text(encoding="utf-8"))
    authority = (
        "https://login.microsoftonline.com/" + config.msal_tenant_id
    )
    application = msal.PublicClientApplication(
        config.msal_client_id,
        authority=authority,
        token_cache=cache,
    )
    accounts = application.get_accounts()
    result = (
        application.acquire_token_silent(GRAPH_SCOPES, account=accounts[0])
        if accounts
        else None
    )
    if not result:
        flow = application.initiate_device_flow(scopes=GRAPH_SCOPES)
        if not flow.get("user_code"):
            raise RuntimeError(
                "Could not start Microsoft device-code sign-in: "
                + str(flow.get("error_description", flow))
            )
        print(flow["message"], flush=True)
        result = application.acquire_token_by_device_flow(flow)
    if "access_token" not in result:
        raise RuntimeError(
            "Microsoft sign-in failed: "
            + str(result.get("error_description", result.get("error", result)))
        )

    if cache.has_state_changed:
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        cache_path.write_text(cache.serialize(), encoding="utf-8")
        cache_path.chmod(0o600)
    return str(result["access_token"])


def create_outlook_draft(
    config: Config, token: str, subject: str, content: str
) -> str:
    payload = {
        "subject": subject,
        "body": {"contentType": "Text", "content": content},
        "toRecipients": [
            {"emailAddress": {"address": address}}
            for address in config.recipients
        ],
    }
    result = _request_json(
        "https://graph.microsoft.com/v1.0/me/messages",
        {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
        payload,
    )
    draft_id = result.get("id")
    if not isinstance(draft_id, str) or not draft_id:
        raise RuntimeError("Microsoft Graph created no identifiable draft.")
    return draft_id


def _period(timezone_name: str) -> tuple[datetime, datetime]:
    timezone = ZoneInfo(timezone_name)
    end = datetime.now(timezone)
    return end - timedelta(days=7), end


def main() -> int:
    try:
        from dotenv import load_dotenv
    except ImportError as error:
        raise RuntimeError(
            "python-dotenv is not installed. Run: "
            "python -m pip install -r requirements.txt"
        ) from error
    load_dotenv(ROOT / ".env")

    parser = argparse.ArgumentParser(
        description="Create a weekly Jira/Confluence status report as an Outlook draft."
    )
    parser.add_argument(
        "--preview",
        action="store_true",
        help="Print the report instead of creating an Outlook draft.",
    )
    parser.add_argument(
        "--authenticate-only",
        action="store_true",
        help="Sign in to Microsoft and cache delegated access for scheduled runs.",
    )
    args = parser.parse_args()

    config = Config.from_environment()
    if args.authenticate_only:
        _graph_access_token(config)
        print("Microsoft sign-in cached for future scheduled runs.")
        return 0

    start, end = _period(config.timezone_name)
    issues = fetch_jira_issues(config, start)
    pages = fetch_confluence_pages(config, start)
    report = render_report(config, issues, pages, start, end)
    if args.preview:
        print(report)
        return 0

    subject = (
        f"Weekly status | {start.date().isoformat()} to {end.date().isoformat()}"
    )
    token = _graph_access_token(config)
    draft_id = create_outlook_draft(config, token, subject, report)
    print(f"Created an Outlook draft for {len(config.recipients)} recipient(s).")
    print(f"Draft ID: {draft_id}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ConfigurationError, RuntimeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        raise SystemExit(1) from error
