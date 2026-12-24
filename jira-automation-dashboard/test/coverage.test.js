import test from 'node:test';
import assert from 'node:assert/strict';

import calculateCoverage, {
  calculateCoverage as namedCalculateCoverage,
} from '../src/metrics/coverage.js';

test('exports the coverage calculator as named and default exports', () => {
  assert.equal(namedCalculateCoverage, calculateCoverage);
});

test('counts all three known statuses and calculates both ratios', () => {
  const result = calculateCoverage([
    { testCaseId: 'TC-1', automationStatus: 'Automated' },
    { testCaseId: 'TC-2', automationStatus: 'Not automated' },
    { testCaseId: 'TC-3', automationStatus: 'Not a candidate for automation' },
  ]);

  assert.deepEqual(result.eligible, {
    automated: 1,
    notAutomated: 1,
    denominator: 2,
    ratio: 0.5,
    meetsTarget: false,
  });
  assert.deepEqual(result.allTests, {
    automated: 1,
    denominator: 3,
    ratio: 1 / 3,
  });
  assert.deepEqual(result.dataIssues, []);
});

test('deduplicates repeated IDs and ignores repeated status inconsistencies', () => {
  const result = calculateCoverage([
    { testCaseId: 'TC-1', automationStatus: 'Automated' },
    { testCaseId: ' TC-1 ', automationStatus: 'Automated' },
  ]);

  assert.equal(result.eligible.denominator, 1);
  assert.equal(result.eligible.automated, 1);
  assert.equal(result.allTests.denominator, 1);
  assert.equal(result.allTests.automated, 1);
  assert.equal(result.dataIssues.length, 0);
});

test('reports conflicting duplicate statuses and excludes them from eligible coverage', () => {
  const result = calculateCoverage([
    { testCaseId: 'TC-1', automationStatus: 'Automated' },
    { testCaseId: 'TC-1', automationStatus: 'Not automated' },
  ]);

  assert.equal(result.eligible.automated, 0);
  assert.equal(result.eligible.notAutomated, 0);
  assert.equal(result.eligible.denominator, 0);
  assert.equal(result.eligible.ratio, null);
  assert.equal(result.eligible.meetsTarget, null);
  assert.equal(result.allTests.denominator, 1);
  assert.equal(result.allTests.automated, 0);
  assert.equal(result.allTests.ratio, 0);
  assert.equal(result.dataIssues.filter((issue) => (
    issue.code === 'conflicting-statuses'
  )).length, 1);
});

test('reports missing and unrecognized values and includes them in all-test denominator', () => {
  const result = calculateCoverage([
    { testCaseId: 'TC-1' },
    { testCaseId: 'TC-2', automationStatus: 'Unknown' },
    { testCaseId: 'TC-3', automationStatus: '' },
    { testCaseId: null, automationStatus: 'Automated' },
    { testCaseId: '   ', automationStatus: 'Automated' },
  ]);

  assert.equal(result.eligible.denominator, 0);
  assert.equal(result.eligible.ratio, null);
  assert.equal(result.allTests.denominator, 3);
  assert.equal(result.allTests.automated, 0);
  assert.equal(result.allTests.ratio, 0);
  assert.equal(result.dataIssues.filter((issue) => (
    issue.code === 'missing-test-case-id'
  )).length, 2);
  assert.equal(result.dataIssues.filter((issue) => (
    issue.code === 'missing-status'
  )).length, 2);
  assert.equal(result.dataIssues.filter((issue) => (
    issue.code === 'unrecognized-status'
  )).length, 1);
});

test('returns zero ratios and null targets for zero denominators', () => {
  const result = calculateCoverage([]);

  assert.equal(result.eligible.denominator, 0);
  assert.equal(result.eligible.ratio, null);
  assert.equal(result.eligible.meetsTarget, null);
  assert.equal(result.allTests.denominator, 0);
  assert.equal(result.allTests.ratio, null);
  assert.deepEqual(result.dataIssues, []);
});

test('meets the 99 percent target only at or above 99 percent', () => {
  const below = calculateCoverage([
    { testCaseId: 'TC-1', automationStatus: 'Automated' },
    { testCaseId: 'TC-2', automationStatus: 'Not automated' },
  ]);
  const at = calculateCoverage(
    Array.from({ length: 100 }, (_, index) => ({
      testCaseId: `TC-${index}`,
      automationStatus: index < 99 ? 'Automated' : 'Not automated',
    })),
  );
  const above = calculateCoverage([
    { testCaseId: 'TC-1', automationStatus: 'Automated' },
  ]);

  assert.equal(below.eligible.meetsTarget, false);
  assert.equal(at.eligible.meetsTarget, true);
  assert.equal(above.eligible.meetsTarget, true);
});
