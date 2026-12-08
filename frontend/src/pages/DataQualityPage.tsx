import { useQuery } from '@tanstack/react-query';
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

  const { data } = useQuery({
    queryKey: ['data-quality-metrics', dataSourceMode],
    queryFn: () => researchGateway.getDataQualityMetrics(),
  });

  return (
    <div className="space-y-6">
      <PageHeader title={t('dataQuality.title')} subtitle={t('dataQuality.subtitle')} />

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
    </div>
  );
}
