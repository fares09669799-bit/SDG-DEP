from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

EpistemicClass = Literal["observed", "estimated", "derived", "revised"]
ThresholdMaturity = Literal["validated", "experimental"]
HorizonKey = Literal["7d", "30d", "90d", "6-12m"]
ModelGovernanceStatus = Literal["APPROVED", "CANDIDATE", "EXPERIMENTAL", "SUSPENDED", "ARCHIVED"]
ApprovalStatus = Literal["PENDING", "APPROVED", "RETURNED", "REJECTED"]


class CamelModel(BaseModel):
    model_config = ConfigDict(populate_by_name=True)


class DataSeriesPointDTO(CamelModel):
    date: str
    officialRate: float
    parallelRate: float
    spreadPct: float
    epistemic: EpistemicClass
    vintageId: str
    eventNote: str | None = None


class DataSourceItemDTO(CamelModel):
    id: str
    nameAr: str
    nameEn: str
    category: Literal["official", "parallel", "macro", "events"]
    frequency: Literal["daily", "weekly", "monthly", "event-driven"]
    reliabilityTier: Literal["tier-1", "tier-2", "tier-3"]
    lastUpdated: str
    completenessPct: float
    epistemicMix: list[EpistemicClass]
    isDemo: bool = True


class DatasetVersionItemDTO(CamelModel):
    vintageId: str
    createdAt: str
    observedPct: float
    estimatedPct: float
    derivedPct: float
    revisedRecords: int
    readinessStatus: Literal["pass", "warning", "blocked"]
    notesAr: str
    notesEn: str


class DataQualityMetricDTO(CamelModel):
    id: str
    seriesNameAr: str
    seriesNameEn: str
    completenessPct: float
    stalenessHours: int
    imputationRatioPct: float
    anomalyCount: int
    readinessGate: Literal["pass", "warning", "blocked"]
    lastChecked: str


class ModelRegistryEntryDTO(CamelModel):
    id: str
    name: str
    version: str
    family: Literal["Econometric", "Machine Learning", "Deep Hybrid"]
    status: ModelGovernanceStatus
    aamEligible: bool
    horizons: list[HorizonKey]
    demoBacktestRmse: float
    demoCalibrationScore: float
    approvedBy: str | None = None
    approvedAt: str | None = None
    limitationsAr: str
    limitationsEn: str


class AAMWeightEntryDTO(CamelModel):
    modelId: str
    modelName: str
    version: str
    weight: float
    minBound: float
    maxBound: float
    contributionDeltaPct: float
    rationaleAr: str
    rationaleEn: str


class AAMDecisionRecordDTO(CamelModel):
    runId: str
    timestamp: str
    horizon: HorizonKey
    regimeNameAr: str
    regimeNameEn: str
    disagreementIndex: float
    disagreementLevel: Literal["low", "moderate", "high"]
    fallbackTriggered: bool
    fallbackReasonAr: str | None = None
    fallbackReasonEn: str | None = None
    manifestHash: str


class ForecastHorizonSummaryDTO(CamelModel):
    horizon: HorizonKey
    isExploratory: bool
    demoMedianRate: float
    demoLower80: float
    demoUpper80: float
    demoLower95: float
    demoUpper95: float
    devaluationRiskPct: float
    warningStatus: Literal["normal", "elevated", "severe"]
    thresholdMaturity: ThresholdMaturity


class ForecastSeriesPointDTO(CamelModel):
    stepLabel: str
    kind: Literal["historical", "forecast"]
    epistemic: EpistemicClass
    historicalRate: float | None = None
    demoMedian: float | None = None
    demoInterval80: list[float] | None = None
    demoInterval95: list[float] | None = None


class RegimeTimelinePointDTO(CamelModel):
    period: str
    calmProb: float
    pressureProb: float
    shockProb: float
    dominantRegime: Literal["calm", "pressure", "shock"]
    confirmedEventAr: str | None = None
    confirmedEventEn: str | None = None


class ExperimentRunDTO(CamelModel):
    id: str
    name: str
    family: str
    targetHorizon: HorizonKey
    vintageId: str
    status: Literal["COMPLETED", "RUNNING", "FAILED", "SUBMITTED"]
    demoErrorMetric: float
    submittedForApproval: bool
    author: str
    createdAt: str


class ApprovalRequestItemDTO(CamelModel):
    id: str
    type: Literal["MODEL_PROMOTION", "THRESHOLD_VALIDATION", "AAM_POLICY", "REPORT_PUBLICATION"]
    titleAr: str
    titleEn: str
    targetRef: str
    submittedBy: str
    submittedAt: str
    status: ApprovalStatus
    checklistCompleted: bool
    summaryAr: str
    summaryEn: str
    decisionRationale: str | None = None
    reviewedBy: str | None = None
    reviewedAt: str | None = None


class AuditEventItemDTO(CamelModel):
    id: str
    timestamp: str
    actor: str
    actorRole: Literal["principal", "analyst", "viewer"]
    actionType: str
    targetArtifact: str
    vintageId: str
    manifestHash: str
    integrityVerified: bool


class ResearchReportItemDTO(CamelModel):
    id: str
    titleAr: str
    titleEn: str
    type: Literal["periodic", "early_warning", "regime_brief"]
    status: Literal["PUBLISHED", "IN_REVIEW", "DRAFT"]
    author: str
    approvedBy: str | None = None
    publishedAt: str
    vintageId: str
    manifestHash: str


class ActivityLogItemDTO(CamelModel):
    id: str
    timestamp: str
    actor: str
    messageAr: str
    messageEn: str
    route: str


class ApprovalDecisionPayload(BaseModel):
    decision: Literal["APPROVED", "RETURNED", "REJECTED"]
    rationale: str = Field(..., min_length=5, max_length=1000)


class AAMRecomputePayload(BaseModel):
    horizon: HorizonKey = "30d"
    requestedWeights: dict[str, float] | None = None
    simulateHighDisagreement: bool = False


class ExperimentCreatePayload(BaseModel):
    name: str = Field(..., min_length=3, max_length=120)
    family: Literal["Econometric", "Machine Learning", "Deep Hybrid"]
    targetHorizon: HorizonKey
    vintageId: str = "VINTAGE-DEMO-2026-12-08"


class ConfirmedEventCreatePayload(BaseModel):
    date: str = Field(..., min_length=4, max_length=32)
    officialRate: float = Field(..., gt=0)
    parallelRate: float = Field(..., gt=0)
    epistemic: EpistemicClass = "observed"
    vintageId: str = "VINTAGE-DEMO-2026-12-08"
    eventNote: str = Field(..., min_length=3, max_length=500)


class VintageCreatePayload(BaseModel):
    notesAr: str = Field(..., min_length=3, max_length=400)
    notesEn: str = Field(..., min_length=3, max_length=400)


class ForecastRunPayload(BaseModel):
    horizon: HorizonKey = "30d"
    vintageId: str = "VINTAGE-DEMO-2026-12-08"
    overrideShockPct: float = Field(default=0.0, ge=-50.0, le=100.0)


class ReportCreatePayload(BaseModel):
    titleAr: str = Field(..., min_length=3, max_length=240)
    titleEn: str = Field(..., min_length=3, max_length=240)
    type: Literal["periodic", "early_warning", "regime_brief"] = "periodic"
    vintageId: str = "VINTAGE-DEMO-2026-12-08"
