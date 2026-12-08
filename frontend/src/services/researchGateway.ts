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

export interface VintageDiffResponse {
  vintageA: string;
  vintageB: string;
  observedDeltaPct: number;
  estimatedDeltaPct: number;
  revisedCountDelta: number;
  readinessA: string;
  readinessB: string;
  recordChanges: Array<{
    date: string;
    changeType: string;
    parallelA: number | null;
    parallelB: number | null;
  }>;
}

export interface ReadinessGateResponse {
  overallStatus: 'pass' | 'warning' | 'blocked';
  criticalBlockedCount: number;
  warningCount: number;
  nonCriticalBlockedCount: number;
  canRunForecast: boolean;
}

function isApiMode(): boolean {
  return usePlatformStore.getState().dataSourceMode === 'api';
}

/**
 * Clean Phase 3 gateway routing between local mock mode and FastAPI backend.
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

  async getReadinessGate(): Promise<ReadinessGateResponse> {
    if (isApiMode()) {
      return apiRequest<ReadinessGateResponse>('/data/readiness');
    }
    return {
      overallStatus: 'warning',
      criticalBlockedCount: 0,
      warningCount: 1,
      nonCriticalBlockedCount: 1,
      canRunForecast: true,
    };
  },

  async getVintageDiff(vintageA: string, vintageB: string): Promise<VintageDiffResponse> {
    if (isApiMode()) {
      const qs = new URLSearchParams({ vintageA, vintageB }).toString();
      return apiRequest<VintageDiffResponse>(`/data/vintages/diff?${qs}`);
    }
    return {
      vintageA,
      vintageB,
      observedDeltaPct: 3.5,
      estimatedDeltaPct: -3.3,
      revisedCountDelta: 2,
      readinessA: 'warning',
      readinessB: 'pass',
      recordChanges: [],
    };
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

  async runForecast(payload: {
    horizon: HorizonKey;
    vintageId: string;
    overrideShockPct: number;
  }): Promise<{ runId: string; warningStatus: string; manifestHash: string }> {
    return apiRequest<{ runId: string; warningStatus: string; manifestHash: string }>(
      '/predictions/run',
      { method: 'POST', body: payload },
    );
  },

  async getRegimesTimeline(): Promise<RegimeTimelinePoint[]> {
    if (isApiMode()) {
      return apiRequest<RegimeTimelinePoint[]>('/regimes/timeline');
    }
    return mockResearchService.getRegimesTimeline();
  },

  async recomputeRegime(): Promise<{ dominantRegime: string; pressureProb: number; shockProb: number }> {
    return apiRequest<{ dominantRegime: string; pressureProb: number; shockProb: number }>(
      '/regimes/recompute',
      { method: 'POST' },
    );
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
    return apiRequest<ApprovalRequestItem>(`/experiments/${expId}/submit`, {
      method: 'POST',
    });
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

  async createReportDraft(payload: {
    titleAr: string;
    titleEn: string;
    type: 'periodic' | 'early_warning' | 'regime_brief';
    vintageId: string;
  }): Promise<ResearchReportItem> {
    return apiRequest<ResearchReportItem>('/reports', {
      method: 'POST',
      body: payload,
    });
  },

  async submitReport(reportId: string): Promise<ApprovalRequestItem> {
    return apiRequest<ApprovalRequestItem>(`/reports/${reportId}/submit`, {
      method: 'POST',
    });
  },

  async getReportManifest(reportId: string): Promise<Record<string, unknown>> {
    return apiRequest<Record<string, unknown>>(`/reports/${reportId}/manifest`);
  },

  async loginResearcher(payload: { email: string; password: string }): Promise<{
    accessToken: string;
    tokenType: string;
    user: { id: string; email: string; fullName: string; role: 'principal' | 'analyst' | 'viewer' };
  }> {
    return apiRequest('/auth/login', { method: 'POST', body: payload });
  },

  async ingestDatasetBatch(payload: {
    sourceCode: string;
    defaultEpistemic: 'observed' | 'estimated' | 'derived' | 'revised';
    csvText: string;
  }): Promise<{
    vintageId: string;
    sourceCode: string;
    insertedCount: number;
    revisedCount: number;
    readinessStatus: string;
    manifestHash: string;
  }> {
    return apiRequest('/data/ingest', { method: 'POST', body: payload });
  },

  async getEconomicAnalytics(): Promise<{
    latestSpreadPct: number;
    avgSpreadPct: number;
    parallelVolatilityPct: number;
    officialParallelCorrelation: number;
    periodMetrics: Array<{
      date: string;
      officialRate: number;
      parallelRate: number;
      spreadPct: number;
      parallelMomentumPct: number;
      epistemic: 'observed' | 'estimated' | 'derived' | 'revised';
    }>;
    confirmedEvents: Array<{
      date: string;
      eventNote: string;
      spreadPct: number;
      epistemic: 'observed' | 'estimated' | 'derived' | 'revised';
    }>;
  }> {
    if (isApiMode()) {
      return apiRequest('/economics/analytics');
    }
    return {
      latestSpreadPct: 31.7,
      avgSpreadPct: 26.2,
      parallelVolatilityPct: 1.62,
      officialParallelCorrelation: 0.994,
      periodMetrics: [],
      confirmedEvents: [],
    };
  },

  async runSandboxScenario(payload: {
    horizon: HorizonKey;
    shockPct: number;
    templateId?: string;
  }): Promise<{
    isolated: boolean;
    horizon: string;
    shockPct: number;
    baselineMedian: number;
    stressedMedian: number;
    impactDeltaPct: number;
  }> {
    return apiRequest('/predictions/sandbox', { method: 'POST', body: payload });
  },

  async getBacktestReplay(horizon: HorizonKey): Promise<{
    horizon: string;
    mae: number;
    rmse: number;
    points: Array<{
      date: string;
      actualRate: number;
      predictedRate: number;
      error: number;
      epistemic: string;
    }>;
  }> {
    if (isApiMode()) {
      return apiRequest(`/predictions/${horizon}/backtest`);
    }
    return { horizon, mae: 1.8, rmse: 2.1, points: [] };
  },

  async getWarningThresholds(): Promise<
    Array<{
      id: string;
      horizon: string;
      thresholdPct: number;
      maturity: 'validated' | 'experimental';
      demoHitRate: number;
      demoFalseAlarmRate: number;
      approvedBy: string | null;
      notesEn: string;
    }>
  > {
    if (isApiMode()) {
      return apiRequest('/warnings/thresholds');
    }
    return [];
  },

  async proposeWarningThreshold(payload: {
    horizon: HorizonKey;
    thresholdPct: number;
    notesEn: string;
  }): Promise<{ thresholdId: string; maturity: string; approvalRequestId: string }> {
    return apiRequest('/warnings/thresholds', { method: 'POST', body: payload });
  },

  async exportReport(
    reportId: string,
    format: 'markdown' | 'latex',
  ): Promise<{ format: string; filename: string; content: string }> {
    return apiRequest(`/reports/${reportId}/export?format=${format}`);
  },

  async getSupabaseStatus(): Promise<{
    projectRef: string;
    configured: boolean;
    supabaseUrl: string;
    databaseEngine: string;
    alignedSchemas: string[];
  }> {
    if (isApiMode()) {
      return apiRequest('/system/supabase-status');
    }
    return {
      projectRef: 'ridgevvxlgtequajttjx',
      configured: false,
      supabaseUrl: 'https://ridgevvxlgtequajttjx.supabase.co',
      databaseEngine: 'mock',
      alignedSchemas: ['economy', 'ingestion', 'market', 'ml', 'platform', 'quality'],
    };
  },
};
