# Create Per-Release Automation Execution Report

Create a Markdown report for the selected active Jira release, using the
configured projects, field mappings, and the viewer's Jira permissions.

## Input format

Normalize Jira data to this JSON structure before calculating the report:

```json
{
  "release": {
    "name": "Release name",
    "fixVersion": "Fix Version name or ID"
  },
  "lastSuccessfulRefresh": "ISO 8601 timestamp",
  "testCases": [
    {
      "testCaseId": "Stable Test Case ID",
      "project": "Project key",
      "team": "Team name",
      "fixVersion": "Fix Version name or ID",
      "sprint": "Current/latest sprint name or null",
      "automationStatus": "Automated | Not automated | Not a candidate for automation",
      "dueDate": "YYYY-MM-DD or null",
      "criticality": "Configured criticality value",
      "executions": [
        {
          "testCaseId": "Stable Test Case ID",
          "resultSource": "CI/CD or Manual",
          "outcome": "Pass | Fail | Blocked | Not Run | Flaky",
          "runTimestamp": "ISO 8601 timestamp",
          "runLink": "URL or null"
        }
      ]
    }
  ]
}
```

Use the confirmed Jira field mappings and allowed values. Treat absent or
unrecognized values as data issues; do not infer them.

## Processing steps

1. Include only test cases for the selected active Fix Version and projects
   the viewer can access. Do not mix releases.
2. Deduplicate case-level metrics by Test Case ID. Use current/latest sprint
   membership once per test case and group missing sprint membership as
   “No sprint.” Keep execution records distinct for history.
3. Calculate automation-eligible coverage as
   `Automated / (Automated + Not automated)`. Exclude
   `Not a candidate for automation` from this denominator. Show the 99%
   coverage target.
4. Show the all-test ratio separately as `Automated / all in-scope test cases`;
   include automation candidates in its denominator and do not apply the 99%
   target to this ratio.
5. Calculate CI pass rate as `Pass / (Pass + Fail + Flaky)`. Exclude manual
   runs, `Blocked`, and `Not Run`; report Flaky separately. Show
   “Target not configured” until an approved pass-rate target exists.
6. Calculate execution pace using unique automation-eligible cases. Planned
   cases have a due date on or before today in `Europe/Warsaw`; executed cases
   have at least one CI/CD `Pass`, `Fail`, or `Flaky` result. Calculate percent
   behind as `max(0, planned - executed) / planned * 100`. Show “No tests due
   yet” if planned is zero; otherwise label pace on track at 10% or less,
   at risk above 10% through 20%, and off track above 20%.
7. For each test case's current status and each critical test case's gate
   result, select the latest CI/CD execution using the approved timestamp
   tie-break rule. A critical case blocks the gate if its latest result is
   `Fail`, `Flaky`, `Blocked`, or `Not Run`; no CI/CD execution also blocks.
   The gate is “Blocked” if any critical case blocks it; otherwise show
   “No critical blockers.”
8. Use only CI/CD executions for automation KPIs. Present manual results
   separately. Apply `Europe/Warsaw` to due-date boundaries and displayed
   timestamps.

## Output format

Use these Markdown sections in order:

1. `Release` — release name, Fix Version, and last successful refresh time.
2. `Summary` — separate values for eligible coverage, all-test ratio, CI pass
   rate, Flaky count/rate, execution pace (planned, executed, percent behind
   and band), and critical gate.
3. `Team comparison` — one row per team/project with the same applicable
   release metrics.
4. `Test case execution` — one row per test case with Test Case ID, team,
   sprint, automation status, due date, latest CI/CD outcome and timestamp,
   and run link when available.
5. `Manual results` — manual execution outcomes and counts, separate from
   automation metrics.
6. `Trends` — release-to-date and selectable 30-day execution history; repeated
   runs contribute to history but not unique-case counts.
7. `Data quality` — missing/unrecognized values or incomplete query results.

## Constraints

- Never count repeated executions as separate test cases or use manual runs in
  automation KPIs.
- Do not infer missing outcomes, result sources, criticality, automation
  status, or sprint membership. Do not treat failed or incomplete Jira queries
  as successful results.
- Keep coverage, pass rate, pace, and critical gate distinct. A clean critical
  gate does not mean the release is “Ready” or “On Track.”
- Show explicit loading, empty, stale-data, and error states when reporting
  through the dashboard.
- Do not include PHI, person-level performance data, or individual rankings.
  Do not write to Jira, trigger CI/CD actions, or send alerts; reporting is
  dashboard-only.
- For a combined testing report, follow
  `create-combined-testing-report.agent.md` for the report structure and
  preserve these metric and data-quality rules.
