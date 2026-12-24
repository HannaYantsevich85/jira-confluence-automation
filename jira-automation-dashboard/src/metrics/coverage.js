const KNOWN_STATUSES = new Set([
  'Automated',
  'Not automated',
  'Not a candidate for automation',
]);

const TARGET = 0.99;

function normalizeId(testCaseId) {
  if (typeof testCaseId !== 'string') {
    return null;
  }

  const normalized = testCaseId.trim();
  return normalized === '' ? null : normalized;
}

function normalizeStatus(automationStatus) {
  if (typeof automationStatus !== 'string') {
    return { kind: 'missing', value: null };
  }

  const normalized = automationStatus.trim();
  if (normalized === '') {
    return { kind: 'missing', value: null };
  }
  if (!KNOWN_STATUSES.has(normalized)) {
    return { kind: 'unrecognized', value: normalized };
  }

  return { kind: 'recognized', value: normalized };
}

function dataIssue(code, testCaseId, details = {}) {
  const issue = { code, testCaseId, ...details };

  if (code === 'missing-test-case-id') {
    issue.type = 'missing-id';
  } else if (code === 'missing-status') {
    issue.type = 'missing-status';
  } else if (code === 'unrecognized-status') {
    issue.type = 'unrecognized-status';
  } else if (code === 'conflicting-statuses') {
    issue.type = 'conflicting-statuses';
  }

  return issue;
}

export function calculateCoverage(testCases) {
  const cases = Array.isArray(testCases) ? testCases : [];
  const dataIssues = [];
  const byId = new Map();

  for (let index = 0; index < cases.length; index += 1) {
    const testCase = cases[index] && typeof cases[index] === 'object'
      ? cases[index]
      : {};
    const testCaseId = normalizeId(testCase.testCaseId);

    if (testCaseId === null) {
      dataIssues.push(dataIssue('missing-test-case-id', null, { index }));
      continue;
    }

    const status = normalizeStatus(testCase.automationStatus);
    if (!byId.has(testCaseId)) {
      byId.set(testCaseId, new Set());
    }
    byId.get(testCaseId).add(
      status.kind === 'missing'
        ? null
        : `${status.kind}:${status.value}`,
    );
  }

  let eligibleAutomated = 0;
  let eligibleNotAutomated = 0;

  for (const [testCaseId, statuses] of byId) {
    const missingStatus = [...statuses].some((status) => status === null);
    const unrecognizedStatuses = [...statuses]
      .filter((status) => typeof status === 'string' && status.startsWith('unrecognized:'))
      .map((status) => status.slice('unrecognized:'.length));

    if (missingStatus) {
      dataIssues.push(dataIssue('missing-status', testCaseId));
    }
    if (unrecognizedStatuses.length > 0) {
      dataIssues.push(dataIssue('unrecognized-status', testCaseId, {
        statuses: [...new Set(unrecognizedStatuses)],
      }));
    }
    if (statuses.size > 1) {
      dataIssues.push(dataIssue('conflicting-statuses', testCaseId, {
        statuses: [...statuses].map((status) => (
          status === null ? null : status.slice(status.indexOf(':') + 1)
        )),
      }));
      continue;
    }

    const [status] = statuses;
    if (status === 'recognized:Automated') {
      eligibleAutomated += 1;
    } else if (status === 'recognized:Not automated') {
      eligibleNotAutomated += 1;
    }
  }

  const eligibleDenominator = eligibleAutomated + eligibleNotAutomated;
  const eligibleRatio = eligibleDenominator === 0
    ? null
    : eligibleAutomated / eligibleDenominator;
  const allTestsAutomated = [...byId.values()].filter(
    (statuses) => statuses.size === 1 && statuses.has('recognized:Automated'),
  ).length;
  const allTestsDenominator = byId.size;
  const allTestsRatio = allTestsDenominator === 0
    ? null
    : allTestsAutomated / allTestsDenominator;

  return {
    eligible: {
      automated: eligibleAutomated,
      notAutomated: eligibleNotAutomated,
      denominator: eligibleDenominator,
      ratio: eligibleRatio,
      meetsTarget: eligibleRatio === null ? null : eligibleRatio >= TARGET,
    },
    allTests: {
      automated: allTestsAutomated,
      denominator: allTestsDenominator,
      ratio: allTestsRatio,
    },
    dataIssues,
  };
}

export default calculateCoverage;