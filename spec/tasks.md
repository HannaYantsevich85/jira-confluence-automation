# Implementation Tasks

## Purpose

This document breaks the approved implementation plan into individual tasks.
Each task has a title, description, acceptance criteria, dependencies, and
belongs to one of the four required phases.

Dependencies:

- Backend Setup must establish configuration and resolver contracts before
  Feature Implementation.
- Frontend Setup must provide the UI shell before feature-specific rendering.
- Feature tasks should be implemented in the specified order.
- Integration and Testing depends on all feature tasks.

---

## Phase 1: Backend Setup

### T1.1: Configure the Forge dashboard module

**Description**

- Populate `manifest.yml` with the current `dashboards:widget` module.
- Register the read-only resolver and declare the minimum Jira scopes.
- Remove or prevent legacy `jira:dashboardGadget` configuration.

**Dependencies**

- None.

**Acceptance criteria**

- `forge deploy --dry-run` or the equivalent build validation succeeds.
- The manifest contains `dashboards:widget`, not `jira:dashboardGadget`.
- No write-capable Jira scope is added without an approved requirement.

### T1.2: Create external Jira configuration

**Description**

- Add configuration for the four project keys.
- Add test-case and execution issue types.
- Add field mappings for every Jira field required by the specification.
- Add automation status, outcome, source, criticality, sprint, and Fix Version
  mappings.

**Dependencies**

- T1.1.

**Acceptance criteria**

- No tenant Jira IDs or field IDs are hardcoded in implementation source.
- Configuration validation lists every missing or invalid key.
- The default criticality mapping is `Critical`.

### T1.3: Define internal domain types

**Description**

- Define test-case, execution, release, sprint, filter, KPI, trend, warning,
  and refresh types.
- Update `src/shared/types.js` or an equivalent module.

**Dependencies**

- T1.1.

**Acceptance criteria**

- Test-case and execution records have separate, documented structures.
- Internal types prevent Jira REST payloads from being passed directly into
  metric functions.
- Types or runtime validation distinguish missing values from unknown values.

### T1.4: Implement the Jira client adapter

**Description**

- Extend `src/jira/client.js`.
- Implement bounded Jira issue and project queries.
- Preserve signed-in user permissions.
- Use at most 100 issues per request and stop at the 5,000-test-case prototype
  limit.

**Dependencies**

- T1.1, T1.2, T1.3.

**Acceptance criteria**

- Adapter calls return no project data the signed-in user cannot access.
- Pagination follows Jira response metadata and has no duplicate issue fetch.
- A response above the prototype limit is marked incomplete rather than
  silently truncated as complete.

### T1.5: Implement Jira field normalization

**Description**

- Extend `src/jira/normalize.js` and `field-mappings.js`.
- Normalize automation status, source, outcome, sprint, criticality, and linked
  Test Case ID.
- Match configured option values case-insensitively.

**Dependencies**

- T1.2, T1.3, T1.4.

**Acceptance criteria**

- A known Jira REST option value is normalized to the configured internal value.
- Unknown automation status and outcome values are retained as unknown.
- Missing Test Case IDs are removed from case calculations and produce a
  warning.
- Assignee and Jira issue-body data are not copied into the dashboard model.

### T1.6: Implement resolver request and response skeleton

**Description**

- Update `src/resolvers/dashboard.js`.
- Accept release, project, sprint, test-level, criticality, component,
  framework, and trend-window inputs.
- Return refresh status, KPIs, table, trends, filters, and warnings.

**Dependencies**

- T1.3, T1.4, T1.5.

**Acceptance criteria**

- The resolver rejects unknown or malformed filter values.
- The response includes refresh timestamp/status and data-quality warnings.
- The resolver contract is usable by the frontend without a standalone HTTP
  API.

### T1.7: Implement data retrieval retries and failure behavior

**Description**

- Add finite request timeouts.
- Retry only transient failures and HTTP 429 responses, at most twice.
- Prevent partial query results from replacing a complete snapshot.

**Dependencies**

- T1.4, T1.6.

**Acceptance criteria**

- Failed required queries return `Data may be stale` or a defined error state.
- A partial response is never presented as complete.
- Logs contain neither Jira issue bodies nor credentials.

### T1.8: Decide and implement the prototype storage boundary

**Description**

- Use on-load query results as the default.
- Optionally use Forge Storage for a derived cache.
- Do not add PostgreSQL or a standalone Express service.

**Dependencies**

- T1.6, T1.7.

**Acceptance criteria**

- Jira remains the authoritative source of truth.
- Cached data cannot be committed after a partial refresh.
- The implementation contains no unapproved PostgreSQL or Express dependency.

### T1.9: Implement backend unit fixtures

**Description**

- Create mock Jira test-case, execution, sprint, and release responses.
- Cover missing fields and duplicate IDs.

**Dependencies**

- T1.4, T1.5, T1.6.

**Acceptance criteria**

- Tests run without live Jira access.
- Fixtures cover pass, fail, flaky, blocked, not-run, manual, unknown, and
  missing timestamp scenarios.

**Phase 1 milestone:** Configuration, normalized Jira data, resolver skeleton,
and failure behavior are implemented and tested.

---

## Phase 2: Frontend Setup

### T2.1: Build the dashboard shell

**Description**

- Initialize the dashboard UI in `frontend/src/App.jsx`.
- Add the main KPI, comparison, trend, filter, and warning regions.

**Dependencies**

- T1.6.

**Acceptance criteria**

- The dashboard shell renders in the Forge Jira widget.
- Placeholder regions do not contain live or misleading metric values.
- The shell is responsive within the Jira widget layout.

### T2.2: Implement dashboard navigation and state

**Description**

- Store selected release, project, sprint, test level, criticality, component,
  framework, and trend window.
- Add a clear-reset behavior for filters.

**Dependencies**

- T2.1.

**Acceptance criteria**

- Filter state updates through one predictable state model.
- Reset restores the documented default selection.
- Invalid filter values cannot be sent to the resolver.

### T2.3: Create reusable filter components

**Description**

- Add release, project, sprint, category, and trend-window controls.
- Display `No sprint` where applicable.

**Dependencies**

- T1.6, T2.1, T2.2.

**Acceptance criteria**

- Every filter supports keyboard interaction.
- Available options derive from resolver data.
- Selecting no project or release shows an explicit empty state.

### T2.4: Create KPI card components

**Description**

- Create cards for coverage, pass rate, pace, and critical gate.
- Add separate eligible-coverage and all-test-ratio labels.

**Dependencies**

- T1.6, T2.1, T2.2.

**Acceptance criteria**

- KPI components render numbers, text statuses, and loading states.
- The critical gate is visually separate from other metrics.
- Status does not rely on color alone.

### T2.5: Create comparison and trend components

**Description**

- Create a release/team comparison table.
- Create release-to-date and 30-day trend regions.

**Dependencies**

- T1.6, T2.1, T2.2.

**Acceptance criteria**

- Table columns include coverage, all-test ratio, pass rate, pace, and gate.
- Trend regions accept explicit empty, stale, and partial states.
- No individual user or assignee columns are present.

### T2.6: Implement dashboard feedback states

**Description**

- Add loading, empty, permission-denied, stale, unknown, and configuration
  error states.

**Dependencies**

- T1.6, T1.7, T2.1.

**Acceptance criteria**

- Stale data displays the last successful refresh timestamp and
  `Data may be stale`.
- Configuration errors identify missing configuration categories, not secrets.
- Permission denial does not expose inaccessible project data.

### T2.7: Apply formatting and accessibility

**Description**

- Format timestamps and due dates in Europe/Warsaw.
- Format percentages to one decimal place.
- Use semantic HTML, visible focus, text labels, and keyboard navigation.

**Dependencies**

- T2.1, T2.4.

**Acceptance criteria**

- A DST fixture is converted consistently to Europe/Warsaw.
- A 15.04% pace value renders as `15.0%`.
- All interactions are keyboard accessible and status is communicated in text.

**Phase 2 milestone:** A testable Forge dashboard shell renders filters, KPI
cards, table, trends, and all feedback states without live metrics.

---

## Phase 3: Feature Implementation

### T3.1: Implement release and project filters

**Description**

- Resolve active Fix Versions and project/team options.
- Apply signed-in permission filtering.
- Resolve current sprint membership and `No sprint`.

**Dependencies**

- T1.5, T1.6, T1.9, T2.2, T2.3.

**Acceptance criteria**

- Selecting a release returns only matching test cases and executions.
- Inaccessible projects are absent or marked denied according to Jira
  permissions.
- A test case is counted once within a selected sprint scope.

### T3.2: Implement category filters

**Description**

- Add test-level, criticality, component, and automation-framework filters.
- Combine filters using AND semantics within different dimensions.

**Dependencies**

- T3.1.

**Acceptance criteria**

- A test case matching all selected dimensions appears once.
- Missing category values do not match a value that is not unknown.
- Unknown category values are warned about rather than silently counted.

### T3.3: Implement automation coverage

**Description**

- Implement eligible coverage:
  `Automated / (Automated + Not automated)`.
- Implement all-test ratio:
  `Automated / all in-scope test cases`.
- Exclude `Not a candidate for automation` from the eligible denominator.

**Dependencies**

- T1.5, T1.9, T3.1, T3.2.

**Acceptance criteria**

- Candidate exclusions affect eligible coverage only.
- Exactly 99.0% is `Met`.
- Zero eligible cases return `No eligible cases`.
- Display values use one decimal place and unrounded values determine target
  status.

### T3.4: Implement CI pass rate

**Description**

- Count every CI/CD run in the selected scope.
- Calculate `Pass / (Pass + Fail + Flaky)`.
- Report flaky separately.
- Exclude manual, blocked, not-run, unknown, and missing-source runs.

**Dependencies**

- T1.5, T1.9, T3.1, T3.2.

**Acceptance criteria**

- 90 Pass, 5 Fail, and 5 Flaky runs produce 90.0%.
- Blocked and Not Run appear separately and are excluded from the denominator.
- Repeated runs contribute to pass-rate run counts.
- Zero eligible runs return `Not enough data`.
- The UI displays `Target not configured`.

### T3.5: Implement execution pace

**Description**

- Calculate unique eligible planned and executed test-case IDs.
- Apply Europe/Warsaw due-date boundaries.
- Calculate percent behind and pace band.

**Dependencies**

- T1.5, T3.1, T3.2, T3.3.

**Acceptance criteria**

- Repeated runs do not increase executed unique-case count.
- Exact 10% is `On track`; exact 20% is `At risk`; values above 20% are
  `Off track`.
- Executed above planned produces 0.0% behind and `On track`.
- Zero planned cases return `No tests due yet`.

### T3.6: Implement the critical release gate

**Description**

- Select the latest CI/CD run for each critical test case.
- Block on latest Fail, Flaky, Blocked, Not Run, or missing CI/CD run.
- Use Jira issue ID ascending for equal timestamp ties.
- Use all available run history regardless of trend window.

**Dependencies**

- T1.5, T1.9, T3.1, T3.2, T3.4.

**Acceptance criteria**

- A critical case with no CI/CD run produces `Blocked`.
- Latest Pass among repeated runs produces no blocker for that case.
- A higher Jira issue ID supersedes an equal-timestamp lower issue ID.
- No critical blockers produces `No critical blockers`, never `Ready` or
  `On Track`.

### T3.7: Implement release-to-date and 30-day trends

**Description**

- Calculate trends from execution records.
- Use configured release start date for release-to-date trends.
- Use a selectable 30-day window.

**Dependencies**

- T1.5, T3.1, T3.4, T3.6.

**Acceptance criteria**

- Daily trend buckets contain only runs with timestamps in that bucket.
- Missing timestamps are excluded and produce a data-quality warning.
- Trend runs do not inflate coverage or execution-pace case counts.
- Missing release start date disables release-to-date trends with a clear state.

### T3.8: Implement the comparison table

**Description**

- Summarize coverage, all-test ratio, pass rate, pace, and critical gate by
  release/team.
- Apply the current filters consistently.

**Dependencies**

- T3.3, T3.4, T3.5, T3.6, T3.7, T2.5.

**Acceptance criteria**

- One row per visible team or release scope.
- Individual assignees and individual performance metrics are absent.
- Table values match the corresponding KPI calculations.

### T3.9: Implement missing-data and stale-data behavior

**Description**

- Implement unknown/no-data states for missing required fields.
- Surface refresh timestamp and stale-data warnings.
- Do not commit partial refresh results.

**Dependencies**

- T1.7, T1.8, T2.6, T3.1.

**Acceptance criteria**

- Missing due date is excluded from pace and generates a warning.
- Missing execution timestamp is excluded from trends and latest gate selection.
- Unknown outcome is excluded from pass rate and pace.
- Stale data shows `Data may be stale` and the last successful timestamp.

**Phase 3 milestone:** Filters and each metric feature pass focused tests before
integration and UI acceptance testing.

---

## Phase 4: Integration and Testing

### T4.1: Build fixture-backed integration tests

**Description**

- Test the Forge resolver with mocked Jira responses.
- Exercise pagination, mixed project visibility, and partial failure.

**Dependencies**

- T1.9, T3.9.

**Acceptance criteria**

- Integration tests require no live Jira credentials.
- Tests cover 100-record pages and the 5,000-case prototype limit.
- A partial query does not replace or display a complete snapshot.

### T4.2: Verify edge cases and deduplication

**Description**

- Test duplicate IDs, timestamp ties, missing fields, zero denominators,
  repeated runs, and sprint overlaps.

**Dependencies**

- T3.3, T3.4, T3.5, T3.6, T3.7.

**Acceptance criteria**

- Duplicate Test Case IDs are disambiguated or warned about.
- Repeated runs inflate run metrics only where the specification defines
  run-level behavior.
- Sprint overlap does not count a case twice in the selected view.

### T4.3: Verify privacy and permissions

**Description**

- Test signed-in permission filtering and output fields.
- Verify no Jira mutation or external write.

**Dependencies**

- T1.4, T3.1, T3.8.

**Acceptance criteria**

- Output contains only permitted project aggregates.
- Output contains no PHI, assignee, or individual performance data.
- Tests demonstrate no create, update, delete, or pipeline trigger call.

### T4.4: Verify acceptance metrics

**Description**

- Run all acceptance examples and threshold boundaries.
- Verify Europe/Warsaw DST behavior.

**Dependencies**

- T3.3, T3.4, T3.5, T3.6, T3.7, T3.8.

**Acceptance criteria**

- All ten specification acceptance criteria pass.
- 99.0, 10.0, 20.0, and zero-denominator boundaries pass.
- KPI labels match the specification exactly where required.

### T4.5: Run accessibility verification

**Description**

- Use keyboard-only navigation and a semantic markup review.
- Verify status text, focus, loading, empty, and error regions.

**Dependencies**

- T2.7, T3.8, T3.9.

**Acceptance criteria**

- Every interactive element is keyboard reachable.
- Status colors are accompanied by text.
- Loading, empty, denied, stale, unknown, and error states are announced or
  perceivable.

### T4.6: Run Forge build and deploy checks

**Description**

- Build with a supported Forge CLI Node.js runtime.
- Validate the manifest and deployment package.

**Dependencies**

- T1.1, T2.1, T3.9.

**Acceptance criteria**

- Build succeeds.
- Manifest uses `dashboards:widget`.
- No Express, PostgreSQL, or unsupported standalone runtime is included.

### T4.7: Deploy and smoke test

**Description**

- Install the app in the test/development Jira site.
- Verify dashboard sharing and Jira project permissions.
- Run smoke tests for filters, KPIs, table, trends, and error states.

**Dependencies**

- T4.1, T4.2, T4.3, T4.4, T4.5, T4.6.

**Acceptance criteria**

- An authorized Jira administrator can install the app.
- Smoke tests pass for every core feature.
- The app returns no unauthorized project data.

### T4.8: Document delivery and known limitations

**Description**

- Document configuration, test evidence, deployment steps, and prototype
  limitations.

**Dependencies**

- T4.1, T4.2, T4.3, T4.4, T4.5, T4.6, T4.7.

**Acceptance criteria**

- Configuration values are documented outside source code.
- Known out-of-scope items are recorded.
- A basic uninstall/reinstall procedure is available.

**Phase 4 milestone:** The prototype passes integration, privacy, accessibility,
Forge build/deployment, and test-site smoke verification.

---

## Definition of Done

The prototype is complete when all phase tasks have passing acceptance criteria,
the app is installed in the test Jira site, and no implemented behavior conflicts
with the constitution or specification.
