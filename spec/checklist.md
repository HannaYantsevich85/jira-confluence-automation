# Specification Implementation Checklist

## Review Scope

- **Specification reviewed:** `spec/specification.md`
- **Implementation reviewed:** `jira-automation-dashboard/`
- **Review date:** 2026-12-23
- **Basis:** Current working tree after commit `a78bc79`

## Status Definitions

- **Implemented:** The relevant implementation exists.
- **Works:** Behavior was verified at runtime or by a meaningful test.
- **Partial:** A visible scaffold or placeholder exists, but the specified
  behavior is incomplete.
- **Not implemented:** No implementation was found.
- **Not verified:** The implementation may exist, but the required runtime or
  test environment was unavailable.

## Executive Summary

The current app is a scaffold, not a functioning Jira metrics dashboard. The
Forge manifest and resolver entry point are present, but the resolver returns a
static `configuration_required` response. The dashboard shown by the preview is
static HTML and does not call the Forge resolver. Jira configuration, Jira
queries, normalization, metric calculations, filters, trends, and permission
enforcement are not implemented.

| Area | Implemented | Works |
| --- | --- | --- |
| Forge module declaration | Partial | Not verified; Forge CLI unavailable |
| Resolver entry point | Partial | Stub only; no Jira behavior |
| Static dashboard preview | Partial | Yes, renders at local preview URL |
| Jira API/data integration | No | No |
| Metrics and filters | No | No |
| PostgreSQL Compose service | Present, ancillary | Yes; healthy and accepts connections |
| Automated test coverage | No tests | `npm test` exits successfully but runs 0 tests |

## Requirement-by-Requirement Review

### Summary and Goals

| Requirement | Implemented? | Works? | Evidence / Notes |
| --- | --- | --- | --- |
| Read-only release/team dashboard for four Jira projects | No | No | No Jira client/query implementation is present. |
| Calculate automation coverage, CI pass rate, execution pace, critical gate, and trends | No | No | Metric modules are empty; resolver returns empty KPI/trend objects. |
| Deduplicate test cases and execution history | No | No | No normalization or metric logic. |
| Respect signed-in Jira permissions | No | No | No Jira calls or permission checks to validate. |
| Refresh Jira data on dashboard load | No | No | Static page and resolver do not query Jira. |
| Release-to-date and selectable 30-day trends | No | No | Only a static explanatory placeholder is rendered. |
| Keep tenant-specific IDs configurable | No | No | There is no configuration schema or tenant mapping implementation. |
| Aggregate by release/team, without person-level ranking | Partial | Only in placeholder | Static table has team/release headings and no people, but no real aggregation exists. |

### FR-1: Jira Data Integration

| Requirement | Implemented? | Works? | Evidence / Notes |
| --- | --- | --- | --- |
| Read test cases and executions from Jira using read-only APIs | No | No | `src/jira/client.js` and `queries.js` are empty. |
| Read project/team, Fix Version, test type, Test Case ID, due date, automation status, sprint, outcome/source/timestamp/run link, level, criticality, component, framework | No | No | No query or normalizer is implemented. |
| Keep project keys, Fix Version IDs/names, issue types, fields, and values configurable | No | No | `field-mappings.js` is empty; no configuration file/schema exists. |
| Support no more than four configured projects | No | No | No project configuration or enforcement exists. |
| Require a stable Test Case ID for test and execution linking | No | No | No field mapping or link behavior exists. |
| Require explicit execution source and timestamp | No | No | No execution parsing exists. |
| Do not count missing/unknown source as CI/CD | No | No | No source classification exists. |
| Match Jira option values through case-insensitive configuration | No | No | No normalization exists. |
| Do not call or synchronize Confluence | Yes, by absence | Not functionally tested | No Confluence integration files or calls were found. |

### FR-2: Filters and Views

| Requirement | Implemented? | Works? | Evidence / Notes |
| --- | --- | --- | --- |
| Filter by active Fix Version/release | No | No | Static select contains only “No release configured.” |
| Filter by project/team | No | No | Static select contains only “No project configured.” |
| Filter by sprint and show `No sprint` | Partial | Placeholder only | Static sprint select shows `No sprint`; no filtering works. |
| Filter by test level, criticality, component, framework | No | No | No controls or filtering logic. |
| Use latest sprint membership as specified | No | No | No sprint data is retrieved or calculated. |
| Avoid double-counting in sprint views | No | No | No case data or deduplication. |

### FR-3: KPI Summary

| Requirement | Implemented? | Works? | Evidence / Notes |
| --- | --- | --- | --- |
| Display coverage, pass rate, pace, and critical gate as separate KPIs | Partial | Static placeholder only | Four cards exist, all show `Unknown`. |
| Keep metrics separately visible; gate does not imply overall readiness | Partial | Static placeholder only | Labels are separate; no real status logic. |

### FR-4: Automation Coverage

| Requirement | Implemented? | Works? | Evidence / Notes |
| --- | --- | --- | --- |
| Calculate eligible coverage using Automated / (Automated + Not automated) | No | No | `src/metrics/coverage.js` is empty. |
| Exclude non-candidates from eligible denominator | No | No | No coverage logic. |
| Apply 99% target only to eligible coverage | No | No | No target logic. |
| Calculate all-test ratio including non-candidates | No | No | Static card only states the ratio is unavailable. |
| Show target/result state and handle zero eligible cases | No | No | No calculation or target state. |

### FR-5: CI Pass Rate and Flakiness

| Requirement | Implemented? | Works? | Evidence / Notes |
| --- | --- | --- | --- |
| Count CI/CD runs only for automation pass-rate metrics | No | No | No source classifier or run processing. |
| Calculate Pass / (Pass + Fail + Flaky) | No | No | `src/metrics/pass-rate.js` is empty. |
| Treat Flaky as non-passing and report separately | No | No | No run metrics. |
| Show Blocked and Not Run outside denominator | No | No | No run metrics. |
| Exclude manual runs from pass rate | No | No | No source classification. |
| Display `Target not configured` | Partial | Yes, static text only | Visible on the static preview; not connected to computed metric state. |
| Display `Not enough data` when denominator is zero | No | No | No metric state. |

### FR-6: Execution Pace

| Requirement | Implemented? | Works? | Evidence / Notes |
| --- | --- | --- | --- |
| Planned-to-date: unique eligible cases due by today in Europe/Warsaw | No | No | `src/metrics/execution-pace.js` is empty. |
| Executed-to-date: unique eligible cases with qualifying CI outcomes | No | No | No case/run processing. |
| Calculate percent behind and apply 10%/20% bands | No | No | No pace logic. |
| Use Europe/Warsaw due-date boundaries | No | No | No date utility or due-date parsing. |
| Display `No tests due yet` when planned count is zero | Partial | No | Preview currently says `No configuration data`, not the specified zero-planned state. |
| Exclude manual, Blocked, Not Run, and missing outcomes | No | No | No pace logic. |

### FR-7: Critical Release Gate

| Requirement | Implemented? | Works? | Evidence / Notes |
| --- | --- | --- | --- |
| Use configured highest-risk criticality value (default `Critical`) | No | No | No configuration or criticality mapping. |
| Use each critical case's latest CI/CD run | No | No | `src/metrics/critical-gate.js` is empty. |
| Preserve earlier runs for trend history | No | No | No data handling. |
| Block on latest Fail, Flaky, Blocked, Not Run, or no run | No | No | No gate logic. |
| Resolve equal timestamps by Jira issue ID | No | No | No ordering logic. |
| Handle missing timestamps and unknown criticality as specified | No | No | No gate or warnings logic. |
| Display only `Blocked` or `No critical blockers` (or configuration state) | Partial | Static `Unknown` only | Preview shows `Unknown` / `Configuration required`; runtime gate is absent. |
| Do not label clean gate `Ready` or `On Track` | Yes, by absence | Only in placeholder | Those labels do not appear, but no real gate result is produced. |

### FR-8: Trends and Refresh

| Requirement | Implemented? | Works? | Evidence / Notes |
| --- | --- | --- | --- |
| Provide release-to-date trends | No | No | Static explanatory text only. |
| Provide selectable 30-day trends | No | No | No trend selector or series. |
| Read execution history from separate records | No | No | No Jira integration. |
| Refresh on dashboard load | No | No | Static HTML has no resolver call. |
| Show refresh timestamp/status and stale warning | Partial | Static placeholder only | No actual timestamp or refresh state is computed. |
| Do not commit partial refreshes as complete | No | No | No cache or refresh implementation. |
| Limit history to Jira-available history and prototype windows | No | No | No trend implementation. |
| Use release start date; otherwise disable release-to-date trend | No | No | No release dates or trend logic. |

### FR-9: Comparison Table

| Requirement | Implemented? | Works? | Evidence / Notes |
| --- | --- | --- | --- |
| Render comparison after KPI cards and trends | Partial | Static layout renders | Static table follows KPI cards; no computed data. |
| Summarize coverage, all-test ratio, pass rate, pace, and gate | Partial | Empty state only | Column headings exist; the only row says no configured data. |
| Apply release/team scope consistently | No | No | No filter state or aggregation. |
| Exclude individual performance | Partial | Static markup contains no user rows | No live output path to verify. |

### Jira Data Model and Metric Rules

| Requirement | Implemented? | Works? | Evidence / Notes |
| --- | --- | --- | --- |
| Separate test-case and execution entities | No | No | `src/shared/types.js` is empty. |
| Link executions via stable Test Case ID | No | No | No parsing or joining logic. |
| Deduplicate case-level coverage and pace | No | No | No metric engine. |
| Treat runs as historical entries | No | No | No history processing. |
| Use current Fix Version membership and no historical reassignment | No | No | No release filtering. |
| Disambiguate duplicate Test Case IDs across projects | No | No | No identity handling. |
| Use run-level pass rate and all runs in selected time scope | No | No | No pass-rate or time-scope logic. |
| Use UTC internally and Europe/Warsaw display/boundaries | No | No | No timestamp processing. |
| Report missing IDs, dates, timestamps, sprint, criticality, mappings, and outcomes | No | No | Resolver stub has only a generic configuration warning. |
| Return explicit unknown/no-data states instead of inferred values | Partial | Static only | Preview shows `Unknown`; actual resolver does not calculate data states. |

### Security, Privacy, UX, and Failure Requirements

| Requirement | Implemented? | Works? | Evidence / Notes |
| --- | --- | --- | --- |
| Read-only Jira permissions and no writes | Partial | Manifest declares `read:jira-work`; Forge validation unavailable | No write scope is declared. Need CLI/site verification that module/scopes are valid. |
| Respect each viewer's Jira project permissions | No | No | No Jira calls or identity/permission checks. |
| Do not collect/display/persist PHI or person-level data | Partial | Static preview contains neither | No data path exists to validate filtering or persistence. |
| Do not include assignee/author data | Partial | Static output has no such data | Normalizer is empty; runtime contract unverified. |
| Semantic HTML, keyboard support, visible focus | Partial | Not fully verified | Static preview uses labels, sections, tables, and buttons; no interactive behavior; no accessibility test. |
| Do not communicate status by color alone | Partial | Static preview uses text | No status logic; the warning is text-readable. |
| Loading, empty, denied, stale, unknown, error states | Partial | Only configuration/empty placeholders render | Other required states are not implemented. |
| Timeout and at most two transient/429 retries | No | No | Jira client is empty. |
| Handle Jira rate limiting and incomplete queries | No | No | No request or recovery implementation. |
| Avoid sensitive logs and raw payload exposure | No | No | No logging/error policy implementation. |

### Technical Constraints and Out-of-Scope Behavior

| Requirement | Implemented? | Works? | Evidence / Notes |
| --- | --- | --- | --- |
| Declare `dashboards:widget`, not legacy `jira:dashboardGadget` | Partial | Not verified | Manifest contains `dashboards:widget`; Forge CLI is not installed, so Forge schema/deployment validation was not run. |
| Register a resolver handler | Partial | Stub loads locally | `src/index.js` registers `resolveDashboard`; no Forge invocation test. |
| Use signed-in Jira access and minimum read-only scopes | Partial | Not verified | Manifest declares `read:jira-work`, but actual authentication/permissions are not implemented. |
| Keep Forge app UI resource available | Partial | Preview only verified | Static file at `static/dashboard/index.html` is served by a separate Node preview server; Forge packaging was not validated. |
| No Express or PostgreSQL in the prototype app | Partial / scope concern | Database works, app does not use it | Compose starts PostgreSQL 15, but no app module connects to it. The specification marks PostgreSQL out of scope; keep this service explicitly ancillary or remove it from the prototype deliverable. |
| No Confluence calls, Jira writes, alerts, or pipeline triggers | Yes, by absence | Not applicable | No such integration code was found. |
| No public/standalone product API | Partial | Preview serves static HTML only | The separate preview server serves the UI but is not a dashboard API. Resolver is still a stub. |
| No manual refresh control | Partial | Preview has disabled Refresh button | A disabled button is visible; no refresh implementation. Consider removing it to avoid suggesting the feature exists. |
| No individual issue/person drill-down or execution-duration metric | Yes, by absence | Not applicable | No implementation found. |

## User Scenarios

| Scenario | Implemented? | Works? | Result |
| --- | --- | --- | --- |
| Select active Fix Version and view matching permitted cases/runs | No | No | Only a static “No release configured” option exists. |
| Calculate eligible coverage and all-test ratio | No | No | Static unknown placeholder. |
| Calculate pass rate and separate flaky/blocked/not-run | No | No | No run data or formula. |
| Calculate pace and `At risk` example | No | No | No pace calculation. |
| Block gate for critical case with no run/blocking result | No | No | No gate calculation. |
| Show `No critical blockers` without implying readiness | No | No | Static gate is `Unknown`. |

## Acceptance Criteria Results

| # | Criterion | Implemented? | Works? | Result |
| --- | --- | --- | --- | --- |
| 1 | Active Fix Version returns matching cases/runs from configured, visible projects | No | No | No configuration, Jira query, or permission filtering. |
| 2 | Eligible coverage and all-test ratio; 99% applies only to eligible coverage | No | No | No metric code. |
| 3 | Pass rate uses CI-only Pass/Fail/Flaky; manual/Blocked/Not Run excluded | No | No | No source classification or formula. |
| 4 | Pace uses unique cases, Warsaw due dates, and 10%/20% bands | No | No | No metric/date code. |
| 5 | Repeated runs do not inflate case coverage or pace | No | No | No deduplication. |
| 6 | Latest CI run controls critical gate; blocking outcomes/no run block | No | No | No gate logic. |
| 7 | Clear gate reads `No critical blockers`, not `Ready`/`On Track` | Partial | No | Static placeholder says `Unknown`, not a computed clear state. |
| 8 | Project/team, release, sprint, and category views do not double-count | No | No | No working filters or deduplication. |
| 9 | Dashboard-load refresh and release-to-date/30-day trends | No | No | No resolver call, refresh, or trend series. |
| 10 | Respect Jira permissions; no PHI or individual ranking | Partial | Not verified | Static page has no user data; real authorization and data minimization absent. |

## Runtime and Test Verification

| Check | Result | Notes |
| --- | --- | --- |
| `npm test` | Pass, but 0 tests | The command runs successfully without exercising implementation behavior. |
| Resolver local smoke test | Pass for stub only | Returns `configuration_required`, empty KPIs/table/trends, and a generic warning. |
| Frontend preview HTTP response | Pass | `http://127.0.0.1:4173/` returns the static dashboard HTML. |
| Static UI accessibility tree | Partial pass | Browser recognized headings, labels, status region, cards, and table; keyboard and screen-reader behavior not tested. |
| Forge CLI/manifest validation | Not run | Forge CLI is unavailable in the environment. |
| PostgreSQL Compose health | Pass | PostgreSQL 15 container is healthy and `pg_isready` accepts connections. This database is not used by the Forge app. |
| Jira integration against a test site | Not run | No tenant configuration or Jira credentials supplied. |
| Unit/integration tests for requirements | Not run / absent | Unit and integration test directories contain only placeholders. |

## Gaps and Contradictions

1. **Database scope:** Specification says PostgreSQL is out of scope for the
   Forge prototype, but `docker-compose.yml` starts PostgreSQL. It is currently
   unused by the app. Decide whether it is an ancillary development aid or
   remove it from the prototype scope.
2. **Forge UI versus preview UI:** Forge resource points at `static/dashboard`,
   while the implemented UI is plain static HTML and is served locally by
   `preview-server.mjs`. `frontend/src/App.jsx` is empty. The browser preview
   does not prove the Forge widget can render the UI.
3. **Manifest validity:** `dashboards:widget` appears in the manifest, but
   Forge CLI validation/deployment has not been run. Module key, resource, and
   resolver compatibility remain unverified.
4. **Resolver duplication:** `src/index.js` defines a separate inline stub;
   `src/resolvers/dashboard.js` also defines `resolveDashboard`, but the
   exported Forge handler does not call that function. Local stub testing and
   Forge resolver behavior can diverge.
5. **Resolver input echo:** The stub returns its `payload` in the response.
   This is placeholder behavior, not a validated contract; remove it before
   real requests to avoid returning arbitrary client data.
6. **Refresh claim:** Specification requires refresh on dashboard load; no
   refresh occurs. The preview's disabled Refresh button is not a substitute.
7. **Privacy claim:** Static absence of person/PHI data is not evidence that
   future Jira responses are filtered.
8. **No meaningful automated tests:** `npm test` passes with zero suites and
   zero assertions, so no functional specification requirement has been
   demonstrated.
9. **Documentation state:** Specification status remains Draft for review,
   and open tenant-specific mappings remain unresolved.

## Overall Assessment

**Current status: Scaffold only; specification acceptance criteria are not
met.**

The only verified runtime behavior is that the static preview renders and the
separate PostgreSQL 15 container accepts connections. Neither proves the Jira
dashboard requirements work. The next implementation priorities are:

1. Validate the Forge manifest and supported widget/resolver structure.
2. Confirm tenant Jira project/field/source mappings.
3. Define and test the resolver request/response contract.
4. Implement Jira queries and permission-preserving data retrieval.
5. Implement normalization and focused tests.
6. Implement each metric and filter with tests before integrating the UI.

## Clause-Level Supplementary Checklist

This section separates scope and data clauses that are grouped in the
requirement tables above.

### Users, Scope, and Non-Goals

| Clause | Implemented? | Works? | Evidence / Notes |
| --- | --- | --- | --- |
| Quality Engineering Manager, team leads, and release stakeholders are supported users | Partial | Preview only | General dashboard shell exists; no user/access configuration. |
| Four teams/projects are in the reporting scope | No | No | No Jira project configuration or project aggregation. |
| Approximately 1,000 test cases are expected | Not applicable as behavior | Not verified | Prototype limit is 5,000; no representative dataset has been tested. |
| Metrics aggregate by release/team/sprint/category | No | No | No aggregation. |
| Alerts and notifications are excluded | Yes, by absence | Not applicable | No notification implementation. |
| Jira writes and CI/CD triggers are excluded | Yes, by absence | Not applicable | No integration calls beyond static stub. |
| Patient/PHI information is excluded | Partial | Not verified | No real Jira data is loaded; the static page itself has no PHI. |
| Individual rankings/performance are excluded | Partial | Not verified | Static preview has no people data; output filtering is unimplemented. |
| Execution-duration metrics are excluded | Yes, by absence | Not applicable | No duration metric or field. |
| Public/unauthenticated app is excluded | Not verified | Not verified | Forge installation/authentication has not been validated. |
| Confluence is excluded | Yes, by absence | Not applicable | No Confluence client/call found. |
| Standalone Express/React-Vite/PostgreSQL app is excluded | Partial / scope concern | Not verified | No app connection exists, but PostgreSQL Compose service is present and running. |
| Config administration console, issue/person drill-down, API versioning, production deployment automation are excluded | Yes, by absence | Not applicable | No such features present. |
| Manual refresh and on-demand cache rebuild are excluded | Partial | Static preview only | Refresh button is disabled, but still visible; no refresh function exists. |

### Jira Field Requirements

| Field/data requirement | Implemented? | Works? | Evidence / Notes |
| --- | --- | --- | --- |
| Team/project | No | No | No Jira query or normalized data. |
| Active release/Fix Version | No | No | No Fix Version query or configuration. |
| Test issue type | No | No | No issue-type mapping. |
| Stable Test Case ID | No | No | No mapping or execution join. |
| Due date | No | No | No field mapping or date logic. |
| Automation status | No | No | No field mapping or normalization. |
| Sprint | No | No | No sprint query or normalization. |
| Execution outcome | No | No | No execution parsing. |
| Execution source | No | No | No source classification. |
| Execution timestamp | No | No | No timestamp parsing. |
| Execution run link | No | No | No run-link mapping or UI. |
| Test level | No | No | No mapping or filter. |
| Criticality | No | No | No mapping or gate logic. |
| Component | No | No | No mapping or filter. |
| Automation framework | No | No | No mapping or filter. |
| Test and execution issue/record types are separate | No | No | No data model. |
| Known automation status values are recognized | No | No | No normalization. |
| Known outcomes Pass, Fail, Blocked, Not Run, Flaky are recognized | No | No | No normalization. |

### Formula and Edge-Rule Requirements

| Clause | Implemented? | Works? | Evidence / Notes |
| --- | --- | --- | --- |
| Unknown automation status is excluded from eligible coverage | No | No | No coverage implementation. |
| Unknown automation status is accounted for as unknown in all-test ratio | No | No | No all-test ratio. |
| All-test ratio includes not-a-candidate cases | No | No | No all-test ratio. |
| Pass-rate denominator is Pass + Fail + Flaky | No | No | No pass-rate implementation. |
| Blocked and Not Run are shown separately | No | No | No run breakdown. |
| Flaky is non-passing and separately reported | No | No | No run breakdown. |
| Pass rate is run-level; repeated CI runs count in pass rate | No | No | No run-level calculation. |
| Manual/unknown/missing-source runs do not count as CI | No | No | No source classification. |
| Zero pass-rate denominator displays `Not enough data` | No | No | No metric state. |
| Planned-to-date includes due dates on or before Warsaw current date | No | No | No date logic. |
| Executed-to-date includes cases with at least one Pass/Fail/Flaky CI run | No | No | No execution-pace logic. |
| Percent-behind formula is applied and capped at zero | No | No | No pace calculation. |
| Exact 10% is On track; exact 20% is At risk | No | No | No band logic. |
| Executed count above plan is 0% behind/On track | No | No | No band logic. |
| Latest gate result is selected across available history, outside trend window | No | No | No gate logic. |
| Equal timestamp tie is resolved using Jira issue ID | No | No | No ordering logic. |
| Missing timestamp excludes run from trend/latest selection and warns | No | No | No data-quality warning logic. |
| Missing criticality is excluded from gate and reported unknown | No | No | No gate or warnings logic. |
| Invalid criticality mapping shows `Configuration required` | Partial | Static placeholder only | Preview shows generic configuration warning; no mapping validation. |
| Missing due date is excluded from planned count and warns | No | No | No date or warning logic. |
| Missing Test Case ID excludes record and warns | No | No | No normalization. |
| Missing sprint maps to `No sprint` | Partial | Static placeholder only | Option exists in markup, no case assignment. |
| Unknown outcome is excluded from pass rate/pace and warns | No | No | No outcome processing. |
| Timestamps display in Europe/Warsaw; UTC is used internally | No | No | No timestamp processing. |
| Daily trend buckets use executions recorded in each selected day | No | No | No trend buckets. |
| Release-to-date trend begins at configured release start date | No | No | No release dates or trend logic. |

### Security, Integration, and Operational Clauses

| Clause | Implemented? | Works? | Evidence / Notes |
| --- | --- | --- | --- |
| Minimum read-only Jira scopes | Partial | Not verified | Manifest lists `read:jira-work`; Forge schema and necessary-scope sufficiency unverified. |
| Respect permissions per project | No | No | No user-context Jira request. |
| App/dashboard sharing is administrator configured | Not implemented by app | Not verified | No Jira site installation. |
| No secrets or tenant IDs in source | Partial | Not fully verified | No tenant mappings exist yet; Compose includes a local development database password. |
| Jira request timeout | No | No | No Jira client. |
| At most two transient/429 retries | No | No | No Jira client. |
| Retry only transient failures and handle rate limits | No | No | No Jira client. |
| Do not expose internal stack traces or raw sensitive payloads | No | No | No actual error handling path. |
| No partial refresh presented as complete | No | No | No refresh path. |
| Show last successful refresh time and stale warning | Partial | Static only | Static HTML has configuration notice; no refresh timestamp. |
| Maximum 100 issues per page and 5,000 cases | No | No | No pagination. |
| Do not persist PHI/person-level data | Partial | Not verified | No application persistence; real data pathway absent. |
| Configuration/app scopes are documented and validated | No | No | Manifest has one scope but no config validator or mapping documentation. |
| Test/development Jira site used before production | No | No | No site deployment or Jira integration test. |
| Forge CLI-supported Node runtime verified | No | No | Forge CLI unavailable; Node version alone does not prove CLI support. |
| Deployment requires authorized Jira administrator | Not app behavior | Not verified | No deployment attempted. |

### Unresolved Specification Decisions

These are marked open by the specification, so they are **not implementation
failures for the prototype**. They remain blockers for production readiness:

| Open decision | Current status |
| --- | --- |
| Four exact project keys and active Fix Versions | Not supplied |
| Test-case and execution issue types | Not supplied |
| Test Case ID field and Jira field IDs/names | Not supplied |
| Exact criticality values | `Critical` is provisional |
| Pass-rate target | Not configured by design |
| Trend retention/compliance requirements | Not decided |
| Dashboard sharing groups | Not decided |
| Test-issue drill-down | Out of scope for prototype |
| Execution-duration metrics | Deferred/out of scope |
