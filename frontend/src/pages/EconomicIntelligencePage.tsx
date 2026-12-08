import { useQuery } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { EpistemicBadge } from '../components/common/EpistemicBadge';
import { PageHeader } from '../components/common/PageHeader';
import { Panel } from '../components/common/Panel';
import { StatCard } from '../components/common/StatCard';
import { researchGateway } from '../services/researchGateway';
import { usePlatformStore } from '../stores/usePlatformStore';

export function EconomicIntelligencePage() {
  const { t } = useTranslation();
  const dataSourceMode = usePlatformStore((s) => s.dataSourceMode);

  const { data } = useQuery({
    queryKey: ['economic-analytics', dataSourceMode],
    queryFn: () => researchGateway.getEconomicAnalytics(),
  });

  return (
    <div className="space-y-6">
      <PageHeader
        title={t('nav.items.economics')}
        subtitle="Spread dynamics, volatility, official-parallel correlation, and confirmed structural event impacts (DEMO)"
      />

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard
          label="Latest Parallel Spread (DEMO)"
          value={data ? `+${data.latestSpreadPct.toFixed(1)}%` : '—'}
          badge={<EpistemicBadge kind="derived" />}
          accent="risk"
        />
        <StatCard
          label="Average Spread (DEMO)"
          value={data ? `+${data.avgSpreadPct.toFixed(1)}%` : '—'}
          badge={<EpistemicBadge kind="derived" />}
        />
        <StatCard
          label="Parallel Volatility (DEMO)"
          value={data ? `${data.parallelVolatilityPct.toFixed(2)}%` : '—'}
          meta="Std. dev. of period returns"
          accent="amber"
        />
        <StatCard
          label="Official/Parallel Correlation"
          value={data ? data.officialParallelCorrelation.toFixed(3) : '—'}
          meta="Pearson level correlation (DEMO)"
          accent="emerald"
        />
      </div>

      <Panel
        title="Period Spread & Momentum Breakdown (DEMO)"
        provenance="Computed from classified series with epistemic badges"
      >
        <div className="overflow-x-auto">
          <table className="w-full text-start text-xs">
            <thead>
              <tr className="border-b border-border-light text-muted-light dark:border-border-dark dark:text-muted-dark">
                <th className="py-2 text-start font-medium">Period</th>
                <th className="py-2 text-start font-medium">Official</th>
                <th className="py-2 text-start font-medium">Parallel</th>
                <th className="py-2 text-start font-medium">Spread %</th>
                <th className="py-2 text-start font-medium">Momentum %</th>
                <th className="py-2 text-start font-medium">Class</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border-light dark:divide-border-dark">
              {data?.periodMetrics.map((m) => (
                <tr key={m.date}>
                  <td className="py-2.5 font-mono">{m.date}</td>
                  <td className="py-2.5 font-mono tabular-nums">{m.officialRate.toFixed(1)}</td>
                  <td className="py-2.5 font-mono tabular-nums">{m.parallelRate.toFixed(1)}</td>
                  <td className="py-2.5 font-mono tabular-nums">+{m.spreadPct.toFixed(1)}%</td>
                  <td className="py-2.5 font-mono tabular-nums">
                    {m.parallelMomentumPct >= 0
                      ? `+${m.parallelMomentumPct.toFixed(2)}%`
                      : `${m.parallelMomentumPct.toFixed(2)}%`}
                  </td>
                  <td className="py-2.5">
                    <EpistemicBadge kind={m.epistemic} />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Panel>

      <Panel
        title="Confirmed Historical Events Overlay (DEMO)"
        provenance="Structural events linked to spread & regime shifts"
      >
        <div className="space-y-2.5 text-xs">
          {data?.confirmedEvents.map((ev) => (
            <div
              key={`${ev.date}-${ev.eventNote}`}
              className="flex flex-wrap items-center justify-between gap-2 rounded border border-border-light p-3 dark:border-border-dark"
            >
              <div>
                <span className="font-mono font-semibold">{ev.date}</span> —{' '}
                <span>{ev.eventNote}</span>
              </div>
              <div className="flex items-center gap-2">
                <span className="font-mono">Spread: +{ev.spreadPct.toFixed(1)}%</span>
                <EpistemicBadge kind={ev.epistemic} />
              </div>
            </div>
          ))}
        </div>
      </Panel>
    </div>
  );
}
