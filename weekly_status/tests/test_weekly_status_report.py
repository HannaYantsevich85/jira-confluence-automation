import unittest
from datetime import datetime
from unittest.mock import patch
from zoneinfo import ZoneInfo

from weekly_status_report import (
    Config,
    ConfigurationError,
    _parse_keys,
    build_confluence_cql,
    build_jira_jql,
    fetch_jira_issues,
    render_report,
)


class QueryTests(unittest.TestCase):
    def setUp(self):
        self.start = datetime(2026, 12, 3, 15, 0, tzinfo=ZoneInfo("Europe/Warsaw"))

    def test_jira_query_is_scoped_and_includes_risk_signals(self):
        query = build_jira_jql(("OPS", "PLATFORM"), self.start)

        self.assertIn("project in (OPS, PLATFORM)", query)
        self.assertIn("statusCategory != Done", query)
        self.assertIn('updated >= "2026-12-03 15:00"', query)

    def test_confluence_query_is_scoped_and_date_bounded(self):
        query = build_confluence_cql(("TEAM",), self.start)

        self.assertIn("space in (TEAM)", query)
        self.assertIn('lastmodified >= "2026-12-03"', query)

    def test_invalid_key_input_is_rejected(self):
        with self.assertRaises(ConfigurationError):
            _parse_keys("OPS) OR project is not EMPTY", "JIRA_PROJECT_KEYS")

    def test_missing_scope_fails_closed(self):
        with patch.dict("os.environ", {}, clear=True):
            with self.assertRaisesRegex(ConfigurationError, "JIRA_PROJECT_KEYS"):
                Config.from_environment()

    def test_jira_search_follows_cursor_without_last_page_flag(self):
        config = Config(
            site_url="https://example.atlassian.net",
            atlassian_email="manager@example.com",
            atlassian_api_token="unused",
            jira_project_keys=("OPS",),
            confluence_space_keys=("TEAM",),
            recipients=("stakeholders@example.com",),
            msal_client_id="unused",
            msal_tenant_id="organizations",
            timezone_name="Europe/Warsaw",
        )
        with patch("weekly_status_report._request_json") as request:
            request.side_effect = [
                {"issues": [{"key": "OPS-1"}], "nextPageToken": "next"},
                {"issues": [{"key": "OPS-2"}], "isLast": True},
            ]

            issues = fetch_jira_issues(config, self.start)

        self.assertEqual([issue["key"] for issue in issues], ["OPS-1", "OPS-2"])
        self.assertEqual(request.call_count, 2)


class ReportTests(unittest.TestCase):
    def test_report_summarizes_updates_blockers_and_risks(self):
        config = Config(
            site_url="https://example.atlassian.net",
            atlassian_email="manager@example.com",
            atlassian_api_token="unused",
            jira_project_keys=("OPS",),
            confluence_space_keys=("TEAM",),
            recipients=("stakeholders@example.com",),
            msal_client_id="unused",
            msal_tenant_id="organizations",
            timezone_name="Europe/Warsaw",
        )
        start = datetime(2026, 12, 3, 15, 0, tzinfo=ZoneInfo("Europe/Warsaw"))
        end = datetime(2026, 12, 10, 15, 0, tzinfo=ZoneInfo("Europe/Warsaw"))
        issues = [
            {
                "key": "OPS-1",
                "fields": {
                    "summary": "Finish delivery",
                    "status": {
                        "name": "Done",
                        "statusCategory": {"key": "done"},
                    },
                    "created": "2026-12-04T10:00:00+01:00",
                    "updated": "2026-12-05T10:00:00+01:00",
                    "resolutiondate": "2026-12-05T10:00:00+01:00",
                    "assignee": {"displayName": "Alex"},
                },
            },
            {
                "key": "OPS-2",
                "fields": {
                    "summary": "Resolve deployment blocker",
                    "status": {
                        "name": "Blocked",
                        "statusCategory": {"key": "indeterminate"},
                    },
                    "created": "2026-12-04T10:00:00+01:00",
                    "updated": "2026-12-06T10:00:00+01:00",
                    "duedate": "2026-12-08",
                    "labels": ["blocked"],
                },
            },
        ]

        pages = [
            {
                "id": "123",
                "title": "Deployment notes",
                "version": {"when": "2026-12-09T10:00:00+01:00"},
                "_links": {"webui": "/wiki/spaces/TEAM/pages/123"},
            },
            {
                "id": "124",
                "title": "Old notes",
                "version": {"when": "2026-12-02T10:00:00+01:00"},
                "_links": {"webui": "/wiki/spaces/TEAM/pages/124"},
            },
        ]
        report = render_report(config, issues, pages, start, end)

        self.assertIn("Issues completed: 1", report)
        self.assertIn("Open blockers: 1", report)
        self.assertIn("Overdue open issues: 1", report)
        self.assertIn("Confluence pages updated: 1", report)
        self.assertIn("OPS-1", report)
        self.assertIn("OPS-2", report)
        self.assertIn("Deployment notes", report)
        self.assertNotIn("Old notes", report)


if __name__ == "__main__":
    unittest.main()
