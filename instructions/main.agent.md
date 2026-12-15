# Main Instructions

Always read and follow this file before handling a request. If no specific instruction applies, use this file's general guidance.

## Instruction types

- `creating-instructions.agent.md` — Guidance for defining and organizing agent instruction files.
- `create-status-report.agent.md` — Weekly status report with fixed sections and format.
- `create-automation-report.agent.md` — Per-release test execution report using Jira automation metrics.
- `create-test-case.agent.md` — Clear, executable test cases with prerequisites, steps, expected results, and pass/fail criteria.
- `write-meeting-notes.agent.md` — Meeting summary with action items and owners.
- `generate-jira-query.agent.md` — JQL queries for common reporting scenarios.

## Routing

- For a per-release automation execution report, follow
  `./instructions/create-automation-report.agent.md`; this specific report
  instruction takes precedence over the general report route below.
- When a report is requested, always follow `./instructions/main.agent.md`
  first, then follow `./instructions/create-status-report.agent.md`.
- For meeting notes, follow `./instructions/write-meeting-notes.agent.md` when the file is available.
- For Jira query requests, follow `./instructions/generate-jira-query.agent.md` when the file is available.
- For test case requests, follow `./instructions/create-test-case.agent.md`.
- Apply one primary instruction file unless the request explicitly requires multiple instruction types.
