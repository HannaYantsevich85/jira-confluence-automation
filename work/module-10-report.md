# Module 10 Completion Report

## Instruction Files
instructions/create-automation-report.agent.md
instructions/create-status-report.agent.md
instructions/creating-instructions.agent.md
instructions/main.agent.md

## main.agent.md Contents
# Main Instructions

Always read and follow this file before handling a request. If no specific instruction applies, use this file's general guidance.

## Instruction types

- `creating-instructions.agent.md` — Guidance for defining and organizing agent instruction files.
- `create-status-report.agent.md` — Weekly status report with fixed sections and format.
- `create-automation-report.agent.md` — Per-release test execution report using Jira automation metrics.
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
- Apply one primary instruction file unless the request explicitly requires multiple instruction types.

## Sample Instruction
- File: instructions/creating-instructions.agent.md
- Contents:
# Create Agent Instructions

- Identify one responsibility for each instruction file.
- Store instruction files under `instructions/` with an `.agent.md` suffix.
- Keep instructions concise, imperative, and scoped to the requested task.
- Record required output formats, section names, and line or length limits.
- Include routing and fallback behavior in `instructions/main.agent.md`.
- Add a short description for every instruction file listed in the main router.
- Verify that filenames, paths, and references match exactly.
