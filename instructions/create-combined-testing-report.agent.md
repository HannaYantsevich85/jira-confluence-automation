# Create Combined Testing Report

Create one Markdown report that combines weekly testing status with the
per-release Jira automation metrics.

The combined instruction takes precedence over the standalone status and
automation report formats. Do not follow a standalone instruction as a
separate output.

## Required input

- Use normalized Jira test-case and execution data when it is available.
- Accept an active release name or normalized JSON data supplied by the user.
- Do not invent releases, test cases, outcomes, timestamps, project access,
  criticality, or targets.
- If Jira data is unavailable or incomplete, use explicit `Not available`,
  `Not provided`, or `Error — ...` states in every affected section.
- Report stale, loading, empty, and error states in `Data quality`.

## Output format

Use these Markdown sections in this order:

1. `Accomplishments` — verified testing accomplishments; use bullets only.
2. `Blockers` — verified testing blockers and data-access issues; use bullets
   only.
3. `Next Week` — planned testing/reporting actions with an owner or target
   when available; use bullets only.
4. `Release` — release name, Fix Version, and last successful refresh time.
5. `Summary` — eligible coverage, all-test ratio, CI pass rate, flaky
   count/rate, execution pace, and critical gate.
6. `Team comparison` — one row per team/project with applicable release
   metrics.
7. `Test case execution` — one row per test case with Test Case ID, team,
   sprint, automation status, due date, latest CI/CD outcome and timestamp,
   and run link when available.
8. `Manual results` — manual execution outcomes and counts, separate from
   automation KPIs.
9. `Trends` — release-to-date and selectable 30-day execution history.
10. `Data quality` — missing or unrecognized fields, incomplete queries,
    stale data, loading state, and errors.

## Metrics

- Deduplicate test cases by stable Test Case ID.
- Keep repeated execution records separate for history.
- Eligible coverage = Automated / (Automated + Not automated).
- All-test ratio = Automated / all in-scope test cases.
- CI pass rate = Pass / (Pass + Fail + Flaky), using CI/CD runs only.
- Exclude manual runs, Blocked, and Not Run from the CI pass-rate denominator.
- Report Flaky separately.
- Use unique automation-eligible cases for execution pace.
- Calculate pace in Europe/Warsaw; planned cases have a due date on or before
  today, while executed cases have a CI/CD Pass, Fail, or Flaky run.
- Apply the 10%/20% pace bands.
- The latest CI/CD run determines each critical test-case gate result.
- Never label the release `Ready` or `On Track` based only on a clean critical
  gate.
- Apply the 99% eligible coverage target only to eligible coverage.
- Show `Target not configured` for the pass-rate target until one is approved.

## Constraints

- Use bullet points for the three status sections.
- The standalone status report limit of 20 lines does not apply to the combined
  report.
- Keep all report values traceable to the supplied or normalized data.
- Do not expose person-level performance data or PHI.
- Do not write to Jira or trigger CI/CD actions.
