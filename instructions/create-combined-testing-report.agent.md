# Create Combined Testing Report

Create one Markdown report that combines weekly testing status with the
per-release Jira automation metrics.

The combined instruction takes precedence over the standalone status and
automation report formats. Do not follow a standalone instruction as a
separate output.

## Required input

- Require either a read-only Jira query with confirmed project permissions and
  query completeness, or normalized Jira data in the schema defined by
  `create-automation-report.agent.md`.
- A release name alone is not enough to calculate release metrics. If only a
  name is provided, report that the data is missing and do not estimate results.
- Verify that the Fix Version is active and that the data is limited to that
  release and projects the viewer may access. If either cannot be verified,
  label the scope unverified and do not present the metrics as complete.
- Require the reporting period for status claims. If it is not supplied, say
  `Reporting period: Not provided`; do not imply that work happened this week.
- Treat the source data as complete only when the query's success and
  completeness are confirmed. If it is incomplete, label any computed values
  `Partial` and identify the missing scope; do not present them as release totals.
- Do not invent releases, test cases, outcomes, timestamps, project access,
  criticality, or targets.
- Record the source, retrieval/refresh time, reporting period, active-release
  verification, project-access scope, and query completeness in `Data quality`.
- Use `Stale` only when an approved freshness threshold is supplied and
  exceeded. Otherwise report the refresh age and `Staleness threshold: Not
  configured`.
- If data or Jira access is unavailable, use explicit `Not available`,
  `Not provided`, or `Error — ...` states in every affected section. Do not
  claim that Jira access failed unless an actual access/query error occurred.
- Distinguish a confirmed empty result from a failed, incomplete, or unavailable
  query. Never report an empty result as zero unless query completeness is
  confirmed.

## Output format

Use these Markdown sections in this order:

1. `Accomplishments` — verified outcomes within the stated reporting period;
   use bullets only. If none are confirmed, say so.
2. `Blockers` — verified testing blockers and data-quality/access limitations;
   use bullets only. Do not describe missing data as a Jira outage unless
   confirmed.
3. `Next Week` — only plans explicitly supplied or confirmed by an owner; use
   bullets only. Include owners and target dates when supplied. If no plans
   were provided, say `No verified plans provided`; do not turn suggested
   follow-up actions into commitments.
4. `Release` — release name, Fix Version, and last successful refresh time.
5. `Summary` — eligible coverage and target, all-test ratio, CI pass rate and
   target, Flaky count/rate, Blocked and Not Run CI counts, execution pace
   (planned, executed, percent behind, band), and critical gate.
6. `Team comparison` — one row per team/project, applying the same case-level
   and execution-level metric definitions to that team/project subset.
7. `Test case execution` — one row per test case with Test Case ID, team,
   sprint, automation status, due date, latest CI/CD outcome and timestamp,
   and run link when available.
8. `Manual results` — manual execution outcomes and counts, separate from
   automation KPIs.
9. `Trends` — release-to-date and selectable 30-day execution history.
10. `Data quality` — missing or unrecognized fields, incomplete queries,
    stale data, loading state, and errors.

## Metrics

- Use the confirmed field mappings and allowed values in
  `create-automation-report.agent.md`; treat missing or unrecognized values as
  data-quality issues, not as inferred values.
- Deduplicate all case-level metrics by stable Test Case ID. Keep execution
  records distinct for run counts and trends. If a Test Case ID has conflicting
  case-level values, flag the conflict and do not silently select one.
- Eligible coverage = unique `Automated` cases / (unique `Automated` + unique
  `Not automated` cases). Exclude `Not a candidate for automation`. Show the
  99% target only against eligible coverage.
- All-test ratio = unique `Automated` cases / all unique in-scope test cases,
  including `Not a candidate for automation`; do not apply the 99% target.
- CI pass rate = CI/CD `Pass` runs / (CI/CD `Pass` + `Fail` + `Flaky` runs).
  Exclude manual runs, `Blocked`, and `Not Run`. Flaky rate uses this same
  denominator: CI/CD `Flaky` runs / (CI/CD `Pass` + `Fail` + `Flaky` runs).
  Report Flaky count and rate, and report CI/CD `Blocked` and `Not Run` counts
  separately. Show `Target not configured` for pass rate unless an approved
  target is supplied.
- If a ratio denominator is zero or unknown, show `Not applicable` or
  `Not available`, respectively; never substitute 0%.
- Execution pace uses unique automation-eligible cases. `Planned` is the count
  with a due date on or before today in `Europe/Warsaw`. `Executed` is the
  count with at least one CI/CD `Pass`, `Fail`, or `Flaky` result. Percent
  behind = `max(0, planned - executed) / planned * 100`. If planned is zero,
  show `No tests due yet`. Otherwise label on track at 10% or less, at risk
  above 10% through 20%, and off track above 20%. Do not count manual,
  `Blocked`, or `Not Run` results as executed.
- For latest CI/CD status and the critical gate, use the approved timestamp
  tie-break rule. If timestamps are tied and no approved tie-break rule is
  available, mark the latest result and affected gate `Not available`; do not
  choose arbitrarily. Apply `Europe/Warsaw` to displayed timestamps and due
  date boundaries.
- Confirm the configured criticality value(s) before identifying critical
  cases. A critical case blocks the gate when its latest CI/CD result is
  `Fail`, `Flaky`, `Blocked`, or `Not Run`, or it has no CI/CD run. If
  criticality mapping, query completeness, or latest result is unknown, report
  the gate as `Not available` rather than `No critical blockers`. Otherwise
  report `Blocked` if any critical case blocks, and `No critical blockers` if
  none do.
- For trends, use distinct execution records in the stated release-to-date or
  30-day window; repeated runs count as runs, not unique test cases. State the
  30-day window boundaries and timezone.
- Never label a release `Ready` or `On Track` based only on a clean critical
  gate. Keep coverage, pass rate, pace, and critical gate distinct.

## Constraints

- Use bullet points for the three status sections.
- The standalone status report limit of 20 lines does not apply to the combined
  report.
- Keep every metric and status claim traceable to the supplied or normalized
  data. Mark derived, partial, unavailable, and unverified values explicitly.
- Do not expose person-level performance data or PHI.
- Do not write to Jira or trigger CI/CD actions.
