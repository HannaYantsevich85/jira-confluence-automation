import Resolver from "@forge/resolver";

const resolver = new Resolver();

resolver.define("resolveDashboard", ({ payload }) => ({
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
}));

export const handler = resolver.getDefinitions();