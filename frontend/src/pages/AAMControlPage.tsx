import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { ShieldCheck } from 'lucide-react';
import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { Link } from 'react-router-dom';
import { AAMWeightsChart } from '../components/charts/AAMWeightsChart';
import { PageHeader } from '../components/common/PageHeader';
import { Panel } from '../components/common/Panel';
import { StatusBadge } from '../components/common/StatusBadge';
import { researchGateway } from '../services/researchGateway';
import { usePlatformStore } from '../stores/usePlatformStore';
import type { HorizonKey } from '../types/domain';

export function AAMControlPage() {
  const { t } = useTranslation();
  const locale = usePlatformStore((s) => s.locale);
  const dataSourceMode = usePlatformStore((s) => s.dataSourceMode);
  const roleContext = usePlatformStore((s) => s.roleContext);
  const queryClient = useQueryClient();
  const [simDisagreement, setSimDisagreement] = useState(false);

  const { data } = useQuery({
    queryKey: ['aam-bundle', dataSourceMode],
    queryFn: () => researchGateway.getAAMBundle(),
  });

  const recomputeMutation = useMutation({
    mutationFn: (horizon: HorizonKey) =>
      researchGateway.recomputeAAM({ horizon, simulateHighDisagreement: simDisagreement }),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ['aam-bundle'] });
      void queryClient.invalidateQueries({ queryKey: ['audit-events'] });
    },
  });

  const fallbackEvents = data?.decisions.filter((d) => d.fallbackTriggered) ?? [];

  return (
    <div className="space-y-6">
      <PageHeader
        title={t('aam.title')}
        subtitle={t('aam.subtitle')}
        actions={
          <div className="flex flex-wrap items-center gap-2">
            {roleContext !== 'viewer' && dataSourceMode === 'api' ? (
              <>
                <label className="flex items-center gap-1.5 text-xs">
                  <input
                    type="checkbox"
                    checked={simDisagreement}
                    onChange={(e) => setSimDisagreement(e.target.checked)}
                  />
                  <span>Simulate High Disagreement</span>
                </label>
                <button
                  type="button"
                  disabled={recomputeMutation.isPending}
                  onClick={() => recomputeMutation.mutate('30d')}
                  className="rounded bg-brand px-3 py-1.5 text-xs font-medium text-white hover:bg-brand-light disabled:opacity-50 dark:bg-brand-dark dark:text-canvas-dark"
                >
                  {recomputeMutation.isPending ? 'Running...' : 'Run AAM Check (30d)'}
                </button>
              </>
            ) : null}
            <Link
              to="/aam/registry"
              className="rounded border border-border-light bg-surface-light px-3 py-1.5 text-xs font-medium hover:bg-subtle-light dark:border-border-dark dark:bg-surface-dark dark:hover:bg-subtle-dark"
            >
              {t('nav.items.registry')}
            </Link>
          </div>
        }
      />

      {/* Mandatory Governance Rule Banner */}
      <div className="flex items-start gap-2.5 rounded-md border border-emerald-700/40 bg-emerald-50/70 p-3.5 text-xs text-emerald-950 dark:border-emerald-500/40 dark:bg-emerald-950/30 dark:text-emerald-200">
        <ShieldCheck className="mt-0.5 h-4 w-4 shrink-0" />
        <p className="font-medium">{t('aam.governanceRuleBanner')}</p>
      </div>

      <div className="grid gap-6 lg:grid-cols-12">
        <Panel
          className="lg:col-span-7"
          title={t('aam.weightsChartTitle')}
          provenance="Policy AAM-POL-v1.4 · Weight adaptation bounded within [min, max]"
        >
          {data ? <AAMWeightsChart weights={data.weights} /> : null}
        </Panel>

        <Panel
          className="lg:col-span-5"
          title={t('aam.regimeContextTitle')}
          provenance="Regime conditioning input (DEMO)"
        >
          {data?.regimeLatest ? (
            <div className="space-y-3 text-xs">
              <div className="flex items-center justify-between border-b border-border-light pb-2 dark:border-border-dark">
                <span className="text-muted-light dark:text-muted-dark">Current Regime</span>
                <StatusBadge label="Elevated Liquidity Pressure (DEMO)" tone="warning" />
              </div>
              <div className="flex items-center justify-between">
                <span>Pressure Probability</span>
                <span className="font-mono font-semibold">
                  {(data.regimeLatest.pressureProb * 100).toFixed(0)}%
                </span>
              </div>
              <div className="flex items-center justify-between">
                <span>Shock Probability</span>
                <span className="font-mono font-semibold">
                  {(data.regimeLatest.shockProb * 100).toFixed(0)}%
                </span>
              </div>
              <div className="rounded bg-subtle-light p-2.5 text-[11px] text-muted-light dark:bg-subtle-dark dark:text-muted-dark">
                No automatic production model approval exists. Only models marked{' '}
                <code className="font-mono font-semibold">APPROVED</code> in Model Registry can
                receive non-zero AAM weights.
              </div>
            </div>
          ) : null}
        </Panel>
      </div>

      {/* Approved Model Eligibility & Contributions */}
      <Panel
        title={t('aam.comparisonTitle')}
        provenance="Approved Pool Only · Excluded experimental models are never weighted"
      >
        <div className="overflow-x-auto">
          <table className="w-full text-start text-xs">
            <thead>
              <tr className="border-b border-border-light text-muted-light dark:border-border-dark dark:text-muted-dark">
                <th className="py-2 text-start font-medium">Model</th>
                <th className="py-2 text-start font-medium">Version</th>
                <th className="py-2 text-start font-medium">Active Weight</th>
                <th className="py-2 text-start font-medium">Policy Bounds</th>
                <th className="py-2 text-start font-medium">Contribution (DEMO)</th>
                <th className="py-2 text-start font-medium">Decision Explanation</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border-light dark:divide-border-dark">
              {data?.weights.map((w) => (
                <tr key={w.modelId}>
                  <td className="py-2.5 font-medium">{w.modelName}</td>
                  <td className="py-2.5 font-mono">{w.version}</td>
                  <td className="py-2.5 font-mono font-semibold tabular-nums">
                    {(w.weight * 100).toFixed(0)}%
                  </td>
                  <td className="py-2.5 font-mono tabular-nums" dir="ltr">
                    [{(w.minBound * 100).toFixed(0)}% – {(w.maxBound * 100).toFixed(0)}%]
                  </td>
                  <td className="py-2.5 font-mono tabular-nums">+{w.contributionDeltaPct}%</td>
                  <td className="py-2.5 text-muted-light dark:text-muted-dark">
                    {locale === 'ar' ? w.rationaleAr : w.rationaleEn}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Panel>

      {/* Decision History & Fallback Events */}
      <div className="grid gap-6 lg:grid-cols-2">
        <Panel title={t('aam.decisionHistoryTitle')} provenance="Linked to Audit Center manifests">
          <div className="space-y-2.5">
            {data?.decisions.map((dec) => (
              <div
                key={dec.runId}
                className="rounded border border-border-light p-3 text-xs dark:border-border-dark"
              >
                <div className="flex items-center justify-between">
                  <span className="font-mono font-semibold">{dec.runId}</span>
                  <StatusBadge
                    label={`Disagreement: ${dec.disagreementIndex.toFixed(2)}`}
                    tone={
                      dec.disagreementLevel === 'high'
                        ? 'danger'
                        : dec.disagreementLevel === 'moderate'
                          ? 'warning'
                          : 'success'
                    }
                  />
                </div>
                <div className="mt-1 text-muted-light dark:text-muted-dark">
                  {locale === 'ar' ? dec.regimeNameAr : dec.regimeNameEn} · Horizon {dec.horizon}
                </div>
                <div className="mt-1 font-mono text-[11px] text-muted-light dark:text-muted-dark">
                  {dec.manifestHash}
                </div>
              </div>
            ))}
          </div>
        </Panel>

        <Panel title={t('aam.fallbackEventsTitle')} provenance="Safety-first fallback logs">
          <div className="space-y-2.5">
            {fallbackEvents.map((fb) => (
              <div
                key={fb.runId}
                className="rounded border border-rose-300/60 bg-rose-50/50 p-3 text-xs dark:border-rose-800/60 dark:bg-rose-950/30"
              >
                <div className="flex items-center justify-between">
                  <span className="font-mono font-semibold">{fb.runId}</span>
                  <StatusBadge label="FALLBACK TRIGGERED" tone="danger" />
                </div>
                <p className="mt-1.5 text-ink-light dark:text-ink-dark">
                  {locale === 'ar' ? fb.fallbackReasonAr : fb.fallbackReasonEn}
                </p>
                <div className="mt-1 font-mono text-[11px] text-muted-light dark:text-muted-dark">
                  {fb.timestamp}
                </div>
              </div>
            ))}
          </div>
        </Panel>
      </div>
    </div>
  );
}
