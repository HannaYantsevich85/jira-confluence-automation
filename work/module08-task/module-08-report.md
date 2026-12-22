# Module 08 Completion Report

## Tracked Files
```text
project_spec.md
```

## Spec Commit History
```text
fc0fe8f Add Module 08 project specification
```

## project_spec.md Contents
```markdown
# VHI Healthcare Automation Metrics Dashboard

## 1. Purpose

Provide the Quality Engineering Manager, team leads, and release stakeholders
with a Jira dashboard for answering: **Are the VHI healthcare project's active
releases on track from an automation perspective?**

The dashboard combines automation coverage, CI execution health, execution
pace, release gates, and trends. Metrics are aggregated by release and team;
they are not intended to rank individuals.

## 2. Users and reporting scope

- **Primary audience:** Quality Engineering Manager, four team leads, and
  release stakeholders.
- **Team scope:** Four teams, each with 10 people (40 people total). Each team
  has 3 testers, 5 developers, 1 Scrum Master, and 1 CI/CD engineer.
- **Jira mapping:** Each team is represented by a separate Jira project.
- **Release scope:** All active releases, selectable in the dashboard. Releases
  are grouped by a shared Fix Version across the projects.
- **Test-case volume:** Approximately 1,000 test cases across the reporting
  scope.
- **Jira surface:** The existing native Jira Cloud dashboard, using a modern
  Forge `dashboards:widget`.

The initial estimate of 50 people was clarified: the dashboard's reporting
scope is the four teams of 10, or 40 people.

## 3. Functional requirements

### 3.1 Dashboard views and filters

The dashboard must:

- Show KPI cards for automation coverage, CI pass rate, execution pace, and the
  critical release gate.
- Show an overall release/team comparison table and trends after the KPI cards.
- Provide release, project/team, and sprint selection or filters.
- Support breakdowns by test level, criticality, component, and automation
  framework.
- Include release-to-date trends and a selectable 30-day view.
- Use `Europe/Warsaw` for due-date boundaries and displayed timestamps.
- Be dashboard-only in the initial version; do not send alerts or notifications.

#### Data refresh frequency

Refresh Jira data once daily.

For sprint reporting, use each test case's current/latest sprint membership and
count it once. Group cases without a sprint under “No sprint.”

### 3.2 Jira data model

Jira is the source of truth. Test cases use a dedicated issue type. Execution
runs are stored as separate Jira issue/record entries and link to their test
case through a stable Test Case ID field.

The dashboard must read:

- Team/project, active release Fix Version, sprint, and test issue type.
- Due date and `automation_status`.
- Test execution outcome, source, timestamp, and run link.
- Test level, criticality, component, and automation framework.

Known automation status values:

- `Automated`
- `Not automated`
- `Not a candidate for automation`

Known execution outcomes:

- `Pass`
- `Fail`
- `Blocked`
- `Not Run`
- `Flaky`

Jira results can be updated by CI/CD or manually. A result-source field exists,
and executions have a timestamp and link. **Only CI/CD execution records count
toward automation KPIs.** Manual executions may be shown separately but must
not inflate automation coverage, pass rate, or pace.

### 3.3 Metric definitions

All case-level calculations must deduplicate by Test Case ID so repeated runs
do not inflate case counts.

#### Automation coverage

- **Automation-eligible coverage:**  
  `Automated cases / (Automated cases + Not automated cases)`
- Exclude `Not a candidate for automation` from the eligible coverage
  denominator.
- Target: **99%** of eligible cases.
- **All-test ratio:**  
  `Automated cases / all in-scope test cases`
- Show the all-test ratio separately for transparency; it includes
  `Not a candidate for automation` cases and is not the 99% target.

#### CI pass rate and flakiness

- **Pass rate:**  
  `Pass CI runs / (Pass CI runs + Fail CI runs + Flaky CI runs)`
- `Blocked` and `Not Run` are excluded from the pass-rate denominator and shown
  separately.
- `Flaky` counts as non-passing and is also reported as a separate count/rate.
- Manual runs are excluded from automation KPIs.
- The pass-rate target is **not defined yet**. Show the metric as informational
  with “Target not configured”; do not invent a threshold.

#### Execution pace

- **Planned to date:** Unique automation-eligible test cases with a Jira due
  date on or before today.
- **Executed to date:** Unique automation-eligible test cases with at least one
  CI/CD execution outcome of `Pass`, `Fail`, or `Flaky`.
- `Blocked`, `Not Run`, missing outcomes, and manual executions do not count as
  executed automation cases.
- **Percent behind:**  
  `max(0, planned to date - executed to date) / planned to date * 100`
- Pace bands:
  - **On track:** At most 10% behind plan.
  - **At risk:** More than 10% and at most 20% behind.
  - **Off track:** More than 20% behind.
- If no cases are planned to date, display “No tests due yet” rather than a
  misleading percentage or status.

### 3.4 Critical release gate

The single overall release label is based **only** on critical test gates. It
must not imply that coverage, pace, or pass-rate targets have also been met.

- Use the highest-risk `Critical` tier as the provisional hard-gate value;
  confirm the exact Jira criticality values before rollout.
- For each critical test case, the latest CI/CD run determines its current gate
  result. Earlier runs remain visible in trend history.
- A critical case blocks the gate if its latest result is `Fail`, `Flaky`,
  `Blocked`, or `Not Run`, or if it has no CI/CD run.
- Display **“Blocked”** when any critical case violates the gate; otherwise
  display **“No critical blockers.”**
- Do not label a release “Ready” or “On Track” based solely on a clean critical
  gate.

Coverage, pass rate, and execution pace remain visible as separate metrics and
must not be hidden by the overall gate label.

## 4. Trend history and retention

- Provide release-to-date trends and a selectable 30-day window.
- Use Jira's separate execution records for run history.
- The approved retention period for trend data is **not defined**. Confirm
  project data-retention and compliance requirements before deployment, and
  ensure the chosen Jira history/retention supports the requested windows.
- Persist no patient information and no person-level performance data.

## 5. Privacy, security, and access

- Do not display, collect, or store patient data or other PHI.
- Show team/release aggregates, not individual rankings or individual
  performance metrics.
- Respect each viewer's Jira project permissions; do not expose data from
  projects they cannot access.
- Use Forge's Jira authorization and the minimum read-only Jira permissions
  needed to retrieve issues and execution records.
- Do not write to Jira or trigger CI/CD actions.
- Project-specific security/compliance obligations are **not yet confirmed**;
  obtain review from the project security/compliance owner before rollout.

## 6. Technical approach

- Implement as a Forge app with the current `dashboards:widget` module for Jira
  Cloud, not the legacy `jira:dashboardGadget` module.
- Use a read-only resolver to query Jira issues and calculate the metrics.
- Keep project keys, Fix Version names, issue types, and field mappings
  configurable; do not hardcode tenant-specific IDs in source code.
- Use the test/development Jira site for validation before production
  installation.
- Forge app installation and deployment require an authorized Jira app
  administrator and access to the Jira developer space.
- Use a Forge CLI-supported Node.js runtime. The current workspace has Node
  26.0.0, below the current CLI's supported 26.x minimum; use Node 24 or upgrade
  to a supported 26.x version before building/deploying.

## 7. Acceptance criteria

1. Selecting an active Fix Version returns only matching test cases and runs
   from the four configured Jira projects.
2. The dashboard displays eligible coverage and the all-test ratio, with the
   99% target applied only to eligible cases.
3. Pass rate uses CI/CD runs only and the stated Pass/Fail/Flaky formula;
   manual, Blocked, and Not Run outcomes are not silently counted as passes.
4. Execution pace counts unique eligible test cases, respects due dates in
   `Europe/Warsaw`, and applies the 10%/20% bands correctly.
5. Repeated CI runs do not inflate case coverage or execution-pace counts.
6. The latest CI run for each critical case controls the gate; critical
   Fail/Flaky/Blocked/Not Run or no-run cases produce “Blocked.”
7. With no critical gate violations, the label is “No critical blockers,” not
   “Ready” or “On Track.”
8. Project/team, release, sprint, and approved category breakdowns are
   available; historical sprints do not double-count a case.
9. Data refreshes daily and supports release-to-date and 30-day
   trends.
10. The dashboard uses Jira permissions, displays no PHI, and provides no
    individual performance ranking.

## 8. Open decisions before production

- Confirm the exact four Jira project keys and active Fix Version names/IDs.
- Confirm test case and execution issue types and the Test Case ID field.
- Map Jira field IDs/names for outcome, result source, run timestamp, run link,
  sprint, criticality, test level, component, and automation framework.
- Confirm the exact values used by the criticality field; `Critical` is
  provisional.
- Set an approved pass-rate target if pass rate is to become a release gate.
- Confirm data-retention duration and project security/compliance requirements.
- Confirm dashboard sharing groups and any test-issue drill-down behavior.

Execution-duration metrics are deferred to a later phase unless Jira data is
confirmed to be consistent enough to support them.
```
