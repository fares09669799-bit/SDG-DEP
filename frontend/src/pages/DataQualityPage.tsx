import { useQuery } from '@tanstack/react-query';
import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { PageHeader } from '../components/common/PageHeader';
import { Panel } from '../components/common/Panel';
import { StatusBadge } from '../components/common/StatusBadge';
import { researchGateway } from '../services/researchGateway';
import { usePlatformStore } from '../stores/usePlatformStore';

export function DataQualityPage() {
  const { t } = useTranslation();
  const locale = usePlatformStore((s) => s.locale);
  const dataSourceMode = usePlatformStore((s) => s.dataSourceMode);
  const [vintageA, setVintageA] = useState('VINTAGE-DEMO-2026-12-01');
  const [vintageB, setVintageB] = useState('VINTAGE-DEMO-2026-12-08');

  const { data } = useQuery({
    queryKey: ['data-quality-metrics', dataSourceMode],
    queryFn: () => researchGateway.getDataQualityMetrics(),
  });

  const { data: readiness } = useQuery({
    queryKey: ['data-readiness-gate', dataSourceMode],
    queryFn: () => researchGateway.getReadinessGate(),
  });

  const { data: diff } = useQuery({
    queryKey: ['vintage-diff', vintageA, vintageB, dataSourceMode],
    queryFn: () => researchGateway.getVintageDiff(vintageA, vintageB),
  });

  return (
    <div className="space-y-6">
      <PageHeader
        title={t('dataQuality.title')}
        subtitle={t('dataQuality.subtitle')}
        badge={
          readiness ? (
            <StatusBadge
              label={`Gate: ${readiness.overallStatus.toUpperCase()} · Forecast Allowed: ${readiness.canRunForecast ? 'YES' : 'NO'}`}
              tone={readiness.canRunForecast ? 'success' : 'danger'}
            />
          ) : null
        }
      />

      <Panel
        title="Model Data Readiness Matrix (DEMO)"
        provenance="Readiness Gate enforces quality thresholds before production inference"
      >
        <div className="overflow-x-auto">
          <table className="w-full text-start text-xs">
            <thead>
              <tr className="border-b border-border-light text-muted-light dark:border-border-dark dark:text-muted-dark">
                <th className="py-2 text-start font-medium">Series</th>
                <th className="py-2 text-start font-medium">{t('dataQuality.completeness')}</th>
                <th className="py-2 text-start font-medium">{t('dataQuality.staleness')}</th>
                <th className="py-2 text-start font-medium">{t('dataQuality.imputation')}</th>
                <th className="py-2 text-start font-medium">{t('dataQuality.anomalies')}</th>
                <th className="py-2 text-start font-medium">{t('dataQuality.readiness')}</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border-light dark:divide-border-dark">
              {data?.map((row) => (
                <tr key={row.id}>
                  <td className="py-3 font-medium">
                    {locale === 'ar' ? row.seriesNameAr : row.seriesNameEn}
                  </td>
                  <td className="py-3 font-mono tabular-nums">{row.completenessPct.toFixed(1)}%</td>
                  <td className="py-3 font-mono tabular-nums">{row.stalenessHours}h</td>
                  <td className="py-3 font-mono tabular-nums">{row.imputationRatioPct.toFixed(1)}%</td>
                  <td className="py-3 font-mono tabular-nums">{row.anomalyCount}</td>
                  <td className="py-3">
                    <StatusBadge
                      label={t(`common.status.${row.readinessGate}`)}
                      tone={
                        row.readinessGate === 'pass'
                          ? 'success'
                          : row.readinessGate === 'warning'
                            ? 'warning'
                            : 'danger'
                      }
                    />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Panel>

      {/* Vintage Diff Inspector (Phase 3) */}
      <Panel
        title="Vintage Diff Inspector (DEMO)"
        provenance="Compares As-Of Data Vintages without overwriting historical records"
        action={
          <div className="flex flex-wrap items-center gap-2 text-xs" dir="ltr">
            <select
              value={vintageA}
              onChange={(e) => setVintageA(e.target.value)}
              className="rounded border border-border-light bg-canvas-light px-2 py-1 font-mono dark:border-border-dark dark:bg-canvas-dark"
            >
              <option value="VINTAGE-DEMO-2026-12-01">VINTAGE-DEMO-2026-12-01</option>
              <option value="VINTAGE-DEMO-2026-12-08">VINTAGE-DEMO-2026-12-08</option>
            </select>
            <span>vs</span>
            <select
              value={vintageB}
              onChange={(e) => setVintageB(e.target.value)}
              className="rounded border border-border-light bg-canvas-light px-2 py-1 font-mono dark:border-border-dark dark:bg-canvas-dark"
            >
              <option value="VINTAGE-DEMO-2026-12-08">VINTAGE-DEMO-2026-12-08</option>
              <option value="VINTAGE-DEMO-2026-12-01">VINTAGE-DEMO-2026-12-01</option>
            </select>
          </div>
        }
      >
        {diff ? (
          <div className="grid gap-4 sm:grid-cols-3 text-xs">
            <div className="rounded bg-subtle-light p-3 dark:bg-subtle-dark">
              <div className="text-muted-light dark:text-muted-dark">Observed Share Delta</div>
              <div className="mt-1 font-mono text-lg font-semibold tabular-nums">
                {diff.observedDeltaPct >= 0 ? `+${diff.observedDeltaPct}%` : `${diff.observedDeltaPct}%`}
              </div>
            </div>
            <div className="rounded bg-subtle-light p-3 dark:bg-subtle-dark">
              <div className="text-muted-light dark:text-muted-dark">Estimated Share Delta</div>
              <div className="mt-1 font-mono text-lg font-semibold tabular-nums">
                {diff.estimatedDeltaPct >= 0 ? `+${diff.estimatedDeltaPct}%` : `${diff.estimatedDeltaPct}%`}
              </div>
            </div>
            <div className="rounded bg-subtle-light p-3 dark:bg-subtle-dark">
              <div className="text-muted-light dark:text-muted-dark">Revised Records Delta</div>
              <div className="mt-1 font-mono text-lg font-semibold tabular-nums">
                {diff.revisedCountDelta >= 0 ? `+${diff.revisedCountDelta}` : diff.revisedCountDelta}
              </div>
            </div>
          </div>
        ) : null}
      </Panel>
    </div>
  );
}
