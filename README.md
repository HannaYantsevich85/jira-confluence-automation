# Jira/Confluence Automation Toolkit

An AI-assisted toolkit for Jira and Confluence workflows. The repository currently combines reusable agent guidance with small command-line utilities; the planned Jira automation-metrics dashboard is described in [`project_spec.md`](project_spec.md).

## What's included

- **Jira helpers** in `tools/jira_processing.py` to build JQL, format Jira issue JSON as a Markdown status report, and total sprint story points.
- **Compound-interest calculator** in `tools/compound_interest.py`.
- **Workflow instructions** in `instructions/` for AI-assisted reporting, test-case creation, and Jira-related tasks.
- **Dashboard requirements** in `project_spec.md`, including metric definitions, privacy constraints, and open decisions for a future Jira Cloud Forge dashboard.

The Jira helper processes local inputs and constructs queries; it does not connect to Jira or Confluence APIs.

## Requirements

- Python 3
- No third-party Python packages are required for the command-line utilities.

## Usage

Run commands from the repository root.

### Build a JQL query

```sh
python3 tools/jira_processing.py jql --project "PAY" --status "In Progress"
```

At least one filter is required. Optional filters include `--assignee`, `--start-date YYYY-MM-DD`, and `--end-date YYYY-MM-DD`.

### Format Jira issues as a Markdown status report

Provide a JSON file containing either a list of Jira issue objects or an object with an `issues` list:

```sh
python3 tools/jira_processing.py report issues.json
```

### Calculate sprint velocity

Pass one or more non-negative story-point values:

```sh
python3 tools/jira_processing.py velocity 3 5.5 8
```

### Calculate compound interest

Arguments are principal, annual rate as a percentage, compounds per year, and total years:

```sh
python3 tools/compound_interest.py 1000 5 12 3
```

## Project status

The automation-metrics dashboard is currently a specification, not an implemented Forge app. Jira project and field mappings, data-retention requirements, and other rollout decisions remain to be confirmed; see [`project_spec.md`](project_spec.md).
