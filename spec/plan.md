# Implementation Plan: Jira Automation Metrics Dashboard

## 1. Objective

Implement the Jira Cloud automation metrics dashboard as a read-only Forge
prototype using the existing `jira-automation-dashboard` app scaffold.

The prototype will calculate coverage, CI pass rate, execution pace, critical
release gate, and trends for up to four configured Jira projects. Express,
standalone React/Vite hosting, PostgreSQL, Confluence, Jira writes, and
scheduling are out of scope.

## 2. Architecture

### Forge App

- Use the `dashboards:widget` Jira Cloud module.
- Keep metric calculation in backend/Forge modules.
- Use a read-only resolver for dashboard queries.
- Use signed-in Jira access and preserve project-level permissions.
- Use Forge UI components for the prototype interface.
- Use Forge Storage only if caching improves the prototype; Jira remains
  authoritative.

### Existing Scaffold

Build from:

- `jira-automation-dashboard/manifest.yml`
- `jira-automation-dashboard/src/resolvers/dashboard.js`
- `jira-automation-dashboard/src/jira/`
- `jira-automation-dashboard/src/metrics/`
- `jira-automation-dashboard/frontend/src/App.jsx`
- `jira-automation-dashboard/frontend/src/services/dashboardResolver.js`

### Layer Responsibilities

1. **Jira adapter:** Execute Jira queries and enforce pagination and limits.
2. **Normalizer:** Convert Jira REST results into internal test and execution
   entities.
3. **Configuration:** Store project keys and field mappings outside source
   literals.
4. **Metric engine:** Implement coverage, pass rate, pace, and gate formulas.
5. **Resolver:** Validate request scopes and return one dashboard response.
6. **UI:** Render filters, KPI cards, comparison table, trends, and states.

## 3. Implementation Phases

### Phase 1: Backend Setup

**Goal:** Establish the Forge backend, data source boundary, database/storage
model, configuration, and API skeleton.

Tasks:

- Add project keys and field mappings through configuration rather than source
  literals.
- Define test-case and execution entities in internal types.
- Decide the prototype database/storage layer: Jira is authoritative; use Forge
  Storage only for an optional cache or keep derived data in memory. PostgreSQL
  is out of scope unless a later approved plan changes the constitution.
- Define normalized data structures for test cases and execution records.
- Populate `manifest.yml` with `dashboards:widget`, resolver, and required
  read-only Jira scopes.
- Add the Forge resolver skeleton and dashboard request/response types.
- Add Jira adapter functions for project and issue queries.
- Add pagination for up to 100 issues per request and a 5,000-test-case limit.
- Add timeout, transient retry, and HTTP 429 handling.
- Add configuration validation for project keys, issue types, field IDs,
  automation status, source values, outcome values, and criticality.
- Add permission checks and a signed-in Jira access path.
- Define failure, stale-data, unknown-data, and partial-query responses.

Milestone:

- A dashboard-load resolver call returns a documented skeleton response, and
  fixture-backed integration tests prove Jira query, normalization, pagination,
  and permission behavior.

Exit criteria:

- Backend configuration is external to source code.
- Jira is the authoritative data source.
- No PostgreSQL, standalone Express service, Jira mutation, or public API is
  introduced.
- Missing configuration produces explicit errors rather than hardcoded defaults.

### Phase 2: Frontend Setup

**Goal:** Establish the Jira Forge UI skeleton, routing/state, and reusable
components.

Tasks:

- Initialize the dashboard UI in the existing Forge frontend scaffold.
- Add dashboard view routing or state for release, project/team, sprint,
  test-level, criticality, component, and framework selections.
- Add reusable KPI, filter, table, trend, warning, loading, and empty-state
  components.
- Connect the UI to the dashboard resolver skeleton.
- Add loading, empty, permission-denied, stale-data, configuration, and error
  states.
- Establish Europe/Warsaw date formatting and one-decimal metric formatting.
- Apply accessible semantics, keyboard navigation, visible focus, and
  text-plus-color status cues.

Milestone:

- The dashboard shell renders without live Jira data and provides navigation
  between filters and placeholder KPI/table/trend regions.

Exit criteria:

- UI routing/state is complete.
- Components are separated and testable.
- The skeleton is usable by keyboard and communicates all required states.

### Phase 3: Feature Implementation

**Goal:** Implement one complete feature at a time and verify it before moving
to the next feature.

Implement the features in this order:

#### Feature 3.1: Release and Project Filters

- Implement active Fix Version lookup and selection.
- Implement project/team selection and signed-in permission filtering.
- Implement sprint selection and `No sprint`.
- Implement test-level, criticality, component, and automation-framework filters.
- Verify each filter combination does not double-count test cases.

#### Feature 3.2: Automation Coverage

- Implement eligible coverage and all-test ratio.
- Exclude `Not a candidate for automation` from the eligible denominator.
- Apply the 99% target only to eligible coverage.
- Implement met/not-met/no-eligible-cases states.
- Display values to one decimal place.

#### Feature 3.3: CI Pass Rate

- Implement pass rate from every CI/CD run in the selected scope.
- Separate Pass, Fail, Flaky, Blocked, and Not Run counts.
- Exclude manual, unknown, and missing-source runs.
- Display `Target not configured` and `Not enough data`.

#### Feature 3.4: Execution Pace

- Implement unique-case planned-to-date and executed-to-date counts.
- Apply Europe/Warsaw due-date boundaries.
- Implement 10%/20% pace bands using exact values.
- Display `No tests due yet` for a zero planned denominator.

#### Feature 3.5: Critical Release Gate

- Implement latest CI/CD run selection across all available history.
- Apply the highest-risk configured criticality value.
- Implement timestamp tie-breaking by Jira issue ID.
- Render `Blocked` or `No critical blockers`.
- Never label a release as ready based only on this gate.

#### Feature 3.6: Trends and Comparison Table

- Implement release-to-date and 30-day trend series.
- Use execution records without inflating case coverage or pace.
- Implement the overall release/team comparison table.
- Keep manual execution history separate if supplied.
- Surface refresh, stale-data, and data-quality states.

Milestone:

- Each feature has passing unit/integration tests before the next feature is
  implemented.

Exit criteria:

- Release filters, coverage, pass rate, pace, gate, trends, and comparison
  table match the specification.
- Repeated runs are handled differently for case-based and run-based metrics.

### Phase 4: Integration and Testing

**Goal:** Validate the complete prototype and prepare test-site deployment.

Tasks:

- Run end-to-end fixture tests through the Forge resolver and UI.
- Test pagination, 5,000-case limits, missing mappings, duplicate IDs,
  timestamp ties, stale data, no eligible cases, and permission failures.
- Verify signed-in project visibility and no Jira mutations.
- Verify no PHI, assignee data, or person-level metrics are returned or stored.
- Verify all acceptance criteria, 99%/10%/20% boundaries, and Europe/Warsaw
  timezone behavior.
- Run Forge build and deployment checks with a supported Node.js runtime.
- Conduct keyboard and accessibility checks.
- Install in the test/development Jira site with an authorized administrator.
- Run smoke tests for filters, KPIs, table, trends, and failure states.
- Document known prototype limitations and basic deployment steps.

Milestone:

- The complete prototype passes verification and is usable in the test Jira
  site.

Exit criteria:

- Unit and integration tests pass.
- No blocking clarification remains unresolved.
- The test-site smoke test passes.
- Configuration is isolated from source and no out-of-scope service is active.

## 4. Key Milestones

| Milestone | Meaning |
| --- | --- |
| M1: Backend setup complete | Configuration, storage decision, Jira adapter, and resolver skeleton work |
| M2: Frontend setup complete | Dashboard shell, routing/state, components, and UI states work |
| M3: Features complete | Filters and all dashboard metrics pass focused tests |
| M4: Integration and testing complete | Full verification and test-site deployment pass |

## 5. Test Strategy

### Unit Tests

- Coverage: 99% boundary, zero denominator, missing status, excluded candidates.
- Pass rate: repeated runs, flaky, blocked, not run, manual, unknown, zero
  denominator.
- Pace: 10% and 20% boundaries, no planned cases, missing due dates, duplicate
  test IDs.
- Gate: missing run, pass, fail, flaky, blocked, not run, timestamp tie,
  unknown criticality.
- Sprint: highest ID, no sprint, overlapping memberships.
- Time zone: Europe/Warsaw boundaries and DST transitions.

### Integration Tests

- Jira pagination and 5,000-case limit.
- Project permission filtering.
- Jira field mapping and unknown values.
- Partial query failure and stale-data response.
- Forge resolver input and output.
- Filter combinations and repeat-run deduplication.

### Manual Verification

- Test Jira Cloud widget layout.
- Verify keyboard navigation and status text.
- Verify no person-level or PHI data is displayed.
- Verify critical label wording and target separation.

## 6. Forge Resolver Contract

The implementation plan will define a resolver for dashboard-load data, for
example:

```text
resolveDashboard({
  releaseId,
  projectKey,
  sprintId,
  testLevel,
  criticality,
  component,
  automationFramework,
  trendWindow
})
```

The response must contain:

- Refresh timestamp and refresh status.
- Filter options.
- Four KPI result objects.
- Comparison table rows.
- Release-to-date trend series.
- 30-day trend series.
- Data-quality warnings.
- Permission or configuration warnings.

Exact resolver names and response fields will be finalized in implementation
code, but no standalone HTTP API is introduced.

## 7. Data and Cache Decisions

- Jira is authoritative.
- No PostgreSQL or standalone persistence is added.
- Forge Storage or the current dashboard load may cache derived data.
- Partial data must not replace a complete snapshot.
- No concurrent scheduled cache refresh is implemented.
- Long-term trend storage is not implemented.
- Deleted issue history and historical release/sprint reconstruction are out of
  scope.

## 8. Risks and Mitigations

| Risk | Mitigation |
| --- | --- |
| Jira field mappings differ by tenant | Configuration and startup validation |
| Jira API limits prevent complete loads | Pagination, 5,000-case limit, bounded retries |
| Permission filtering changes or differs | Resolve against signed-in user permissions |
| Repeated executions inflate metrics | Separate case and run calculation paths |
| Missing Jira fields produce misleading values | Explicit unknown/no-data states |
| Sprint and release semantics are wrong | Fixture tests and Jira configuration validation |
| Forge module or CLI incompatibility | Use supported runtime and current widget module |
| Scope exceeds prototype capacity | Preserve explicit out-of-scope decisions |

## 9. Out of Scope

- Confluence integration.
- Express or PostgreSQL services.
- Jira writes and pipeline triggers.
- Alerts and notifications.
- Individual issue/people drill-down.
- Execution-duration metrics.
- Live/manual cache refresh.
- Production scheduling and concurrency.
- Formal API versioning.
- Automated migrations and rollback tooling.
- Security/compliance certification.
- Formal accessibility certification.

## 10. Definition of Done

The prototype is complete when:

- The app is installable as a Jira Cloud `dashboards:widget`.
- Configuration requires no tenant Jira identifiers in source code.
- Read-only Jira queries return normalized test and execution records.
- Every core metric follows the specification and passes tests.
- Filters and trends do not double-count test cases.
- Permission, missing-data, stale-data, and configuration states are visible.
- No PHI or individual performance data is displayed or persisted.
- The test-site deployment and smoke test pass.
