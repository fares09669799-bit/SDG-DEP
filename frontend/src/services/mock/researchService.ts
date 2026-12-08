import {
  DEMO_AAM_DECISIONS,
  DEMO_AAM_WEIGHTS,
  DEMO_APPROVALS,
  DEMO_AUDIT_LOGS,
  DEMO_DATASET_VERSIONS,
  DEMO_DATA_SOURCES,
  DEMO_EXPERIMENTS,
  DEMO_FORECAST_PATHS,
  DEMO_HORIZON_SUMMARIES,
  DEMO_MODEL_REGISTRY,
  DEMO_QUALITY_METRICS,
  DEMO_RECENT_ACTIVITIES,
  DEMO_REGIME_TIMELINE,
  DEMO_REPORTS,
  DEMO_SERIES_DATA,
} from './dataFactory';
import type { HorizonKey } from '../../types/domain';

/**
 * Local Mock Research Service (Phase 1)
 * Intentionally separated from src/services/api/client.ts.
 * All returned records represent DEMO placeholders only.
 */
export const mockResearchService = {
  async getDashboardOverview() {
    return {
      series: DEMO_SERIES_DATA,
      horizons: DEMO_HORIZON_SUMMARIES,
      aamWeights: DEMO_AAM_WEIGHTS,
      latestDecision: DEMO_AAM_DECISIONS[0],
      models: DEMO_MODEL_REGISTRY,
      activities: DEMO_RECENT_ACTIVITIES,
      regimeLatest: DEMO_REGIME_TIMELINE[DEMO_REGIME_TIMELINE.length - 1],
    };
  },

  async getDataCenterBundle() {
    return {
      sources: DEMO_DATA_SOURCES,
      versions: DEMO_DATASET_VERSIONS,
      observations: DEMO_SERIES_DATA,
    };
  },

  async getDataQualityMetrics() {
    return DEMO_QUALITY_METRICS;
  },

  async getAAMBundle() {
    return {
      weights: DEMO_AAM_WEIGHTS,
      decisions: DEMO_AAM_DECISIONS,
      models: DEMO_MODEL_REGISTRY.filter((m) => m.status === 'APPROVED'),
      regimeLatest: DEMO_REGIME_TIMELINE[DEMO_REGIME_TIMELINE.length - 1],
    };
  },

  async getModelRegistry() {
    return DEMO_MODEL_REGISTRY;
  },

  async getPredictionBundle(horizon: HorizonKey) {
    return {
      summaries: DEMO_HORIZON_SUMMARIES,
      series: DEMO_FORECAST_PATHS[horizon],
      contributions: DEMO_AAM_WEIGHTS,
      latestDecision: DEMO_AAM_DECISIONS[0],
    };
  },

  async getRegimesTimeline() {
    return DEMO_REGIME_TIMELINE;
  },

  async getExperiments() {
    return DEMO_EXPERIMENTS;
  },

  async getApprovals() {
    return DEMO_APPROVALS;
  },

  async getAuditEvents() {
    return DEMO_AUDIT_LOGS;
  },

  async getResearchReports() {
    return DEMO_REPORTS;
  },
};
