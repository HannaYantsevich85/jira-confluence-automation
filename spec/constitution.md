# Jira/Confluence Automation Project Constitution

## Purpose

This constitution defines the non-negotiable engineering principles for the
Jira/Confluence automation project. Every specification, implementation plan,
task, code change, and generated artifact must follow it.

## Technology Standards

- **Frontend:** React 18 with Vite.
- **Backend:** Node.js with Express.
- **Database:** PostgreSQL 15.
- **Infrastructure:** Run PostgreSQL in Docker for local development and
  containerized environments.
- Prefer established libraries and native platform features over custom
  implementations.
- Keep frontend and backend dependencies explicit in their package manifests.
- Do not introduce another framework or database without an approved
  specification and implementation plan.

### Prototype Exception

The Jira dashboard prototype is explicitly Forge-based. The React 18 + Vite,
Node.js + Express, and PostgreSQL 15 requirements apply to standalone services
only when those services are included in an approved implementation plan.

The prototype must not add Express or PostgreSQL solely to reproduce features
that Jira Forge Storage or direct read-only Jira queries can provide. This
exception applies to the dashboard prototype only and does not change the
constitution for later standalone service work.

## Architecture Principles

- Separate concerns between presentation, API, domain/application logic, and
  persistence.
- Keep Express routes thin; place reusable business behavior in named service
  modules.
- Use environment variables and configuration abstractions for secrets, URLs,
  database settings, and tenant-specific mappings.
- Do not hardcode Jira or Confluence tenant IDs, credentials, URLs, project
  keys, or page IDs.
- Use a PostgreSQL migration mechanism for every schema change.
- Use parameterized queries or a safe data-access abstraction; never construct
  SQL by string concatenation with user or integration data.
- Keep external Jira and Confluence integrations behind adapter or client
  interfaces so their behavior can be tested without live services.
- Define explicit API request and response shapes and validate input at HTTP
  boundaries.
- Return consistent, machine-readable API errors and never expose secrets,
  internal stack traces, or sensitive system details.

## Jira and Confluence Integration Principles

- Jira and Confluence are external systems; external API availability and
  failures must not cause silent or corrupt database updates.
- Require explicit configuration for content types, project mappings, page
  mappings, field mappings, and synchronization scope.
- Use least-privilege credentials and the narrowest available Jira/Confluence
  permissions.
- Use the official APIs and documented authentication mechanisms.
- Apply timeouts and bounded retries to external calls.
- Retry only transient failures and use rate-limit-aware backoff where
  supported.
- Log integration operations without logging credentials, access tokens, or
  confidential Jira/Confluence content.
- Record enough synchronization metadata to explain what was changed, when,
  and which external identifier it belongs to.
- Design synchronization operations to be idempotent so retries do not create
  duplicate records or content.
- Never silently overwrite newer local or remote changes; define conflict
  behavior in the feature specification.

## Security and Privacy

- Do not commit secrets or environment-specific configuration.
- Store credentials in environment variables or an approved secret manager.
- Validate and constrain all request parameters and external payload fields.
- Protect against SQL injection, cross-site scripting, unsafe redirects,
  authentication bypass, and excessive privilege.
- Never log personal data, protected health information, credentials, or
  unnecessarily sensitive payloads.
- Apply authentication and authorization checks to every protected endpoint.
- Enforce tenant, project, and resource permissions consistently in the backend;
  UI restrictions alone are insufficient.
- Add security-relevant dependencies and configuration only after a review of
  necessity and maintenance risk.

## Data and Reliability

- Define database constraints and indexes according to documented data models
  and access patterns.
- Use transactions for operations that must succeed or fail atomically.
- Migrations must be reversible or include an explicit, tested rollout and
  rollback strategy.
- Preserve audit information required for synchronization and reporting.
- Avoid destructive updates and deletions unless the specification explicitly
  authorizes them.
- Use UTC internally for timestamps and apply display-timezone conversion in
  presentation code.
- Handle missing, duplicate, stale, and partial integration data explicitly.
- No silent data loss, partial success, or misleading success response is
  permitted.

## Frontend Principles

- Build accessible React interfaces with semantic HTML and keyboard support.
- Keep components focused and reuse established UI patterns.
- Manage server state through a consistent data-fetching approach.
- Present loading, empty, permission-denied, validation, and failure states
  clearly.
- Do not put secrets or authorization decisions solely in frontend code.
- Avoid page or component-level hardcoding of tenant, project, or
  integration-specific values.
- Keep user-facing Jira and Confluence identifiers traceable to configuration
  and audit information where useful.

## Testing and Quality

- Write focused tests for new behavior and bug fixes.
- Cover normal behavior, validation failures, authorization failures,
  integration errors, retries, and idempotency.
- Test database migrations and data-access behavior with PostgreSQL 15.
- Use unit tests for domain logic and service behavior.
- Use integration tests for Express routes and database interactions.
- Mock external Jira/Confluence APIs in tests rather than depending on live
  services.
- Test frontend behavior at the component level and critical workflows through
  browser automation when available.
- Run the smallest relevant test suite before completing a task, then escalate
  to broader tests for cross-cutting changes.
- Do not add passing tests that restate implementation details or test constants
  instead of observable behavior.

## API and Error Handling

- Use RESTful resource naming and appropriate HTTP methods and status codes.
- Validate request bodies and query parameters before processing.
- Define pagination and filtering behavior for collection endpoints.
- Keep API responses stable and versioned only when a compatibility requirement
  is documented.
- Log failures with a correlation identifier when practical.
- Use consistent error fields, but do not expose sensitive internal data.
- Return partial-operation details only with a clearly documented contract.

## Development Workflow

For each feature or change:

1. Start with a specification that explains the requirement and success
   criteria.
2. Clarify ambiguous inputs, permissions, external mappings, and failure
   behavior.
3. Create a technical plan covering architecture, data, integrations, security,
   migrations, and tests.
4. Break the plan into small implementation tasks with explicit verification
   steps.
5. Implement in small, reviewable changes.
6. Run relevant automated checks and document manual verification when needed.
7. Update directly related documentation and configuration examples.

Specifications and plans must state assumptions and open decisions rather than
inventing requirements.

## Review Standard

No change is complete until it:

- Matches the approved specification.
- Preserves existing behavior outside its stated scope.
- Includes appropriate tests.
- Handles external-service and database failures explicitly.
- Protects secrets and sensitive project data.
- Uses supported technology versions and project conventions.
- Includes required migrations or configuration changes.
- Has observable verification for its acceptance criteria.
