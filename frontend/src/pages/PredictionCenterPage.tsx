import { useQuery } from '@tanstack/react-query';
import { AlertCircle } from 'lucide-react';
import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { ForecastFanChart } from '../components/charts/ForecastFanChart';
import { MaturityBadge } from '../components/common/EpistemicBadge';
import { PageHeader } from '../components/common/PageHeader';
import { Panel } from '../components/common/Panel';
import { StatusBadge } from '../components/common/StatusBadge';
import { researchGateway } from '../services/researchGateway';
import { usePlatformStore } from '../stores/usePlatformStore';
import type { HorizonKey } from '../types/domain';

const HORIZONS: { key: HorizonKey; label: string }[] = [
  { key: '7d', label: '7 Days' },
  { key: '30d', label: '30 Days' },
  { key: '90d', label: '90 Days' },
  { key: '6-12m', label: '6–12 Months (Exploratory)' },
];

export function PredictionCenterPage() {
  const { t } = useTranslation();
  const dataSourceMode = usePlatformStore((s) => s.dataSourceMode);
  const [selectedHorizon, setSelectedHorizon] = useState<HorizonKey>('30d');

  const { data } = useQuery({
    queryKey: ['predictions', selectedHorizon, dataSourceMode],
    queryFn: () => researchGateway.getPredictionBundle(selectedHorizon),
  });

  const activeSummary = data?.summaries.find((s) => s.horizon === selectedHorizon);

  return (
    <div className="space-y-6">
      <PageHeader
        title={t('predictions.title')}
        subtitle={t('predictions.subtitle')}
        actions={
          <div className="flex flex-wrap gap-1.5">
            {HORIZONS.map((h) => (
              <button
                key={h.key}
                type="button"
                onClick={() => setSelectedHorizon(h.key)}
                className={`rounded border px-2.5 py-1 text-xs font-medium transition-colors ${
                  selectedHorizon === h.key
                    ? 'border-brand bg-brand text-white dark:border-brand-dark dark:bg-brand-dark dark:text-canvas-dark'
                    : 'border-border-light bg-surface-light hover:bg-subtle-light dark:border-border-dark dark:bg-surface-dark dark:hover:bg-subtle-dark'
                }`}
              >
                {h.label}
              </button>
            ))}
          </div>
        }
      />

      {selectedHorizon === '6-12m' ? (
        <div className="experimental-hatch flex items-start gap-2 rounded-md border border-orange-500/50 p-3 text-xs text-orange-950 dark:text-orange-200">
          <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
          <span className="font-medium">{t('predictions.exploratoryWarning')}</span>
        </div>
      ) : null}

      <Panel
        title={t('predictions.forecastChartTitle')}
        provenance="No actual forecasts generated in Phase 1 — DEMO interval placeholders only"
      >
        {data ? (
          <ForecastFanChart data={data.series} isExploratory={selectedHorizon === '6-12m'} />
        ) : null}
      </Panel>

      <div className="grid gap-6 lg:grid-cols-2">
        <Panel
          title={t('predictions.contributionsTitle')}
          provenance="Approved AAM pool contributions (DEMO)"
        >
          <div className="space-y-2.5 text-xs">
            {data?.contributions.map((c) => (
              <div
                key={c.modelId}
                className="flex items-center justify-between rounded border border-border-light p-2.5 dark:border-border-dark"
              >
                <div>
                  <div className="font-medium">{c.modelName}</div>
                  <div className="font-mono text-[11px] text-muted-light dark:text-muted-dark">
                    Weight {(c.weight * 100).toFixed(0)}%
                  </div>
                </div>
                <span className="font-mono font-semibold tabular-nums">
                  +{c.contributionDeltaPct}% (DEMO)
                </span>
              </div>
            ))}
          </div>
        </Panel>

        <Panel
          title={t('predictions.warningStatusTitle')}
          provenance="Experimental thresholds are never presented as scientifically validated"
        >
          {activeSummary ? (
            <div className="space-y-3 text-xs">
              <div className="flex items-center justify-between">
                <span>Selected Horizon</span>
                <span className="font-mono font-semibold">{activeSummary.horizon}</span>
              </div>
              <div className="flex items-center justify-between">
                <span>Severe Devaluation Risk (DEMO)</span>
                <StatusBadge
                  label={`${activeSummary.devaluationRiskPct.toFixed(1)}% (${t(`common.status.${activeSummary.warningStatus}`)})`}
                  tone={
                    activeSummary.warningStatus === 'severe'
                      ? 'danger'
                      : activeSummary.warningStatus === 'elevated'
                        ? 'warning'
                        : 'success'
                  }
                />
              </div>
              <div className="flex items-center justify-between">
                <span>80% Uncertainty Band (DEMO)</span>
                <span className="font-mono tabular-nums" dir="ltr">
                  [{activeSummary.demoLower80} – {activeSummary.demoUpper80}]
                </span>
              </div>
              <div className="flex items-center justify-between">
                <span>95% Uncertainty Band (DEMO)</span>
                <span className="font-mono tabular-nums" dir="ltr">
                  [{activeSummary.demoLower95} – {activeSummary.demoUpper95}]
                </span>
              </div>
              <div className="pt-1">
                <MaturityBadge maturity={activeSummary.thresholdMaturity} />
              </div>
            </div>
          ) : null}
        </Panel>
      </div>
    </div>
  );
}
