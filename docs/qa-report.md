# QA Report

**Application:** Jira Automation Metrics Dashboard
**Test date:** 2026-12-24
**Environment:** Local preview at `http://127.0.0.1:4173/` in Chrome

## Summary

The dashboard's single available page loads and renders. Interactive testing confirmed the filters contain only placeholder choices and Refresh is disabled, so the main data-refresh flow cannot be completed. A non-blocking form-field issue was fixed. After the fix, Chrome reported no console errors, warnings, or issues.

## Pages tested

| Page | Result |
| --- | --- |
| Dashboard starting page (`/`) | Loaded successfully at `http://127.0.0.1:4173/`. No other application pages or navigation links were available. |

The full-page dashboard screenshot captured after the fix is attached inline in the QA review conversation dated 2026-12-24. It is a post-fix visual reference; it does not show the original console diagnostic. No screenshot file was persisted in the repository.

## Interactive tests performed

- Navigated/reloaded the dashboard starting page and confirmed it rendered.
- Opened the **Release**, **Project**, and **Sprint** selectors. Each contains only its placeholder option:
  - `No release configured`
  - `No project configured`
  - `No sprint`
- Attempted to activate **Refresh**; it is disabled and could not be clicked. No submit button or other form-submission action is present.
- Checked the configuration notice, all four KPI cards, the Release / Team Comparison table, and the Trends section.
- After the fix, reloaded the page and checked Chrome's console/issues panel.

## Bugs found

| ID | Description | Severity | Screenshot reference | Status |
| --- | --- | --- | --- | --- |
| QA-1 | Chrome reported that the Release, Project, and Sprint fields lacked an `id` or `name`, which may interfere with browser autofill. | Low — non-blocking usability/browser issue. | Original diagnostic was a Chrome DevTools issue message affecting all three selectors; no pre-fix screenshot was saved. The post-fix dashboard screenshot is attached inline in the QA review conversation. | Fixed |

## Fixes applied

- Added unique IDs (`release-filter`, `project-filter`, and `sprint-filter`) to the selectors in [`jira-automation-dashboard/static/dashboard/index.html`](../jira-automation-dashboard/static/dashboard/index.html).
- **Commit reference:** None. The fix is present in the working tree and has not been committed.

## Current application status

### Verification

- **Browser:** Dashboard loaded successfully. After the fix, Chrome reported no JavaScript errors, warnings, or browser issues.
- **Automated tests:** `npm test` passed, but discovered **0 tests**; this is not meaningful functional coverage.
- **Whitespace check:** `git diff --check` passed.
- **Services:** Docker Compose PostgreSQL was healthy and accepting connections; the frontend preview served the page successfully.

### Known issues / limitations

| Issue | Severity | Status |
| --- | --- | --- |
| Jira dashboard mappings/configuration are not implemented; metrics are `Unknown`, and the comparison table has no configured data. | High — core dashboard data is unavailable. | Open |
| Filter selectors offer only placeholder choices, Refresh is disabled, and there is no submit action; the main data-refresh flow cannot be completed. | High — blocks the tested user flow. | Open |
| No backend application server entry point or start command is present in the repository. | High — backend flow could not be exercised. | Open |
