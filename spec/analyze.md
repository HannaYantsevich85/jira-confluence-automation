# Specification, Plan, and Task Analysis

## Purpose

This report reviews every implementation task for complexity, risk, and
dependencies. It also identifies gaps and contradictions across the
constitution, specification, plan, and task breakdown.

## Complexity Scale

- **Low:** Mostly configuration or a small, isolated change.
- **Medium:** Multiple modules, integration behavior, or nontrivial tests.
- **High:** Complex cross-system logic, security, state, or many dependencies.

## Recommended Execution Order

The first tasks should reduce ambiguity and prevent rework without requiring
the full implementation. They are ordered to resolve prerequisites before
dependent coding starts.

### 1. Low-risk, high-gain documentation and contracts

1. **Resolve tenant configuration values**
   - Confirm project keys, issue types, field IDs, status values, source
     values, outcome values, criticality values, and scopes.
   - This is the highest-priority external prerequisite because it blocks
     T1.2, T1.4, T1.5, and real Jira verification.
   - Complexity: Medium. Risk: High if deferred. Gain: Very high.

2. **Create T1.10: Tenant configuration schema and example**
   - Document and validate every configuration key and enum.
   - Dependencies: T1.1-T1.3.
   - Complexity: Medium. Risk: Low. Gain: Very high.

3. **Create T1.12: Normalized data model**
   - Define test-case and execution identities, missing/unknown sentinels,
     timestamp representation, sprint, release, source, outcome, and
     criticality fields.
   - Dependencies: T1.3 and T1.5.
   - Complexity: Medium. Risk: Low. Gain: High.

4. **Create T1.11: Resolver contract**
   - Define request filters, response fields, refresh status, warnings, and
     error shapes with fixtures.
   - Dependencies: T1.6 and T1.12.
   - Complexity: Medium. Risk: Low. Gain: Very high.

5. **Create T2.8: Europe/Warsaw utility and DST fixtures**
   - Centralize due-date boundaries and timestamp formatting.
   - Dependencies: T1.12 and T2.7.
   - Complexity: Medium. Risk: Low. Gain: High.

These tasks should occur before feature implementation because they define
shared structures used by nearly every backend and frontend module.

### 2. Resolve high-impact business semantics

6. **Create T3.10: Execution source and timestamp classification**
   - Define CI/CD versus manual source mapping, timestamp source, tie-breaking,
     missing timestamps, and future timestamps.
   - Dependencies: tenant values, T1.5, T1.9.
   - Complexity: High. Risk: High. Gain: Very high.

7. **Create T3.11: Trend and release-scope rules**
   - Define pass-rate trend buckets, release-to-date start, and whether run
     scope follows current or historical release membership.
   - Dependencies: tenant values, T3.1, T3.4.
   - Complexity: High. Risk: High. Gain: High.

8. **Create T3.12: Comparison-table sort and empty states**
   - Define row order, sort keys, missing-row behavior, and no-data rows.
   - Dependencies: T2.5 and T3.8.
   - Complexity: Low. Risk: Low. Gain: Medium.

T3.10 and T3.11 are more complex, but should be resolved before their
dependent metric tasks are coded because later changes would affect gates,
pass-rate trends, and test fixtures.

### 3. Implement the backend foundation in dependency order

9. **T1.1: Configure the Forge module**
10. **T1.2-T1.3: Configuration and internal domain types**
11. **T1.4-T1.5: Jira adapter and normalization**
12. **T1.9: Backend fixtures**
13. **T1.6: Resolver skeleton**
14. **T1.7-T1.8: Retry and storage behavior**

The logical backend order differs from the current numeric grouping:

```text
Tenant values
  -> T1.1
  -> T1.10 configuration schema
  -> T1.2-T1.3 configuration and types
  -> T1.12 normalized model
  -> T1.4-T1.5 Jira adapter/normalization
  -> T1.9 fixtures
  -> T1.11 resolver contract
  -> T1.6 resolver
  -> T1.7-T1.8 failure/storage behavior
```

T1.4 should not be accepted as complete until T1.5 can normalize real response
shapes, and T1.6 should not be accepted until T1.11 is explicit.

### 4. Build the frontend foundation

15. **T2.1-T2.2: Dashboard shell and state**
16. **T2.3-T2.6: Filters and feedback components**
17. **T2.4-T2.5: KPI and comparison/trend components**
18. **T2.7-T2.8: Formatting and accessibility**

Frontend task T2.7/T2.8 should begin during shell/component work, not only at
the final verification phase.

### 5. Implement features in isolated, tested increments

19. **T3.1-T3.2: Filters and scope**
20. **T3.10: Source classification**
21. **T3.3: Coverage**
22. **T3.4: Pass rate**
23. **T3.5: Execution pace**
24. **T3.6: Critical gate**
25. **T3.11: Trend scope and aggregation**
26. **T3.7-T3.8: Trends and comparison table**
27. **T3.9-T3.12: Missing/stale behavior and table states**

This order separates stable data-scope and source rules before metric formulas.
Coverage, pass rate, and pace can remain independent after normalized data is
available, but they share T1.5 fixtures and T3.1 scope.

### 6. Verification and deployment

28. **T4.9: Real Jira payload and permission matrix**
29. **T4.1-T4.2: Integration and edge fixtures**
30. **T4.3-T4.4: Privacy and acceptance verification**
31. **T4.10: Security/privacy checklist**
32. **T4.5-T4.6: Accessibility and Forge build**
33. **T4.7-T4.8: Deployment, smoke test, and documentation**

T4.9 should precede final integration and permission tests because mocked
payloads may not expose Jira custom-field or permission behavior.

## Phase 1 Task Assessment

| Task | Complexity | Main Risks | Key Dependencies |
| --- | --- | --- | --- |
| T1.1 Configure Forge module | Medium | Forge scope/module mismatch; legacy module accidentally retained | None |
| T1.2 External Jira configuration | High | Tenant mappings incomplete; configuration format unstable | T1.1 |
| T1.3 Internal domain types | Medium | Types omit Jira edge states or leak Jira payload shapes | T1.1 |
| T1.4 Jira client adapter | High | API pagination, permission mismatch, 5,000-case limit | T1.1-T1.3 |
| T1.5 Jira field normalization | High | Wrong option values, missing IDs, duplicate normalization rules | T1.2-T1.4 |
| T1.6 Resolver skeleton | High | Contract mismatch with UI; partial or unclear error shape | T1.3-T1.5 |
| T1.7 Retry and failure behavior | Medium | Duplicate requests; excessive retry; stale data display | T1.4, T1.6 |
| T1.8 Storage boundary | Medium | Cached stale/partial data; unclear in-memory lifetime | T1.6, T1.7 |
| T1.9 Backend fixtures | Medium | Fixtures fail to represent real Jira response variants | T1.4-T1.6 |

### T1 Task Risks

- T1.2 is a prerequisite for almost every Jira and metric task, but the exact
  tenant values remain externally provided.
- T1.4 has Jira API, permission, pagination, and prototype-limit concerns.
- T1.5 can silently corrupt metrics through incorrect source, outcome, status,
  or criticality mappings.
- T1.6 needs a stable response shape before frontend state and feature tasks.
- T1.7 and T1.8 must establish one complete-then-commit behavior.

## Phase 2 Task Assessment

| Task | Complexity | Main Risks | Key Dependencies |
| --- | --- | --- | --- |
| T2.1 Dashboard shell | Medium | Forge UI/layout incompatibility | T1.6 |
| T2.2 Dashboard navigation/state | Medium | State drift; stale filter combinations | T2.1 |
| T2.3 Reusable filter components | Medium | Inconsistent option semantics; accessibility errors | T1.6, T2.1, T2.2 |
| T2.4 KPI card components | Medium | Critical gate may imply overall readiness | T1.6, T2.1, T2.2 |
| T2.5 Comparison/trend components | Medium | Dense UI or incorrect table/trend contracts | T1.6, T2.1, T2.2 |
| T2.6 Dashboard feedback states | Medium | Stale/permission/configuration states ambiguous | T1.6, T1.7, T2.1 |
| T2.7 Formatting/accessibility | Medium | Wrong DST handling; inaccessible status cues | T2.1, T2.4 |

### T2 Task Risks

- T2.1 and T2.2 precede all feature UI work and need a stable resolver contract.
- T2.4 must keep all KPI meanings separate and must not use color alone.
- T2.5 may become misleading if trend and table result shapes are not aligned
  with the metric engine.
- T2.7 is cross-cutting and should be reviewed continuously, not left until
  final accessibility testing.

## Phase 3 Task Assessment

| Task | Complexity | Main Risks | Key Dependencies |
| --- | --- | --- | --- |
| T3.1 Release/project/sprint filters | High | Fix Version and sprint semantics; project permission leakage | T1.5, T1.6, T1.9, T2.2, T2.3 |
| T3.2 Category filters | Medium | AND/OR ambiguity; unknown values | T3.1 |
| T3.3 Automation coverage | Medium | Wrong denominator; rounding and target boundary | T1.5, T1.9, T3.1, T3.2 |
| T3.4 CI pass rate | Medium | Run/case confusion; source and status mappings | T1.5, T1.9, T3.1, T3.2 |
| T3.5 Execution pace | High | Deduplication; timezone boundaries; 10/20 rounding | T1.5, T3.1-T3.3 |
| T3.6 Critical release gate | High | Wrong latest-run selection; tie handling; missing data | T1.5, T1.9, T3.1, T3.2, T3.4 |
| T3.7 Trends | High | Incorrect window/deduplication; missing retention policy | T1.5, T3.1, T3.4, T3.6 |
| T3.8 Comparison table | Medium | Calculations differ from KPI cards | T3.3-T3.7, T2.5 |
| T3.9 Missing/stale behavior | High | Metric cards hide or invent values; stale cache mistakes | T1.7, T1.8, T2.6, T3.1 |

### T3 Task Risks

- T3.1 is the main cross-feature data-scope risk.
- T3.3, T3.4, and T3.5 mix case-level and run-level behavior and require shared
  normalized data.
- T3.6 depends on an exact execution timestamp and tie-break contract.
- T3.7 has retention and historical-window gaps that must remain resolved by
  explicit prototype boundaries.
- T3.8 must reuse metric-engine outputs; independent table calculations create
  divergence.
- T3.9 is deceptively cross-cutting and may need earlier implementation than
  the task order suggests.

## Phase 4 Task Assessment

| Task | Complexity | Main Risks | Key Dependencies |
| --- | --- | --- | --- |
| T4.1 Fixture integration tests | High | Mock data differs from actual Jira API payloads | T1.9, T3.9 |
| T4.2 Edge/deduplication tests | High | Broad edge set may expose contradictory rules | T3.3-T3.7 |
| T4.3 Privacy/permission tests | High | Permission behavior requires real Jira identity context | T1.4, T3.1, T3.8 |
| T4.4 Acceptance metric tests | Medium | Acceptance examples may not cover combinations | T3.3-T3.8 |
| T4.5 Accessibility verification | Medium | Visual review substitutes for assistive verification | T2.7, T3.8, T3.9 |
| T4.6 Forge build/deploy checks | Medium | CLI/runtime and manifest compatibility drift | T1.1, T2.1, T3.9 |
| T4.7 Deploy/smoke test | High | Real tenant permissions or scopes differ | T4.1-T4.6 |
| T4.8 Delivery documentation | Low | Documentation becomes stale or omits limitations | T4.1-T4.7 |

### T4 Task Risks

- T4.1 should use the real Jira payload shape for custom fields and sprint data,
  not only simplified fixtures.
- T4.3 cannot be proved solely with mocked resolver calls if the test tenant
  does not cover mixed permissions.
- T4.5 needs actual keyboard and, ideally, screen-reader verification.
- T4.7 combines infrastructure, authorization, configuration, and smoke
  behavior and should not be treated as a simple deployment command.

## Dependency Issues

### Missing prerequisites

1. T1.2 has no task for collecting or validating the exact tenant-specific
   values. T1.2 only creates external configuration, so implementation may begin
   before project keys and field mappings are known.
2. T1.8 defines storage but has no task to define Forge Storage keys or cache
   invalidation, if Forge Storage is selected.
3. T2.7 references Europe/Warsaw formatting but has no dedicated task for a
   timezone utility or DST test fixtures.
4. T3.1 lacks an explicit task for resolving active Fix Versions and active
   release semantics, even though that behavior is central.
5. T3.6 lacks a separate task for execution-source classification and
   timestamp parsing.
6. T3.7 lacks a task for trend data aggregation and data-quality warning
   aggregation.
7. T3.8 lacks a task for table sorting and empty-row behavior.
8. T3.9 is too broad for a single feature and should be split across backend
   normalization, metric, and UI tasks.
9. T4.1 should include contract tests for the resolver response; it currently
   emphasizes Jira fixtures but not the exact response artifact.
10. T4.4 should include every metric state, not only the ten summary
    acceptance criteria.

### Dependency corrections

- T3.3 does not need T3.5 as an implementation dependency. Coverage and pace
  share normalized test data and T3.1 scope, but their algorithms are
  independent. T3.3 should be implementation-complete before T3.8.
- T3.6 is ordered after T3.4, although gate logic is independent of pass-rate
  implementation. T3.10 source/timestamp classification is the real dependency,
  followed by T3.1 scope. T3.6 can then proceed independently of T3.4.
- T3.7 should depend on T2.5 and T3.9, not only T3.4 and T3.6.
- T4.1 depends on T1.6 in addition to T1.9 and T3.9, but T1.6 is an
  indirect dependency.
- T4.5 depends on T2.3 and T2.5 as well as T2.7.
- T4.6 depends on T1.1 and T2.1 but should also include T1.2 and T1.6 contract
  validation.
- T4.8 has T4.7 as a dependency but should not depend on test tasks for
  configuration documentation, which can be created earlier.

### High-risk dependency chain

```text
T1.2 -> T1.4 -> T1.5 -> T1.6 -> T2.x -> T3.1
                              \
                               -> T3.3-T3.9 -> T4.1-T4.7
```

A mismatch in T1.2 or T1.5 can cascade into every feature.

## Gaps and Missing Artifacts

### Configuration artifact

Missing an explicit configuration schema or example containing:

- Four project keys.
- Test-case issue type.
- Execution issue type.
- Stable Test Case ID field.
- Jira field IDs/names.
- Status, outcome, and source values.
- Criticality value.
- Fix Version and sprint configuration.
- App scopes and sharing mode.

The tasks require values but do not list an artifact or validation command.

### Resolver contract artifact

Missing a formal resolver input/output schema. The plan names an example
contract, but tasks do not require a documented JSON shape or validation tests.

### Data model artifact

Missing a normalized entity specification, including:

- Test-case identity: project key + issue key or Test Case ID.
- Execution identity and uniqueness.
- Timestamp representation.
- Unknown/missing sentinel values.
- Sprint identifier and membership state.
- Fix Version identity.
- Source, outcome, and criticality enums.

### Metric algorithm artifact

Missing an executable or textual specification for:

- Duplicate Test Case ID handling.
- Deduplication before coverage and pace.
- Latest CI run ordering.
- Pass-rate run scope.
- Trend bucket boundaries.
- Europe/Warsaw date conversion.
- Rounding and target comparisons.

### Test fixtures artifact

Missing fixture files or a reusable fixture package for:

- Multi-project data.
- Duplicate IDs.
- Missing due dates and timestamps.
- Sprint overlap.
- Active, released, and archived Fix Versions.
- Manual and CI/CD source values.
- Unknown outcomes and automation statuses.
- Permission-denied projects.
- DST transitions.

### Observability artifact

Missing an explicit logging/error taxonomy, correlation identifier format,
refresh status schema, and allowed log fields.

### Deployment artifact

Missing:

- Forge environment configuration.
- Jira test-site setup instructions.
- Required app scopes.
- Installation and uninstall steps.
- Basic smoke-test checklist.

T4.8 asks for documentation, but T1.1/T1.2/T4.6 do not create a deployment
draft earlier enough.

### Security/verification artifact

Missing a threat or permission matrix for:

- Project visibility.
- Dashboard sharing.
- Jira app/user authorization.
- Confidential fields.
- Resolvers and UI output.

T4.3 does not explicitly require a threat model or a named permission matrix.

## Contradictions and Inconsistencies

### 1. Database requirement versus Forge prototype

The constitution says PostgreSQL 15 is the technology standard and Docker is
the infrastructure baseline, while the specification, plan, and tasks mark both
out of scope for the prototype.

The prototype exception resolves this for the current work. It remains
dangerous if future tasks silently add storage without a constitution update.

### 2. React 18/Vite versus Forge UI

The constitution mentions React 18 + Vite for a standalone frontend, while the
plan and tasks require Forge UI components. This is a supported prototype
exception, but the Forge UI implementation choice should be named explicitly
in the architecture rather than left to "Forge UI components."

### 3. Daily refresh versus dashboard-load refresh

The original specification mentioned daily refresh. Clarifications change it
to dashboard-load refresh. The plan and tasks consistently use dashboard-load
refresh, but no historical "daily" artifact remains.

No contradiction exists after clarification, but acceptance criteria should
retain dashboard-load wording.

### 4. Manual executions

FR-5 says manual executions may be shown separately, but T3.4 only excludes
them from pass rate and T3.7 mentions manual history separately. The tasks do
not require manual execution display in the MVP.

This is not necessarily a contradiction because "may" is optional, but the
tasks must state that separate manual display is not required and that manual
data has no KPI effect.

### 5. Source classification

The specification says unknown source values are not CI/CD, and tasks exclude
unknown source values. CI/CD and manual source values remain tenant-dependent.

No final source enum is available. T1.2/T1.5 must enforce configuration and
not infer a source from outcome alone.

### 6. Active Fix Version semantics

The specification says active releases may be selected but has no final Jira
definition for active. Clarifications allow Jira release status/configuration.

Tasks T3.1 should explicitly cover:

- Jira `released=false`.
- Project-specific Fix Version values.
- Same-name/different-ID handling.
- Missing start date.

### 7. Sprint semantics

The specification says historical sprint filters use the current/latest
assignment snapshot. There is no historical sprint reconstruction.

The tasks cover latest sprint filtering but do not define whether future,
closed, and active sprint memberships are selectable. This remains an
important implementation decision.

### 8. Release reassignment

The specification says current Fix Version membership only and execution
records remain linked to Test Case ID. T3.1, T3.7, and T3.8 implement current
scope, but no migration or historical snapshot is required.

This is consistent for the prototype, but pass-rate trends may combine runs
across releases unless the selected release filter is applied to test-case
membership. The task should ensure run scope follows the selected release.

### 9. Pass-rate trend semantics

The specification says pass rate counts every CI/CD run in the selected time
scope, but T3.7 calls release-to-date and 30-day trends. It does not define
whether pass-rate trend buckets count runs for test cases that belonged to the
release at run time or use current release membership.

This is unresolved and must be specified in implementation.

### 10. Latest gate run versus trend scope

The gate task correctly uses all available history, while trend task is scoped
to 30 days or release-to-date.

This is consistent if UI labels distinguish current gate and historical trend,
but T3.7/T3.8 must communicate that the gate is not limited to the trend window.

### 11. Criticality missing values

The specification says missing/unknown criticality does not block the gate.
It also says an invalid criticality mapping produces `Configuration required`.

Tasks T3.6 do not separately test invalid mapping versus missing Jira values.
T1.2 and T3.9 need to distinguish these states.

### 12. 5000-case and 100-page limits

The 5,000-case limit is configured in T1.4 and tested in T4.1.

It is a prototype scope limit, not an application maximum. It should clearly
truncate or block metrics rather than silently treating incomplete data as
complete.

## Coverage Matrix

| Specification Requirement | Covered by Tasks | Assessment |
| --- | --- | --- |
| Forge read-only dashboard | T1.1, T4.6 | Covered |
| Jira test/execution data | T1.4, T1.5 | Covered |
| Configurable mappings | T1.2 | Covered |
| Signed-in permission filtering | T1.4, T3.1, T4.3 | Covered |
| Release/project/sprint filters | T3.1, T3.2 | Covered |
| KPI cards | T2.4, T3.3-T3.6 | Covered |
| Eligible coverage | T3.3 | Covered |
| All-test ratio | T3.3 | Covered |
| 99% target | T3.3 | Covered |
| CI pass rate | T3.4 | Covered |
| Flaky/blocked/not-run separation | T3.4 | Covered |
| Execution pace | T3.5 | Covered |
| Europe/Warsaw | T2.7, T3.5, T4.4 | Covered |
| Critical gate | T3.6 | Covered |
| Latest run tie-breaking | T3.6 | Covered |
| Trends | T3.7 | Covered |
| Comparison table | T3.8 | Covered |
| Missing/stale data | T3.9 | Covered |
| Privacy/PHI | T4.3 | Covered |
| Accessibility | T2.7, T4.5 | Covered |
| Dashboard-load refresh | T1.7, T3.9 | Covered |
| 5,000-case/100-page limit | T1.4, T4.1 | Covered |
| Deployment | T4.6, T4.7 | Covered |
| Confluence excluded | T1.1/T1.8 | Only indirectly covered |
| PostgreSQL/Express excluded | T1.8, T4.6 | Covered |
| Manual execution display | T3.4 only | Optional/underdefined |
| API contract | T1.6 only | Artifact missing |
| Run-level data model | T1.3, T1.5 | Partially covered |
| Trend retention | T3.7 | Out of scope |
| Security/compliance review | T4.3 | Missing dedicated artifact |

## Recommended Task Additions

1. **T1.10: Create tenant configuration schema and example**
   - Document every field and enum.
   - Dependencies: T1.1-T1.3.
   - High benefit, medium complexity.

2. **T1.11: Define resolver contract**
   - Document request parameters, response fields, errors, and examples.
   - Dependencies: T1.6.
   - Medium complexity.

3. **T1.12: Define normalized data model**
   - Document entity identity, missing sentinel values, and uniqueness.
   - Dependencies: T1.3, T1.5.
   - Medium complexity.

4. **T2.8: Add timezone utility and DST fixtures**
   - Centralize Europe/Warsaw formatting and due-date boundaries.
   - Dependencies: T2.7.
   - Medium complexity.

5. **T3.10: Classify execution source and timestamp**
   - Define CI/CD versus manual classification and parsing rules.
   - Dependencies: T1.2, T1.5, T1.9.
   - High complexity due to tenant mapping ambiguity.

6. **T3.11: Define trend aggregation and release scope**
   - Define bucket boundaries and whether runs use current or historical
     test-case release membership.
   - Dependencies: T3.1, T3.4, T3.7.
   - High complexity.

7. **T3.12: Define comparison-table sorting and empty states**
   - Define default sort, team row order, and no-data rows.
   - Dependencies: T2.5, T3.8.
   - Low complexity.

8. **T4.9: Verify real Jira payload and permission matrix**
   - Add test-site fixtures or signed test cases for mixed permissions.
   - Dependencies: T1.2, T4.1, T4.3.
   - High complexity.

9. **T4.10: Security/privacy verification checklist**
   - Cover app scopes, project permissions, data minimization, logs, and
     no-write behavior.
   - Dependencies: T4.3.
   - Medium complexity.

## Final Prioritized Findings

### Blocking before implementation

1. Confirm exact tenant Jira project keys and field mappings.
2. Finalize resolver input/output contract.
3. Finalize CI/CD source values and execution timestamp semantics.
4. Define active Fix Version behavior and sprint selection.
5. Confirm pass-rate trend scope and Fix Version/run relationship.
6. Decide whether Forge Storage is used or all data is loaded on demand.

### Blocking before testing

1. Add a real Jira payload fixture set.
2. Add permission-matrix test cases.
3. Add DST, zero-denominator, tie-break, and partial-refresh fixtures.
4. Define incomplete 5,000-case behavior at the UI and resolver levels.

### Blocking before deployment

1. Confirm Jira app scopes and test-site sharing.
2. Verify test and development environment configuration.
3. Review privacy and no-write behavior.
4. Complete a deployment and smoke-test checklist.
