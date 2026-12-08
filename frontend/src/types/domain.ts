export type Locale = 'ar' | 'en';
export type ThemeMode = 'light' | 'dark';
export type UserRoleContext = 'principal' | 'analyst' | 'viewer';

export type EpistemicClass = 'observed' | 'estimated' | 'derived' | 'revised';
export type ThresholdMaturity = 'validated' | 'experimental';
export type HorizonKey = '7d' | '30d' | '90d' | '6-12m';

export type ModelGovernanceStatus =
  | 'APPROVED'
  | 'CANDIDATE'
  | 'EXPERIMENTAL'
  | 'SUSPENDED'
  | 'ARCHIVED';

export interface DataSeriesPoint {
  date: string;
  officialRate: number;
  parallelRate: number;
  spreadPct: number;
  epistemic: EpistemicClass;
  vintageId: string;
  eventNote?: string;
}

export interface DataSourceItem {
  id: string;
  nameAr: string;
  nameEn: string;
  category: 'official' | 'parallel' | 'macro' | 'events';
  frequency: 'daily' | 'weekly' | 'monthly' | 'event-driven';
  reliabilityTier: 'tier-1' | 'tier-2' | 'tier-3';
  lastUpdated: string;
  completenessPct: number;
  epistemicMix: EpistemicClass[];
  isDemo: true;
}

export interface DatasetVersionItem {
  vintageId: string;
  createdAt: string;
  observedPct: number;
  estimatedPct: number;
  derivedPct: number;
  revisedRecords: number;
  readinessStatus: 'pass' | 'warning' | 'blocked';
  notesAr: string;
  notesEn: string;
}

export interface DataQualityMetric {
  id: string;
  seriesNameAr: string;
  seriesNameEn: string;
  completenessPct: number;
  stalenessHours: number;
  imputationRatioPct: number;
  anomalyCount: number;
  readinessGate: 'pass' | 'warning' | 'blocked';
  lastChecked: string;
}

export interface ModelRegistryEntry {
  id: string;
  name: string;
  version: string;
  family: 'Econometric' | 'Machine Learning' | 'Deep Hybrid';
  status: ModelGovernanceStatus;
  aamEligible: boolean;
  horizons: HorizonKey[];
  demoBacktestRmse: number;
  demoCalibrationScore: number;
  approvedBy?: string;
  approvedAt?: string;
  limitationsAr: string;
  limitationsEn: string;
}

export interface AAMWeightEntry {
  modelId: string;
  modelName: string;
  version: string;
  weight: number;
  minBound: number;
  maxBound: number;
  contributionDeltaPct: number;
  rationaleAr: string;
  rationaleEn: string;
}

export interface AAMDecisionRecord {
  runId: string;
  timestamp: string;
  horizon: HorizonKey;
  regimeNameAr: string;
  regimeNameEn: string;
  disagreementIndex: number;
  disagreementLevel: 'low' | 'moderate' | 'high';
  fallbackTriggered: boolean;
  fallbackReasonAr?: string;
  fallbackReasonEn?: string;
  manifestHash: string;
}

export interface ForecastHorizonSummary {
  horizon: HorizonKey;
  isExploratory: boolean;
  demoMedianRate: number;
  demoLower80: number;
  demoUpper80: number;
  demoLower95: number;
  demoUpper95: number;
  devaluationRiskPct: number;
  warningStatus: 'normal' | 'elevated' | 'severe';
  thresholdMaturity: ThresholdMaturity;
}

export interface ForecastSeriesPoint {
  stepLabel: string;
  kind: 'historical' | 'forecast';
  epistemic: EpistemicClass;
  historicalRate?: number;
  demoMedian?: number;
  demoInterval80?: [number, number];
  demoInterval95?: [number, number];
}

export interface RegimeTimelinePoint {
  period: string;
  calmProb: number;
  pressureProb: number;
  shockProb: number;
  dominantRegime: 'calm' | 'pressure' | 'shock';
  confirmedEventAr?: string;
  confirmedEventEn?: string;
}

export interface ExperimentRun {
  id: string;
  name: string;
  family: string;
  targetHorizon: HorizonKey;
  vintageId: string;
  status: 'COMPLETED' | 'RUNNING' | 'FAILED' | 'SUBMITTED';
  demoErrorMetric: number;
  submittedForApproval: boolean;
  author: string;
  createdAt: string;
}

export interface ApprovalRequestItem {
  id: string;
  type: 'MODEL_PROMOTION' | 'THRESHOLD_VALIDATION' | 'AAM_POLICY' | 'REPORT_PUBLICATION';
  titleAr: string;
  titleEn: string;
  targetRef: string;
  submittedBy: string;
  submittedAt: string;
  status: 'PENDING' | 'APPROVED' | 'RETURNED' | 'REJECTED';
  checklistCompleted: boolean;
  summaryAr: string;
  summaryEn: string;
}

export interface AuditEventItem {
  id: string;
  timestamp: string;
  actor: string;
  actorRole: UserRoleContext;
  actionType: string;
  targetArtifact: string;
  vintageId: string;
  manifestHash: string;
  integrityVerified: boolean;
}

export interface ResearchReportItem {
  id: string;
  titleAr: string;
  titleEn: string;
  type: 'periodic' | 'early_warning' | 'regime_brief';
  status: 'PUBLISHED' | 'IN_REVIEW' | 'DRAFT';
  author: string;
  approvedBy?: string;
  publishedAt: string;
  vintageId: string;
  manifestHash: string;
}

export interface ActivityLogItem {
  id: string;
  timestamp: string;
  actor: string;
  messageAr: string;
  messageEn: string;
  route: string;
}
