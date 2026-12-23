# Specification Clarification Resolution

## Status

All questions from the original review have been resolved by adding prototype
decisions to `spec/specification.md` or marking them out of scope.

## Resolved in the Specification

1. **Forge architecture:** The prototype is Forge-only. React/Vite may be used
   only through supported Forge UI APIs. Express, standalone React/Vite
   hosting, and PostgreSQL are out of scope.
2. **Persistence:** Jira is authoritative. Prototype caching may use Forge
   Storage or on-load data retrieval; no production scheduler is required.
3. **Jira-only scope:** Confluence, Jira writes, pipeline triggers, alerts,
   and notifications are out of scope.
4. **Jira configuration:** Project keys and field mappings must be
   configuration, not source code.
5. **Criticality:** `Critical` is the default configured value and is matched
   case-insensitively.
6. **Sprint semantics:** Latest means the highest Jira sprint ID among current
   memberships. Full historical sprint reconstruction is out of scope.
7. **Fix Version semantics:** Active values use Jira release status/configured
   values. Current Fix Version assignment determines release membership.
8. **Authorization:** Signed-in Jira permissions must be preserved. Jira
   project visibility is enforced before dashboard data is displayed.
9. **Refresh freshness:** Dashboard-load refresh is used; failures show the
   last successful timestamp and stale-data warning.
10. **Refresh scope:** Required Jira queries are complete before data is
    committed. Deleted or moved issue history reconstruction is out of scope.
11. **Execution source:** Unknown sources are not CI/CD. Exact tenant values
    must be supplied in configuration.
12. **Latest execution:** Execution timestamp is authoritative. Equal
    timestamps use Jira issue ID ascending as the tie-breaker.
13. **Missing data:** Explicit unknown/no-data behavior is defined for
    automation status, due date, timestamp, ID, sprint, criticality, and
    outcome.
14. **Pass-rate semantics:** The prototype counts every CI/CD run in the selected
    time scope. Repeated runs contribute to pass rate.
15. **Trend windows:** Latest execution for gates is selected across all
    available history. Trends are limited to available Jira execution history
    and the 30-day display window.
16. **Automation status versus execution:** Execution pace is based on
    automation-eligible cases and qualifying CI/CD execution outcomes.
17. **Release reassignment:** Current Fix Version membership is used; historical
    reassignment reconstruction is out of scope.
18. **99% target:** Exactly 99.0% meets it. Display uses one decimal place,
    with unrounded values for comparison.
19. **Pace bands:** Unrounded values determine bands. 10% and 20% are inclusive
    upper bounds for `On track` and `At risk`.
20. **Pass target:** No target is configured. `Target not configured` remains
    the prototype display.
21. **API contract:** A standalone API is out of scope. Forge resolver inputs
    and output shapes must be documented in the implementation plan.
22. **Data model:** Jira test and execution issue structures remain authoritative.
    A PostgreSQL schema is out of scope.
23. **Dashboard layout:** KPI cards, table, filters, and trends are required;
    exact card ordering and chart library remain implementation choices.
24. **Performance:** Prototypes support at most 5,000 test cases and 100 issues
    per Jira page. Formal latency and load targets are out of scope.
25. **Concurrency:** Concurrent scheduled cache refresh is out of scope.
26. **Conflict resolution:** Jira is authoritative; the prototype does not merge
    conflicting local and remote edits.
27. **Auditability:** Basic last-refresh timestamp and error logging are
    required. Reproducible historical calculation provenance is out of scope.
28. **Test fixtures:** Missing data, tie-break, and no-data examples must be
    covered, while advanced multi-tenant and historical fixtures are out of
    scope.
29. **Accessibility:** General accessibility requirements remain in the spec.
    Formal conformance certification is out of scope.
30. **Deployment:** Basic Forge deployment is required. Migration automation,
    rollback tooling, and formal environment promotion are out of scope.

## Out of Scope

- Confluence integration or synchronization.
- Standalone Express/React/Vite/PostgreSQL implementation.
- Jira write operations and pipeline triggers.
- Alerts or notifications.
- Individual test-issue drill-down and people rankings.
- Execution-duration metrics.
- Live or manual refresh controls.
- Long-term cached trend storage beyond Jira history.
- Full historical reconstruction for Fix Versions and sprint membership.
- Public/external API, formal API versioning, and API product documentation.
- Production-grade concurrency, load testing, and SLA guarantees.
- Security/compliance certification or tenant onboarding automation.
- Formal accessibility certification.
- Automated database migrations, deployment environments, and rollback
  automation.

## Follow-Up for the Implementation Plan

The implementation plan must confirm and document only tenant-specific values:

- Four project keys.
- Test-case and execution issue types.
- Test Case ID field.
- Jira field IDs/names.
- Automation status values.
- CI/CD and manual execution source values.
- Outcome values.
- Criticality values.
- Fix Version and sprint selection configuration.
- App scopes and sharing configuration.
