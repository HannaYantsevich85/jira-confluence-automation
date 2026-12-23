# Feature Specification: Jira Automation Metrics Dashboard

## Document Status

- **Status:** Draft for review
- **Source requirements:** `project_spec.md`
- **Governed by:** `spec/constitution.md`
- **Platform:** Jira Cloud
- **Target users:** Quality Engineering Manager, team leads, and release
  stakeholders

## 1. Summary

Build a read-only Jira Cloud dashboard that provides release and team-level
automation metrics for a healthcare-quality engineering organization.

The dashboard must answer whether active releases are on track for test
automation. It must calculate automation coverage, CI execution pass rate,
execution pace, a critical test gate, and historical trends across four Jira
projects.

The dashboard must aggregate data and must not rank individuals or expose
patient or personal performance information.

## 2. Goals

1. Present automation status for all active releases in a clear dashboard.
2. Apply consistent, documented metric formulas to Jira test-case and execution
   data.
3. Deduplicate test cases and execution history so repeated runs do not inflate
   counts.
4. Respect Jira project permissions and display only data available to the
   signed-in user.
5. Refresh Jira data on dashboard load for the prototype.
6. Provide release-to-date and selectable 30-day trends.
7. Keep tenant-specific Jira identifiers configurable.

## 3. Non-Goals

- Sending alerts or notifications.
- Writing, updating, or deleting Jira issues.
- Triggering CI/CD pipelines or execution jobs.
- Ranking testers or displaying individual performance metrics.
- Storing or displaying patient information or PHI.
- Defining a pass-rate release target when no approved target exists.
- Providing execution-duration metrics in the initial release.
- Publishing the dashboard as a custom public or unauthenticated application.
- Supporting Confluence content or synchronization.
- Implementing Express, standalone React/Vite hosting, or PostgreSQL unless a
  later approved plan requires them.
- Building a configurable integration administration console.
- Providing drill-down to individual test issues or people.
- Supporting execution-duration metrics.
- Performing live Jira writes or pipeline actions.
- Implementing manual refresh or on-demand cache rebuild controls.
- Persisting historical snapshots beyond Jira's available execution history
  and the prototype's in-memory or Forge Storage cache.
- Implementing a formal API versioning scheme, external API product, or public
  integration API.
- Supporting automated deployment, migration automation, or production rollback
  tooling beyond documented Forge deployment steps.

## 4. Users and Scope

### 4.1 Users

- Quality Engineering Manager
- Four team leads
- Other release stakeholders

### 4.2 Jira and Team Scope

- Four Jira projects represent four teams.
- Each team contains approximately 10 people.
- Approximately 1,000 test cases are expected across the reporting scope.
- Metrics are grouped only by release, team/project, sprint, and approved
  test categories.
- Releases are identified by shared Jira Fix Version values across projects.

### 4.3 Exclusions

- User-level metrics and rankings
- Patient or sensitive healthcare data
- Manual Jira or CI/CD write operations

## 5. Functional Requirements

### FR-1: Jira Data Integration

The system must read test cases and execution records from Jira using
read-only APIs.

The integration must obtain:

- Team/project
- Active release Fix Version
- Jira test issue type
- Test-case ID
- Due date
- Automation status
- Sprint
- Execution outcome
- Execution source
- Execution timestamp
- Execution run link
- Test level
- Criticality
- Component
- Automation framework

Project keys, Fix Version names or IDs, issue types, field mappings, and
configuration values must not be hardcoded into application source.

For the prototype:

- Jira project keys and field mappings must be supplied through Forge app
  configuration or a configuration file.
- The implementation will support no more than the four configured projects.
- Test cases and execution records must use one stable Test Case ID field.
- Execution records must contain an explicit source and timestamp field.
- Unknown or missing source values are not counted as CI/CD.
- Jira REST option values must be matched by a case-insensitive configured
  mapping and must not be assumed to be display labels.
- No Confluence calls or synchronization are implemented.

### FR-2: Filters and Views

The dashboard must allow users to filter by:

- Active Fix Version or release
- Project/team
- Sprint
- Test level
- Criticality
- Component
- Automation framework

Cases without a sprint must appear as `No sprint`.

Each test case must be counted once for the user's current/latest sprint
membership. Historical sprint views must not double-count a test case.

For the prototype:

- “Latest sprint” means the sprint with the highest Jira sprint ID among
  currently assigned active or closed sprint memberships.
- If a case has multiple active memberships, it is displayed once under each
  matching sprint filter rather than counted twice within the selected view.
- Historical sprint filters use the current/latest assignment snapshot only.
- Full historical sprint membership reconstruction is out of scope.
- A case with no sprint is assigned to `No sprint`.

### FR-3: KPI Summary

The dashboard must show:

1. Automation coverage
2. CI pass rate
3. Execution pace
4. Critical release gate status

These metrics must remain individually visible. The critical gate label must
not imply that coverage, pass rate, or pace targets are also met.

### FR-4: Automation Coverage

The system must calculate and display:

- **Automation-eligible coverage**
- **All-test ratio**

Automation-eligible coverage:

```text
Automated cases /
(Automated cases + Not automated cases)
```

Rules:

- `Automated` is an automated case.
- `Not automated` is a non-automated eligible case.
- `Not a candidate for automation` is excluded from the eligible denominator.
- Apply a 99% target only to automation-eligible coverage.
- Do not apply the 99% target to the all-test ratio.
- The all-test ratio is:

```text
Automated cases / all in-scope test cases
```

The all-test ratio must include `Not a candidate for automation` cases and be
clearly labeled as separate from the 99% target.

### FR-5: CI Pass Rate and Flakiness

Only CI/CD execution records are eligible for pass-rate and automation health
calculations.

The CI pass-rate formula is:

```text
Pass CI runs /
(Pass CI runs + Fail CI runs + Flaky CI runs)
```

Rules:

- `Flaky` is non-passing and must also be reported as a separate count or rate.
- `Blocked` and `Not Run` are shown separately and excluded from the pass-rate
  denominator.
- Manual executions must not affect pass rate.
- Manual executions may be displayed in a separate view or label.
- No pass-rate target is to be invented.
- If no pass-rate target is configured, display `Target not configured`.

### FR-6: Execution Pace

Execution pace must use unique, automation-eligible test cases.

Planned-to-date:

- Unique automation-eligible test cases with a due date on or before the
  current date in `Europe/Warsaw`.

Executed-to-date:

- Unique automation-eligible test cases with at least one CI/CD execution whose
  outcome is `Pass`, `Fail`, or `Flaky`.

Percent behind:

```text
max(0, planned-to-date - executed-to-date) /
planned-to-date * 100
```

Pace bands:

- **On track:** at most 10% behind
- **At risk:** more than 10% and at most 20% behind
- **Off track:** more than 20% behind

If no test cases are planned to date, display `No tests due yet` rather than a
percentage or misleading pace status.

Manual executions, `Blocked`, `Not Run`, and missing outcomes do not count as
executed automation cases.

### FR-7: Critical Release Gate

The critical release gate must:

- Use the highest-risk criticality tier, provisionally named `Critical`.
- Determine a critical case's state from its latest CI/CD execution only.
- Preserve earlier executions for trend history.
- Block the gate if the latest CI/CD result is `Fail`, `Flaky`, `Blocked`, or
  `Not Run`.
- Block the gate if a critical case has no CI/CD execution.
- Display `Blocked` when any critical case violates the gate.
- Display `No critical blockers` when no critical case violates the gate.

The system must not label a release `Ready` or `On Track` solely because the
critical gate is clear.

For the prototype:

- The configured criticality value is matched case-insensitively.
- The default configured criticality value is `Critical`.
- Missing or unknown criticality values do not block the gate.
- If the criticality mapping is missing or invalid, the dashboard displays
  `Configuration required` instead of calculating the gate.
- Equal execution timestamps use Jira issue ID ascending as the tie-breaker:
  the lower issue ID is superseded by the higher issue ID.
- Missing execution timestamps are excluded from latest-run selection and
  surface a data-quality warning.
- The latest CI/CD run is selected from all available Jira execution history,
  regardless of the 30-day or release-to-date display window.

### FR-8: Trends and Refresh

The dashboard must provide:

- Release-to-date trends
- A selectable 30-day trend window
- CI execution history from separate execution records

The initial prototype refreshes Jira data on dashboard load. A scheduled
once-daily production refresh is out of scope.

The product must not silently display stale data: when the latest refresh
fails or is incomplete, it must present a visible refresh status or timestamp.

Trend retention is unconfirmed. Before production, confirm the approved
retention period and whether Jira history supports each requested trend window.

For the prototype:

- Jira is the authoritative source of truth.
- Data may be cached in Forge Storage or queried on dashboard load.
- There is no production-grade scheduled cache rebuild.
- Refresh occurs on dashboard load and may be bounded by Jira query limits.
- A stale or failed refresh is displayed with the last successful refresh
  timestamp and `Data may be stale`.
- Manual refresh controls are out of scope.
- Partial refreshes are not committed as a complete cache snapshot.
- Trend history is limited to execution records currently available from Jira
  and to the available 30-day window.
- Release-to-date starts at the first configured release start date; if no
  start date is available, it is out of scope and the UI does not calculate
  release-to-date trends.

### FR-9: Comparison Table

After KPI cards, show an overall release/team comparison table and trends.

The table must support the selected release and project/team scope and must
summarize:

- Automation coverage
- All-test ratio
- CI pass rate
- Execution pace
- Critical gate status

The table must not include individual user performance.

## 6. Jira Data Model

### Test Case Entity

Required fields or mappings:

- Stable Test Case ID
- Team/project
- Release/Fix Version
- Test issue type
- Automation status
- Due date
- Sprint
- Test level
- Criticality
- Component
- Automation framework

### Execution Entity

Execution records must be separate Jira issue or record entries linked to a test
case through the stable Test Case ID.

Required fields or mappings:

- Linked Test Case ID
- Outcome
- Source/result origin
- Timestamp
- Run link

Known outcomes:

- `Pass`
- `Fail`
- `Blocked`
- `Not Run`
- `Flaky`

Repeated CI runs must not change the test-case count, and they must not inflate
coverage or execution-pace totals.

For the prototype:

- Test Case ID must be unique within the four-project scope.
- If duplicate IDs are found across projects, deduplicate by project key plus
  Test Case ID and surface a configuration warning.
- Release membership is the current Jira Fix Version assignment.
- A test case reassigned to another release remains in the release's current
  membership only and does not inherit earlier release history.
- Execution records remain linked to the Test Case ID; reassignment of the test
  case does not change the run link.
- Historical release reconstruction is out of scope.

## 7. Data and Metric Rules

### Deduplication

- Deduplicate coverage and pace using stable Test Case ID.
- Count a test case once within a selected sprint scope.
- Treat execution records as historical run entries.
- Use latest-run timestamps to determine the critical gate.
- If timestamps tie, use a deterministic documented order before release.

Prototype decisions:

- Pass rate is calculated from every CI/CD run record within the selected
  time scope, because the source specification defines pass rate as a run
  formula.
- Repeated CI runs therefore contribute to pass-rate numerator and denominator.
- Daily pass-rate trends recalculate the runs recorded within the selected
  day.
- `Blocked` and `Not Run` are excluded from pass-rate and flaky denominators.
- The exact pass-rate denominator is `Pass + Fail + Flaky`.
- A pass-rate result is `Not enough data` when the denominator is zero.

Coverage:

- Exactly 99.0% meets the 99% target.
- Display coverage rounded to one decimal place.
- Use unrounded values for target comparison.
- A coverage target result is `Met`, `Not met`, or `No eligible cases`.

Pace:

- Compare exact unrounded values with 10% and 20%.
- Display percent behind rounded to one decimal place.
- 10% and 20% are inclusive upper bounds for `On track` and `At risk`.
- If executed exceeds planned, percent behind is 0% and status is `On track`.
- If planned is zero, display `No tests due yet`.

### Time Zone

- Use `Europe/Warsaw` for due-date boundaries.
- Display timestamps in `Europe/Warsaw`.
- Store or process timestamps consistently so timezone offsets do not change
  the due-date classification.

### Invalid or Missing Data

The dashboard must handle:

- Unknown automation status
- Missing or unknown outcome
- Missing execution timestamp
- Missing Test Case ID
- Missing due date
- Missing sprint
- Missing criticality
- Unknown Jira field mappings

Missing values must not silently count as pass, executed, eligible, or clear.
Where no safe calculation is possible, display a neutral or unknown state and
record or surface a data-quality issue.

Prototype behavior:

- Unknown automation status is excluded from eligible coverage and counts as
  unknown in all-test coverage; it is not counted as not automated.
- Missing due date is excluded from planned-to-date and included in a missing
  due-date warning.
- Missing execution timestamp excludes the run from trend calculations and
  latest-run selection.
- Missing Test Case ID excludes the record and adds a data-quality warning.
- Missing sprint is assigned to `No sprint`.
- Missing criticality is excluded from the critical gate and reported as
  unknown criticality.
- Unknown outcome is excluded from pass-rate and executed-pace calculations
  and reported as unknown.
- Metric cards use `Unknown`, `No data`, or `No tests due yet` rather than
  inferred numeric values.

## 8. Security and Privacy Requirements

### Security

- Respect signed-in Jira user project permissions.
- Do not expose data from projects the user cannot access.
- Use Jira Cloud authorization and minimum read-only permissions.
- Do not write to Jira or trigger CI/CD actions.
- Never expose credentials or internal authorization details.
- Keep all tenant-specific IDs and mappings configurable.

### Privacy

- Do not collect or display PHI or patient information.
- Do not collect or display person-level test performance.
- Display only release and team/project aggregates.
- Do not include assignees or individual author information in dashboard
  results.

## 9. Technical Constraints

The initial implementation must use the current Jira Cloud
`dashboards:widget` module, not `jira:dashboardGadget`.

The system must use a read-only resolver or equivalent integration boundary to
query Jira issues and calculate dashboard metrics.

Implementation must preserve the project's constitution:

- React 18 + Vite for the frontend, if implemented as a standalone UI
- Node.js + Express for the backend
- PostgreSQL 15 for persisted dashboard data, if persistence is required
- PostgreSQL in Docker for local development

No patient or person-level data may be persisted.

Before deployment, confirm a supported Forge CLI Node.js runtime:

- Node 26.x must meet the Forge CLI-supported 26.x requirement.
- Node 24 may be used if it satisfies the CLI requirement.

Deployment and app installation require an authorized Jira app administrator
and access to the Jira developer environment.

Prototype decisions:

- Forge is the implementation architecture.
- React/Vite components may be used only through supported Forge UI APIs.
- Express and PostgreSQL are out of scope.
- Jira app authentication and signed-in user access determine data visibility.
- The Forge app declares read-only Jira scopes; exact scopes are selected from
  the Jira fields and issue types used after configuration.
- App-level Jira access is used only where it can preserve the signed-in user's
  project permissions; no project is shown without permission.
- Dashboard sharing and permission grants are Jira/Forge administrator
  configuration, not application features.
- Confluence is out of scope.
- No standalone API contract is exposed.

## 10. Accessibility and UX

- Use semantic HTML and accessible dashboard components.
- Support keyboard navigation and visible focus states.
- Use text labels alongside charts or visual status indicators.
- Do not communicate status using color alone.
- Show loading, empty, permission-denied, stale-data, and error states.
- Clearly distinguish informational metrics from release targets.

## 11. Failure and Recovery Requirements

The system must:

- Apply timeouts and bounded retries to Jira requests.
- Retry only transient failures.
- Avoid partial or incorrect dashboard updates.
- Clearly indicate stale or incomplete data.
- Handle Jira rate limiting according to API guidance.
- Never expose API credentials, internal stack traces, or raw sensitive
  payloads.
- Log integration errors without logging credentials or PHI.

Prototype decisions:

- Jira requests use a finite timeout and at most two retries for transient
  failures and HTTP 429 responses.
- One dashboard load request is used for an initial read; concurrent cache
  refresh locking is out of scope.
- Cache or query failure displays `Data may be stale` with the last successful
  refresh timestamp.
- Data is not written or committed when a required Jira query is incomplete.
- Logging is concise and must not contain issue bodies or sensitive fields.
- Jira pagination is bounded by a documented maximum of 100 issues per request
  and a total 5,000-case prototype limit.
- Performance, load, and concurrency targets are out of scope for the prototype.
- Formal API versioning and external API compatibility are out of scope.

## 12. User Scenarios

### Scenario 1: Review an Active Release

**Given** a user has permission to view the four configured Jira projects

**When** the user selects an active Fix Version

**Then** the dashboard shows only test cases and executions associated with
that release and visible projects.

### Scenario 2: Review Automation Coverage

**Given** 80 Automated and 20 Not automated cases exist

**And** 10 Not a candidate cases exist

**When** coverage is calculated

**Then** eligible coverage is 80% and all-test ratio is 72.7%.

### Scenario 3: Calculate CI Pass Rate

**Given** CI runs contain 90 Pass, 5 Fail, and 5 Flaky records

**And** 3 Blocked and 2 Not Run records exist

**When** pass rate is calculated

**Then** pass rate is 90%, flaky rate is displayed separately, and Blocked/
Not Run remain outside the pass-rate denominator.

### Scenario 4: Review Execution Pace

**Given** 100 eligible cases are planned

**And** 85 eligible cases have a qualifying CI execution

**When** pace is calculated

**Then** percent behind is 15% and the status is `At risk`.

### Scenario 5: Critical Gate Is Blocked

**Given** a critical test case has no CI run or a latest run of `Fail`,
`Flaky`, `Blocked`, or `Not Run`

**When** the critical gate is calculated

**Then** the release gate displays `Blocked`.

### Scenario 6: Critical Gate Is Clear

**Given** no critical test case has a blocking latest CI result

**When** the critical gate is calculated

**Then** the dashboard displays `No critical blockers`

**And** does not display `Ready` or `On Track` solely for the gate.

## 13. Acceptance Criteria

1. Selecting an active Fix Version returns only matching test cases and runs
   from the configured Jira projects visible to the user.
2. The dashboard displays both automation-eligible coverage and all-test ratio.
   The 99% target is applied only to eligible coverage.
3. Pass rate uses the stated Pass/Fail/Flaky formula and excludes manual,
   Blocked, and Not Run records.
4. Execution pace uses unique eligible test cases, Europe/Warsaw due-date
   boundaries, and the 10%/20% pace bands.
5. Repeated CI runs do not inflate case coverage or execution-pace counts.
6. The latest CI run determines each critical test case's gate state.
7. Critical gate blockers display `Blocked`; a clear gate displays
   `No critical blockers`.
8. Project/team, sprint, and approved category breakdowns do not
   double-count cases.
9. Dashboard-load refresh behavior and release-to-date/30-day trend views are
   available.
10. Jira permissions are respected and no PHI or individual performance ranking
    is displayed.

## 14. Open Decisions

Before implementation or rollout, confirm:

- Exact four Jira project keys
- Active Fix Version names or IDs
- Test-case issue type
- Execution issue or record type
- Stable Test Case ID field
- Jira field IDs or names for every configured mapping
- Exact criticality values
- Whether data can support execution-duration metrics
- Approved pass-rate target, if pass rate is to become a release gate
- Trend data-retention period
- Project data-retention and security/compliance obligations
- Jira dashboard sharing groups
- Whether test-level drill-down is in scope

Open decisions must be resolved in the specification or documented as
assumptions before implementation reaches production.
