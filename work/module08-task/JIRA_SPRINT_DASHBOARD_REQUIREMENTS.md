# Jira Release Testing Progress Dashboard

## Purpose

Help the team and release stakeholders understand whether testing is progressing
on schedule for a release across multiple Jira projects.

## Users

- Contributing project teams
- Release stakeholders

The dashboard should use Jira's existing project permissions.

## Scope and platform

- Jira Cloud.
- One target release, identified by a shared Fix Version configured consistently
  across the participating projects.
- Include all test cases for that release, not only the current sprint.
- Provide an overall release view and a breakdown by project and sprint.
- Allow viewers to filter by project and sprint.
- The target release date is configured on the shared Fix Version. Individual
  test issue due dates determine planned testing pace.

## Data refresh frequency

Refresh Jira data once daily.

## Test data

- Test cases are Jira issues identified by a dedicated issue type.
- Execution outcomes are stored in a separate result field with these values:
  `Pass`, `Fail`, `Blocked`, and `Not Run`.
- Due dates on test issues define the testing schedule.
- Use the issue's current/latest sprint membership for sprint reporting. Count
  each issue in only one sprint; group issues without a sprint under “No sprint.”

## Progress and status rules

For the selected release and any active project/sprint filters:

- **Planned to date:** Number of test issues with a due date on or before the
  current date.
- **Executed:** Tests with a `Pass` or `Fail` result. Failed tests count as
  executed for pace tracking.
- **Not executed:** Tests with `Blocked`, `Not Run`, or no result. Show these
  outcomes separately from the execution count.
- Compare executed tests with planned-to-date tests:
  - **On track:** At most 10% behind plan, or ahead of plan.
  - **At risk:** More than 10% and at most 20% behind plan.
  - **Off track:** More than 20% behind plan.
- When no tests are planned to date, show that there are no tests due yet rather
  than assigning a misleading pace status.
- Show outcome counts so failed and blocked work remains visible even when the
  execution pace is on track.

## Dashboard content

The dashboard should present:

- Overall release testing pace and status.
- The same pace and status broken down by project.
- Sprint breakdown using the sprint membership rule above.
- Pass, fail, blocked, and not-run counts.
- Project and sprint filters.

The precise chart/table layout is not yet specified.

## Implementation direction

Assess built-in Jira gadgets first. Road Map, Sprint Health/Burndown, and
filter/statistics gadgets can provide partial release, sprint, and outcome
views, but do not combine the required due-date-based executed-versus-planned
calculation and status bands into the requested roll-up.

The selected implementation is a custom Forge dashboard widget using the
current `dashboards:widget` module, rather than the older
`jira:dashboardGadget` module. The widget must be installed in Jira by an
authorized administrator.

## Configuration and open details

The widget must allow configuration of project keys, the Fix Version name, the
test issue type, the result field, and the sprint field as needed. The actual
project keys and exact Jira field names/IDs were not provided during the
requirements interview.

Confirm the date/timezone used to determine “due by today” before deployment.
The deployment environment also needs a Forge CLI-supported Node.js version
and access to a Jira developer space.

## Reference material

- [Jira dashboard gadgets](https://support.atlassian.com/jira-cloud-administration/docs/use-dashboard-gadgets/)
- [Add and customize Jira gadgets](https://support.atlassian.com/jira-software-cloud/docs/add-and-customize-gadgets/)
- [Forge dashboard widget module](https://developer.atlassian.com/platform/forge/manifest-reference/modules/dashboard-widget/)
- [Jira Dashboards and Forge widget migration announcement](https://community.developer.atlassian.com/t/jira-dashboards-upcoming-changes-and-new-forge-dashboard-widget-module-general-availability/102826)
