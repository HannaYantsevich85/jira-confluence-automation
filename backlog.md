# VHI Healthcare Automation Metrics Dashboard — Implementation Backlog

This backlog translates [project_spec.md](./project_spec.md) into actionable
work. Prioritize accurate metrics and the critical release gate. Work through
the phases in order, allowing independent tasks to overlap where practical.
Do not treat unresolved tenant or compliance details as assumptions; record
them as decisions and resolve the rollout blockers before production.

## Batch Processing Approach

Use **Approach 1** (single request) for small, bounded batches of roughly 3–5
items; **Approach 2** (iterative rereading) for moderate batches of roughly
10–15 items where consistency matters more than token cost; and **Approach 3**
(script automation) for large, repeated, or data-heavy operations that need
consistent, verifiable results.

## Setup

- [ ] (#49) Module 14 MCP GitHub integration: https://github.com/HannaYantsevich85/jira-confluence-automation/issues/49
- [ ] (#1) Select and configure a Forge CLI-supported Node.js runtime (Node 24 or a
  supported 26.x release); verify the CLI, build, and test commands run locally.
- [ ] (#15) Obtain access to the Jira developer space and a test/development Jira
  site; identify the authorized Jira app administrator needed for installation
  and deployment.
- [ ] (#14) Scaffold the Forge app with the current `dashboards:widget` module and
  establish the repository's build, lint, and test commands.
- [ ] (#13) Confirm the four Jira project keys and the active Fix Versions to include;
  record the Fix Version names/IDs and how releases shared across projects are
  matched. **(Approach 1)**
- [ ] (#12) Confirm the test-case and execution issue types and the stable Test Case
  ID field used to link execution records to test cases. **(Approach 1)**
- [ ] (#20) Inventory and confirm Jira field IDs/names and value mappings for
  `automation_status`, due date, execution outcome, result source, run
  timestamp, run link, sprint, criticality, test level, component, and
  automation framework. **(Approach 2)**
- [ ] (#11) Confirm the exact criticality values that represent the highest-risk
  `Critical` tier; document the provisional mapping until approved.
- [ ] (#2) Confirm how to select a latest CI/CD run when timestamps tie, and confirm
  that current/latest sprint membership is available for each test case.
- [ ] (#3) Confirm dashboard sharing groups and intended test-issue drill-down
  behavior without broadening Jira project access.
- [ ] (#4) Obtain project security/compliance review and confirm permitted data
  retention before production rollout; explicitly prohibit PHI and
  person-level performance reporting.
- [ ] (#5) Keep the pass-rate target unset unless stakeholders approve a value;
  record that it is informational and must display “Target not configured.”
- [ ] (#6) Inventory execution-duration data consistency. Do not include duration
  metrics in the initial release; if the data is consistent and the metric is
  approved, create a separately scoped follow-up.

## Core Features

- [ ] Define typed internal models for test cases and execution records,
  including stable Test Case ID, team/project, Fix Version, sprint, status,
  execution source/outcome, timestamp, and run link.
- [ ] Normalize Jira values and handle missing or unexpected fields explicitly;
  do not infer missing outcomes, sources, criticality, or automation status.
  **(Approach 3)**
- [ ] Implement release, project/team, and sprint filtering, with configurable
  mappings rather than tenant-specific IDs hardcoded in source. **(Approach 3)**
- [ ] Group cases without a sprint under “No sprint”; count a test case once
  using its current/latest sprint membership, not once per historical sprint.
  **(Approach 3)**
- [ ] Deduplicate all case-level calculations by Test Case ID while preserving
  separate execution records for run history and trends. **(Approach 3)**
- [ ] **Implement automation coverage and all-test ratio calculations**

  **Acceptance criteria**
  - Implement a pure `calculateCoverage(testCases)` function in
    `jira-automation-dashboard/src/metrics/coverage.js` for an array of case
    objects with `testCaseId` and `automationStatus` fields. Missing or invalid
    field values must be handled as specified below.
  - Deduplicate by `testCaseId` before counting. Repeated IDs with the same
    status count once; conflicting statuses for an ID are surfaced as a data
    issue and are not counted as automated or as eligible.
  - Calculate eligible coverage as
    `Automated / (Automated + Not automated)`. Exclude
    `Not a candidate for automation` and cases with missing or unrecognized
    status from this denominator.
  - Calculate the all-test ratio as `Automated / all unique in-scope cases`;
    include `Not a candidate for automation` and cases with missing or
    unrecognized status in this denominator, but never infer that they are
    automated.
  - Return `eligible` with `automated`, `notAutomated`, `denominator`, `ratio`,
    and `meetsTarget`; return `allTests` with `automated`, `denominator`, and
    `ratio`. Ratios are numeric values from 0 to 1, or `null` when the
    denominator is zero. `meetsTarget` compares eligible coverage against 0.99
    and is `null` when its denominator is zero.
  - Return `dataIssues` for missing IDs, missing/unrecognized statuses, and
    conflicting duplicate statuses. Cases without a usable ID are excluded
    from both denominators.
  - Add focused Node.js unit tests covering all three known statuses, repeated
    IDs, conflicting duplicates, invalid/missing values, zero denominators,
    and values below, at, and above the 99% target.
  - Keep the function independent of Forge, Jira queries, UI formatting, and
    tenant-specific field IDs; run the repository test command successfully.
- [ ] Implement CI-only pass rate as `Pass / (Pass + Fail + Flaky)`; exclude
  manual runs, Blocked, and Not Run, report Flaky separately, and show
  “Target not configured” until an approved target exists. **(Approach 3)**
- [ ] Implement execution pace using unique eligible cases: planned cases have
  a due date on or before today in `Europe/Warsaw`; executed cases have at
  least one CI/CD Pass, Fail, or Flaky result. **(Approach 3)**
- [ ] Calculate pace as
  `max(0, planned - executed) / planned * 100`; show “No tests due yet” when
  planned is zero, and apply the specified on-track (≤10%), at-risk (>10% and
  ≤20%), and off-track (>20%) bands. **(Approach 3)**
- [ ] Implement the critical release gate with this instruction: **(Approach 3)**
  - **Input format:** For each test case, use its stable Test Case ID,
    criticality, and CI/CD execution records. Each execution record must provide
    its outcome and run timestamp; use the approved tie-break rule when run
    timestamps are equal.
  - **Processing steps:** Select the latest CI/CD execution for each critical
    test case. Mark the case as a blocker when that execution is `Fail`,
    `Flaky`, `Blocked`, or `Not Run`, or when the case has no CI/CD execution.
    Ignore earlier executions when determining the current gate result, while
    retaining them for trends. Then aggregate the critical cases: the gate is
    blocked if at least one case is a blocker.
  - **Output format:** Display exactly “Blocked” when one or more critical
    cases are blockers; otherwise display “No critical blockers.”
  - **Constraints:** Do not treat non-critical cases or manual executions as
    gate inputs. Do not infer missing outcomes, execution sources, or
    criticality. Do not label a release “Ready” or “On Track” based only on
    this gate; keep coverage, pass rate, and execution pace as separate
    metrics.
- [ ] Keep coverage, pass rate, and execution pace visible as separate metrics,
  independent of the critical gate result.
- [ ] Create the per-release automation execution report using this
  instruction. **(Approach 3)**
  - **Input format:** Normalize Jira data to a JSON object with one selected
    release and a `testCases` array. Each test case must include its stable
    Test Case ID, project/team, active Fix Version, current/latest sprint,
    `automation_status`, due date, and criticality; its `executions` array
    must contain the Test Case ID link, result source, outcome, run timestamp
    (ISO 8601), and run link for each record. Treat Jira field values as
    untrusted input and use the confirmed field mappings and allowed values.
  - **Processing steps:** Include only test cases matching the selected active
    release Fix Version and the viewer's Jira project permissions. Deduplicate
    case-level counts by Test Case ID; retain individual execution records for
    run history. Calculate eligible coverage, the all-test ratio, CI pass rate,
    execution pace, and critical gate using the definitions above. Use only
    CI/CD runs for automation KPIs; keep manual results separate. For
    per-case current status and the critical gate, use the latest CI/CD
    execution, applying the approved timestamp tie-break rule; do not let an
    earlier run override it. Group cases by their current/latest sprint and
    include a “No sprint” group. Surface missing or unrecognized values as data
    issues rather than inferring a status. Respect `Europe/Warsaw` for due-date
    boundaries and displayed timestamps.
  - **Output format:** Present a report for the selected release with its name
    and Fix Version, last successful refresh time, and separate summary
    measures for eligible automation coverage, all-test ratio, CI pass rate,
    execution pace, and critical gate. Include a release/team comparison and
    a test-case detail table with Test Case ID, team/project, sprint,
    automation status, due date, latest CI/CD outcome and timestamp, and run
    link when available. Show manual results separately, and retain run-level
    history for the release-to-date and selectable 30-day trends. Display
    “Target not configured” for pass rate until a target is approved; display
    “No tests due yet” when planned cases are zero. Provide explicit loading,
    empty, stale-data, and error states.
  - **Constraints:** Do not combine data across different Fix Versions or
    projects the viewer cannot access. Do not count repeated runs as separate
    test cases, or manual runs toward automation KPIs. Do not infer missing
    outcomes, sources, criticality, automation status, or sprint membership;
    do not report failed or incomplete Jira queries as successful results.
    Keep the critical gate distinct from the other metrics; do not claim a
    release is “Ready” or “On Track” based only on the report or gate. Do not
    include PHI, person-level performance data, individual rankings, Jira
    writes, or CI/CD actions; this report is dashboard-only.
- [ ] Build KPI cards for coverage, CI pass rate, execution pace, and critical
  gate; place the release/team comparison table and trends after the KPI cards.
- [ ] Add release, project/team, and sprint selectors plus breakdowns by test
  level, criticality, component, and automation framework. **(Approach 3)**
- [ ] Add release-to-date trends and a selectable 30-day view using execution
  history; ensure repeated runs contribute to history but do not inflate case
  counts. **(Approach 3)**
- [ ] Present manual execution results, if included, separately from
  automation KPIs; never let them change coverage, pass rate, or pace.
  **(Approach 3)**
- [ ] Provide clear loading, empty, stale-data, and error states without
  presenting failed or incomplete Jira queries as successful metric results.

## Integration

- [ ] Implement a read-only Forge resolver that retrieves test cases and
  execution records from the configured Jira projects and calculates the
  dashboard data. **(Approach 3)**
- [ ] Use Forge Jira authorization and the minimum read-only permissions
  required; ensure each request respects the viewing user's project access.
- [ ] Query only configured projects and selected active Fix Versions; handle
  Jira pagination and expected API limits for approximately 1,000 test cases
  plus execution history. **(Approach 3)**
- [ ] Connect the resolver to the Forge dashboard widget and pass selected
  filters through to the resolver without permitting Jira writes or CI/CD
  actions.
- [ ] Convert due-date comparisons and displayed timestamps using
  `Europe/Warsaw`, including correct local-day boundaries.
- [ ] Configure daily Jira data refresh and expose the last successful refresh
  time; ensure refresh failures are visible and do not silently serve
  success-shaped results. **(Approach 3)**
- [ ] Preserve access to execution timestamps and run links for trend display
  and critical-gate diagnosis, subject to Jira permissions.
- [ ] Validate that trend queries and retention support release-to-date and
  30-day views; do not persist PHI or person-level performance data.
  **(Approach 3)**
- [ ] Install the app on the development Jira site with an authorized admin and
  validate configuration against the confirmed project and field mappings.

## Testing

- [ ] Add unit tests for coverage and all-test ratio, including excluded
  automation candidates, zero denominators, and repeated Test Case IDs.
  **(Approach 3)**
- [ ] Add unit tests for pass-rate numerator/denominator, Flaky reporting,
  manual-run exclusion, and exclusion of Blocked and Not Run. **(Approach 3)**
- [ ] Add execution-pace tests for unique cases, missing outcomes, manual runs,
  zero planned cases, percentage boundaries at 10% and 20%, and
  `Europe/Warsaw` date boundaries including daylight-saving changes.
  **(Approach 3)**
- [ ] Add critical-gate tests for each blocking outcome, no CI run, a passing
  latest run after an earlier failure, and a failing latest run after an
  earlier pass. **(Approach 3)**
- [ ] Add filtering and aggregation tests for all four projects, shared Fix
  Versions, team/release comparisons, “No sprint,” and historical sprint
  deduplication. **(Approach 3)**
- [ ] Test unknown or missing field values and ensure they are surfaced rather
  than silently counted as passing, automated, or non-critical. **(Approach 3)**
- [ ] Run resolver integration tests on the development Jira site with
  representative non-PHI data and verify project permission boundaries.
  **(Approach 3)**
- [ ] Verify the daily refresh behavior, last-refresh display, refresh failure
  handling, execution links, and both trend windows against Jira history.
  **(Approach 3)**
- [ ] Validate the acceptance criteria in `project_spec.md`, including the
  required labels, target behavior, filter combinations, and prohibition on
  individual rankings. **(Approach 2)**
- [ ] Exercise the dashboard with approximately 1,000 test cases and realistic
  repeated-run history; check response time, pagination completeness, and
  useful error reporting. **(Approach 3)**
- [ ] Complete security/compliance review and confirm no patient information
  or person-level performance data appears in UI, logs, or persisted data.

## Documentation

- [ ] **Document local development setup and commands**

  **Acceptance criteria**
  - Update `jira-automation-dashboard/README.md` with a complete local setup
    guide for macOS, Linux, and Windows.
  - State the supported Node.js runtime (Node 24 or a supported 26.x release),
    the reason it is required, and a link or command for selecting/activating it.
  - Document installation, build, test, and local preview commands using only
    package scripts or tools declared by this repository.
  - Include any required Forge CLI installation/authentication steps and the
    `manifest.yml` validation or deployment command if Forge tooling is available
    locally.
  - Document environment prerequisites and expected repository working directory
    so a new developer can start from a clean checkout.
  - Add concise troubleshooting guidance for Node version mismatch, missing
    dependencies, Forge authentication failure, and local preview port conflicts.
  - Verify every documented command against the repository; commands that cannot
    be supported must be omitted or clearly marked as not yet available.
- [ ] Document required Jira configuration: projects, Fix Versions, issue
  types, Test Case ID, field mappings, allowed values, and access requirements.
- [ ] Document each metric formula, denominator, exclusions, target behavior,
  pace bands, critical-gate rules, and the difference between case counts and
  execution-run trends.
- [ ] Write a dashboard user guide for filters, breakdowns, sprint handling,
  “No sprint,” timestamps, refresh timing, and interpreting empty or stale data.
- [ ] Document development-site installation and validation, admin-required
  deployment steps, and the production rollout checklist.
- [ ] Document privacy, project-permission behavior, approved sharing groups,
  data-retention decisions, and the prohibition on PHI and individual rankings.
- [ ] Add an operations guide for checking the last refresh, diagnosing
  permission or field-mapping errors, and escalating Jira/API failures.
- [ ] Record the execution-duration metric decision; if consistency and
  approval are confirmed, document its follow-up scope separately from the
  initial release.
