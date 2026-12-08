import { useQuery } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { RegimeTimelineChart } from '../components/charts/RegimeTimelineChart';
import { PageHeader } from '../components/common/PageHeader';
import { Panel } from '../components/common/Panel';
import { StatusBadge } from '../components/common/StatusBadge';
import { researchGateway } from '../services/researchGateway';
import { usePlatformStore } from '../stores/usePlatformStore';

export function RegimeDetectionPage() {
  const { t } = useTranslation();
  const locale = usePlatformStore((s) => s.locale);
  const dataSourceMode = usePlatformStore((s) => s.dataSourceMode);

  const { data } = useQuery({
    queryKey: ['regimes-timeline', dataSourceMode],
    queryFn: () => researchGateway.getRegimesTimeline(),
  });

  return (
    <div className="space-y-6">
      <PageHeader title={t('regimes.title')} subtitle={t('regimes.subtitle')} />

      <Panel
        title={t('regimes.timelineTitle')}
        provenance="Confirmed Historical Events overlaid where documented (DEMO)"
      >
        {data ? <RegimeTimelineChart data={data} /> : null}
      </Panel>

      <Panel title="Regime State & Confirmed Events Log (DEMO)" provenance="Epistemic separation of regime estimates and confirmed events">
        <div className="overflow-x-auto">
          <table className="w-full text-start text-xs">
            <thead>
              <tr className="border-b border-border-light text-muted-light dark:border-border-dark dark:text-muted-dark">
                <th className="py-2 text-start font-medium">Period</th>
                <th className="py-2 text-start font-medium">Dominant Regime</th>
                <th className="py-2 text-start font-medium">Calm %</th>
                <th className="py-2 text-start font-medium">Pressure %</th>
                <th className="py-2 text-start font-medium">Shock %</th>
                <th className="py-2 text-start font-medium">Confirmed Historical Event</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border-light dark:divide-border-dark">
              {data?.map((r) => (
                <tr key={r.period}>
                  <td className="py-2.5 font-mono">{r.period}</td>
                  <td className="py-2.5">
                    <StatusBadge
                      label={r.dominantRegime.toUpperCase()}
                      tone={
                        r.dominantRegime === 'shock'
                          ? 'danger'
                          : r.dominantRegime === 'pressure'
                            ? 'warning'
                            : 'success'
                      }
                    />
                  </td>
                  <td className="py-2.5 font-mono tabular-nums">{(r.calmProb * 100).toFixed(0)}%</td>
                  <td className="py-2.5 font-mono tabular-nums">{(r.pressureProb * 100).toFixed(0)}%</td>
                  <td className="py-2.5 font-mono tabular-nums">{(r.shockProb * 100).toFixed(0)}%</td>
                  <td className="py-2.5 text-muted-light dark:text-muted-dark">
                    {locale === 'ar' ? (r.confirmedEventAr ?? '—') : (r.confirmedEventEn ?? '—')}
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
