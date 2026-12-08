import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { AlertCircle, FlaskConical } from 'lucide-react';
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
  const { dataSourceMode, roleContext, activeVintage } = usePlatformStore();
  const queryClient = useQueryClient();
  const [selectedHorizon, setSelectedHorizon] = useState<HorizonKey>('30d');
  const [shockPct, setShockPct] = useState<number>(0);
  const [sandboxResult, setSandboxResult] = useState<{
    baselineMedian: number;
    stressedMedian: number;
    impactDeltaPct: number;
    templateId?: string;
  } | null>(null);

  const { data } = useQuery({
    queryKey: ['predictions', selectedHorizon, dataSourceMode],
    queryFn: () => researchGateway.getPredictionBundle(selectedHorizon),
  });

  const { data: backtest } = useQuery({
    queryKey: ['backtest-replay', selectedHorizon, dataSourceMode],
    queryFn: () => researchGateway.getBacktestReplay(selectedHorizon),
  });

  const { data: thresholds } = useQuery({
    queryKey: ['warning-thresholds', dataSourceMode],
    queryFn: () => researchGateway.getWarningThresholds(),
  });

  const runMutation = useMutation({
    mutationFn: () =>
      researchGateway.runForecast({
        horizon: selectedHorizon,
        vintageId: activeVintage,
        overrideShockPct: shockPct,
      }),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ['predictions'] });
      void queryClient.invalidateQueries({ queryKey: ['dashboard-overview'] });
      void queryClient.invalidateQueries({ queryKey: ['aam-bundle'] });
      void queryClient.invalidateQueries({ queryKey: ['audit-events'] });
    },
  });

  const sandboxMutation = useMutation({
    mutationFn: (vars: { shock: number; templateId: string }) =>
      researchGateway.runSandboxScenario({
        horizon: selectedHorizon,
        shockPct: vars.shock,
        templateId: vars.templateId,
      }),
    onSuccess: (res) => {
      setSandboxResult({
        baselineMedian: res.baselineMedian,
        stressedMedian: res.stressedMedian,
        impactDeltaPct: res.impactDeltaPct,
      });
    },
  });

  const activeSummary = data?.summaries.find((s) => s.horizon === selectedHorizon);

  return (
    <div className="space-y-6">
      <PageHeader
        title={t('predictions.title')}
        subtitle={t('predictions.subtitle')}
        actions={
          <div className="flex flex-wrap items-center gap-1.5">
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

      {roleContext !== 'viewer' && dataSourceMode === 'api' ? (
        <div className="grid gap-4 lg:grid-cols-2">
          <Panel
            title="Governed Forecast Run (Production Store)"
            provenance="Enforces Data Quality Gate + Approved Models Only + Audit Manifest"
          >
            <div className="flex flex-wrap items-center justify-between gap-3 text-xs">
              <label className="flex items-center gap-2">
                <span className="text-muted-light dark:text-muted-dark">Stress Override (%):</span>
                <input
                  type="number"
                  min={-25}
                  max={50}
                  value={shockPct}
                  onChange={(e) => setShockPct(Number(e.target.value) || 0)}
                  className="w-20 rounded border border-border-light bg-canvas-light px-2 py-1 font-mono dark:border-border-dark dark:bg-canvas-dark"
                />
              </label>
              <button
                type="button"
                disabled={runMutation.isPending}
                onClick={() => runMutation.mutate()}
                className="rounded bg-brand px-3 py-1.5 font-medium text-white hover:bg-brand-light disabled:opacity-50 dark:bg-brand-dark dark:text-canvas-dark"
              >
                {runMutation.isPending
                  ? 'Computing...'
                  : `Run Governed Forecast (${selectedHorizon})`}
              </button>
            </div>
          </Panel>

          <Panel
            title="Isolated Macro Shock Sandbox (Non-Production)"
            provenance="Does NOT mutate production forecasts or early-warning alerts"
            action={<FlaskConical className="h-4 w-4 text-epistemic-experimental" />}
          >
            <div className="space-y-2.5 text-xs">
              <div className="flex flex-wrap gap-2">
                <button
                  type="button"
                  onClick={() =>
                    sandboxMutation.mutate({ shock: 15, templateId: 'SHOCK_LIQUIDITY_15' })
                  }
                  className="rounded border border-border-light px-2.5 py-1 hover:bg-subtle-light dark:border-border-dark dark:hover:bg-subtle-dark"
                >
                  Liquidity Crunch (+15%)
                </button>
                <button
                  type="button"
                  onClick={() =>
                    sandboxMutation.mutate({ shock: 25, templateId: 'SHOCK_CORRIDOR_25' })
                  }
                  className="rounded border border-border-light px-2.5 py-1 hover:bg-subtle-light dark:border-border-dark dark:hover:bg-subtle-dark"
                >
                  Trade Corridor (+25%)
                </button>
                <button
                  type="button"
                  onClick={() =>
                    sandboxMutation.mutate({ shock: -10, templateId: 'POLICY_STABILIZATION_NEG10' })
                  }
                  className="rounded border border-border-light px-2.5 py-1 hover:bg-subtle-light dark:border-border-dark dark:hover:bg-subtle-dark"
                >
                  Stabilization (-10%)
                </button>
              </div>
              {sandboxResult ? (
                <div className="rounded bg-subtle-light p-2 font-mono text-[11px] dark:bg-subtle-dark">
                  Baseline: {sandboxResult.baselineMedian} SDG → Stressed:{' '}
                  {sandboxResult.stressedMedian} SDG (Impact:{' '}
                  {sandboxResult.impactDeltaPct >= 0
                    ? `+${sandboxResult.impactDeltaPct}%`
                    : `${sandboxResult.impactDeltaPct}%`}
                  )
                </div>
              ) : null}
            </div>
          </Panel>
        </div>
      ) : null}

      {selectedHorizon === '6-12m' ? (
        <div className="experimental-hatch flex items-start gap-2 rounded-md border border-orange-500/50 p-3 text-xs text-orange-950 dark:text-orange-200">
          <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
          <span className="font-medium">{t('predictions.exploratoryWarning')}</span>
        </div>
      ) : null}

      <Panel
        title={t('predictions.forecastChartTitle')}
        provenance="DEMO interval placeholders only — governed by approved model ensemble"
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

      {/* Phase 5 & 6: Backtest Replay + Threshold Registry */}
      <div className="grid gap-6 lg:grid-cols-2">
        <Panel
          title={`Backtest Replay (${selectedHorizon})`}
          provenance={
            backtest ? `Rolling DEMO MAE: ${backtest.mae} · RMSE: ${backtest.rmse}` : undefined
          }
        >
          <div className="overflow-x-auto">
            <table className="w-full text-start text-xs">
              <thead>
                <tr className="border-b border-border-light text-muted-light dark:border-border-dark dark:text-muted-dark">
                  <th className="py-1.5 text-start font-medium">Period</th>
                  <th className="py-1.5 text-start font-medium">Realized</th>
                  <th className="py-1.5 text-start font-medium">Backtest Pred.</th>
                  <th className="py-1.5 text-start font-medium">Error</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border-light dark:divide-border-dark">
                {backtest?.points.map((pt) => (
                  <tr key={pt.date}>
                    <td className="py-2 font-mono">{pt.date}</td>
                    <td className="py-2 font-mono tabular-nums">{pt.actualRate.toFixed(1)}</td>
                    <td className="py-2 font-mono tabular-nums">{pt.predictedRate.toFixed(1)}</td>
                    <td className="py-2 font-mono tabular-nums">
                      {pt.error >= 0 ? `+${pt.error.toFixed(2)}` : pt.error.toFixed(2)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Panel>

        <Panel
          title="Early-Warning Threshold Registry (Phase 6)"
          provenance="Validated vs Experimental thresholds require Principal Researcher approval"
        >
          <div className="space-y-2.5 text-xs">
            {thresholds?.map((th) => (
              <div
                key={th.id}
                className="rounded border border-border-light p-2.5 dark:border-border-dark"
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="font-mono font-semibold">
                    {th.id} ({th.horizon}: ≥{th.thresholdPct}%)
                  </span>
                  <MaturityBadge maturity={th.maturity} />
                </div>
                <div className="mt-1 flex justify-between text-[11px] text-muted-light dark:text-muted-dark">
                  <span>{th.notesEn}</span>
                  <span className="font-mono">
                    Hit {(th.demoHitRate * 100).toFixed(0)}% / FA{' '}
                    {(th.demoFalseAlarmRate * 100).toFixed(0)}%
                  </span>
                </div>
              </div>
            ))}
          </div>
        </Panel>
      </div>
    </div>
  );
}
