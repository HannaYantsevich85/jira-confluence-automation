# Create Test Case

Create a clear, executable test case from the supplied requirement or scenario.

- Define one primary objective and keep one test case focused on one behavior.
- Use only facts confirmed by the requirement, implementation, or existing tests.
- State prerequisites, test data, preconditions, and required environment explicitly.
- Use numbered, actionable steps written in imperative form.
- Include expected results for every test step where outcomes differ.
- Identify the pass, fail, and, if applicable, blocked criteria.
- Use test data that is realistic, isolated, and free of secrets or personal data.
- Include the confirmed application or test-system URL the user must follow.
- If a URL is not known, show `URL: Not provided` and mark it as missing information; do not invent or infer a URL.
- Add positive, negative, boundary, and alternate-flow coverage only when relevant.
- Avoid implementation details unless they are observable and part of the acceptance criteria.
- Mark assumptions or missing information explicitly; do not invent requirements.

## Output format

1. `Test Case: <concise title>`
2. `URL`
3. `Objective`
4. `Preconditions`
5. `Test Data`
6. `Steps`
7. `Expected Results`
8. `Pass/Fail Criteria`
