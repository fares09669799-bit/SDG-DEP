import { usePlatformStore } from '../stores/usePlatformStore';
import type {
  AAMDecisionRecord,
  AAMWeightEntry,
  ActivityLogItem,
  ApprovalRequestItem,
  AuditEventItem,
  DataQualityMetric,
  DataSeriesPoint,
  DataSourceItem,
  DatasetVersionItem,
  ExperimentRun,
  ForecastHorizonSummary,
  ForecastSeriesPoint,
  HorizonKey,
  ModelRegistryEntry,
  RegimeTimelinePoint,
  ResearchReportItem,
} from '../types/domain';
import { apiRequest } from './api/client';
import { mockResearchService } from './mock/researchService';

export interface DashboardOverviewResponse {
  series: DataSeriesPoint[];
  horizons: ForecastHorizonSummary[];
  aamWeights: AAMWeightEntry[];
  latestDecision?: AAMDecisionRecord;
  models: ModelRegistryEntry[];
  activities: ActivityLogItem[];
  regimeLatest?: RegimeTimelinePoint;
}

export interface DataCenterBundleResponse {
  sources: DataSourceItem[];
  versions: DatasetVersionItem[];
  observations: DataSeriesPoint[];
}

export interface AAMBundleResponse {
  weights: AAMWeightEntry[];
  decisions: AAMDecisionRecord[];
  models: ModelRegistryEntry[];
  regimeLatest?: RegimeTimelinePoint;
}

export interface PredictionBundleResponse {
  summaries: ForecastHorizonSummary[];
  series: ForecastSeriesPoint[];
  contributions: AAMWeightEntry[];
  latestDecision?: AAMDecisionRecord;
}

function isApiMode(): boolean {
  return usePlatformStore.getState().dataSourceMode === 'api';
}

/**
 * Clean Phase 2 gateway routing between local mock mode and FastAPI backend.
 */
export const researchGateway = {
  async getDashboardOverview(): Promise<DashboardOverviewResponse> {
    if (isApiMode()) {
      return apiRequest<DashboardOverviewResponse>('/dashboard/overview');
    }
    return mockResearchService.getDashboardOverview();
  },

  async getDataCenterBundle(): Promise<DataCenterBundleResponse> {
    if (isApiMode()) {
      return apiRequest<DataCenterBundleResponse>('/data/bundle');
    }
    return mockResearchService.getDataCenterBundle();
  },

  async getDataQualityMetrics(): Promise<DataQualityMetric[]> {
    if (isApiMode()) {
      return apiRequest<DataQualityMetric[]>('/data/quality');
    }
    return mockResearchService.getDataQualityMetrics();
  },

  async getAAMBundle(): Promise<AAMBundleResponse> {
    if (isApiMode()) {
      return apiRequest<AAMBundleResponse>('/aam/overview');
    }
    return mockResearchService.getAAMBundle();
  },

  async recomputeAAM(payload: {
    horizon: HorizonKey;
    simulateHighDisagreement: boolean;
  }): Promise<AAMDecisionRecord> {
    if (isApiMode()) {
      return apiRequest<AAMDecisionRecord>('/aam/recompute', {
        method: 'POST',
        body: payload,
      });
    }
    return {
      runId: `AAM-MOCK-${Date.now().toString().slice(-4)}`,
      timestamp: 'DEMO Local Preview',
      horizon: payload.horizon,
      regimeNameAr: 'ضغط سيولة مرتفع (DEMO)',
      regimeNameEn: 'Elevated Liquidity Pressure (DEMO)',
      disagreementIndex: payload.simulateHighDisagreement ? 0.74 : 0.19,
      disagreementLevel: payload.simulateHighDisagreement ? 'high' : 'low',
      fallbackTriggered: payload.simulateHighDisagreement,
      fallbackReasonAr: payload.simulateHighDisagreement
        ? 'تم تفعيل وضع التحوط في المعاينة المحلية (DEMO).'
        : undefined,
      fallbackReasonEn: payload.simulateHighDisagreement
        ? 'Safe fallback simulated in local preview (DEMO).'
        : undefined,
      manifestHash: 'sha256:local-mock-preview',
    };
  },

  async getModelRegistry(): Promise<ModelRegistryEntry[]> {
    if (isApiMode()) {
      return apiRequest<ModelRegistryEntry[]>('/models');
    }
    return mockResearchService.getModelRegistry();
  },

  async getPredictionBundle(horizon: HorizonKey): Promise<PredictionBundleResponse> {
    if (isApiMode()) {
      return apiRequest<PredictionBundleResponse>(`/predictions/${horizon}`);
    }
    return mockResearchService.getPredictionBundle(horizon);
  },

  async getRegimesTimeline(): Promise<RegimeTimelinePoint[]> {
    if (isApiMode()) {
      return apiRequest<RegimeTimelinePoint[]>('/regimes/timeline');
    }
    return mockResearchService.getRegimesTimeline();
  },

  async getExperiments(): Promise<ExperimentRun[]> {
    if (isApiMode()) {
      return apiRequest<ExperimentRun[]>('/experiments');
    }
    return mockResearchService.getExperiments();
  },

  async createExperiment(payload: {
    name: string;
    family: 'Econometric' | 'Machine Learning' | 'Deep Hybrid';
    targetHorizon: HorizonKey;
  }): Promise<ExperimentRun> {
    if (isApiMode()) {
      return apiRequest<ExperimentRun>('/experiments', {
        method: 'POST',
        body: payload,
      });
    }
    return {
      id: `EXP-MOCK-${Date.now().toString().slice(-4)}`,
      name: payload.name,
      family: payload.family,
      targetHorizon: payload.targetHorizon,
      vintageId: usePlatformStore.getState().activeVintage,
      status: 'COMPLETED',
      demoErrorMetric: 1.85,
      submittedForApproval: false,
      author: 'Local Preview',
      createdAt: 'DEMO Local Preview',
    };
  },

  async submitExperimentForApproval(expId: string): Promise<ApprovalRequestItem> {
    if (isApiMode()) {
      return apiRequest<ApprovalRequestItem>(`/experiments/${expId}/submit`, {
        method: 'POST',
      });
    }
    throw new Error('Switch to FastAPI Backend Mode in Settings to persist approval submissions.');
  },

  async getApprovals(): Promise<ApprovalRequestItem[]> {
    if (isApiMode()) {
      return apiRequest<ApprovalRequestItem[]>('/approvals');
    }
    return mockResearchService.getApprovals();
  },

  async decideApproval(
    requestId: string,
    payload: { decision: 'APPROVED' | 'RETURNED' | 'REJECTED'; rationale: string },
  ): Promise<ApprovalRequestItem> {
    return apiRequest<ApprovalRequestItem>(`/approvals/${requestId}/decide`, {
      method: 'POST',
      body: payload,
    });
  },

  async getAuditEvents(): Promise<AuditEventItem[]> {
    if (isApiMode()) {
      return apiRequest<AuditEventItem[]>('/audit');
    }
    return mockResearchService.getAuditEvents();
  },

  async getResearchReports(): Promise<ResearchReportItem[]> {
    if (isApiMode()) {
      return apiRequest<ResearchReportItem[]>('/reports');
    }
    return mockResearchService.getResearchReports();
  },
};
