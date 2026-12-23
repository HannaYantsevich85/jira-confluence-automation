export function resolveDashboard(payload = {}) {
  return {
    status: "configuration_required",
    refreshStatus: "not_loaded",
    refreshTimestamp: null,
    filters: {},
    kpis: {},
    table: [],
    trends: [],
    warnings: [
      {
        code: "configuration_required",
        message: "Jira dashboard configuration is not implemented yet."
      }
    ],
    payload
  };
}