import { useQuery } from '@tanstack/react-query';
import { ArrowRight, ShieldAlert } from 'lucide-react';
import { useTranslation } from 'react-i18next';
import { Link } from 'react-router-dom';
import { ExchangeTrendChart } from '../components/charts/ExchangeTrendChart';
import { EpistemicBadge, MaturityBadge } from '../components/common/EpistemicBadge';
import { PageHeader } from '../components/common/PageHeader';
import { Panel } from '../components/common/Panel';
import { StatCard } from '../components/common/StatCard';
import { StatusBadge } from '../components/common/StatusBadge';
import { researchGateway } from '../services/researchGateway';
import { usePlatformStore } from '../stores/usePlatformStore';

export function DashboardPage() {
  const { t } = useTranslation();
  const locale = usePlatformStore((s) => s.locale);
  const dataSourceMode = usePlatformStore((s) => s.dataSourceMode);
  const roleContext = usePlatformStore((s) => s.roleContext);

  const { data, isLoading } = useQuery({
    queryKey: ['dashboard-overview', dataSourceMode, roleContext],
    queryFn: () => researchGateway.getDashboardOverview(),
  });

  if (isLoading || !data) {
    return (
      <div className="space-y-4">
        <div className="h-20 animate-pulse rounded-md bg-subtle-light dark:bg-subtle-dark" />
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className="h-28 animate-pulse rounded-md bg-subtle-light dark:bg-subtle-dark" />
          ))}
        </div>
      </div>
    );
  }

  const latestPoint = data.series[data.series.length - 1];
  const approvedModels = data.models.filter((m) => m.status === 'APPROVED');

  return (
    <div className="space-y-6">
      <PageHeader
        title={t('dashboard.title')}
        subtitle={t('dashboard.subtitle')}
        badge={<StatusBadge label={t('dashboard.usdSdgMonitor')} tone="info" />}
      />

      {/* Economic Indicator Cards (DEMO) */}
      <section aria-label={t('dashboard.indicatorsTitle')}>
        <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
          <StatCard
            label={t('dashboard.officialRate')}
            value={latestPoint ? `${latestPoint.officialRate.toFixed(1)} SDG` : '—'}
            meta="DEMO placeholder · Non-actual"
            badge={<EpistemicBadge kind="observed" />}
          />
          <StatCard
            label={t('dashboard.parallelRate')}
            value={latestPoint ? `${latestPoint.parallelRate.toFixed(1)} SDG` : '—'}
            meta="DEMO placeholder · Proxy composite"
            badge={<EpistemicBadge kind="estimated" />}
            accent="amber"
          />
          <StatCard
            label={t('dashboard.parallelSpread')}
            value={latestPoint ? `+${latestPoint.spreadPct.toFixed(1)}%` : '—'}
            meta="Calculated spread (DEMO)"
            badge={<EpistemicBadge kind="derived" />}
            accent="risk"
          />
          <StatCard
            label={t('dashboard.activeRegime')}
            value={
              locale === 'ar'
                ? 'ضغط سيولة (DEMO)'
                : 'Liquidity Pressure (DEMO)'
            }
            meta={
              data.regimeLatest
                ? `Prob: ${(data.regimeLatest.pressureProb * 100).toFixed(0)}% (DEMO)`
                : undefined
            }
            badge={<StatusBadge label="Regime State" tone="warning" />}
            accent="emerald"
          />
        </div>
      </section>

      {/* Main Chart + Early Warning Panel */}
      <div className="grid gap-6 lg:grid-cols-12">
        <Panel
          className="lg:col-span-8"
          title={t('dashboard.trendTitle')}
          subtitle={t('dashboard.trendSubtitle')}
          provenance="DEMO Placeholder Series · Epistemic styles: Solid = Observed, Dashed = Estimated"
          action={
            <Link
              to="/data"
              className="inline-flex items-center gap-1 text-xs font-medium text-brand hover:underline dark:text-brand-dark"
            >
              <span>{t('nav.items.dataCenter')}</span>
              <ArrowRight className="h-3.5 w-3.5 rtl:rotate-180" />
            </Link>
          }
        >
          <ExchangeTrendChart
            data={data.series}
            officialLabel={t('dashboard.officialRate')}
            parallelLabel={t('dashboard.parallelRate')}
          />
        </Panel>

        <Panel
          className="lg:col-span-4"
          title={t('dashboard.earlyWarningTitle')}
          provenance="Validated vs Experimental thresholds strictly separated"
          action={
            <Link
              to="/predictions"
              className="inline-flex items-center gap-1 text-xs font-medium text-brand hover:underline dark:text-brand-dark"
            >
              <span>{t('nav.items.predictions')}</span>
              <ArrowRight className="h-3.5 w-3.5 rtl:rotate-180" />
            </Link>
          }
        >
          <div className="space-y-3">
            {data.horizons.map((h) => (
              <div
                key={h.horizon}
                className="rounded border border-border-light p-3 dark:border-border-dark"
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="font-mono text-xs font-semibold">
                    Horizon: {h.horizon} {h.isExploratory ? '(Exploratory)' : ''}
                  </span>
                  <StatusBadge
                    label={t(`common.status.${h.warningStatus}`)}
                    tone={
                      h.warningStatus === 'severe'
                        ? 'danger'
                        : h.warningStatus === 'elevated'
                          ? 'warning'
                          : 'success'
                    }
                  />
                </div>
                <div className="mt-2 flex items-center justify-between text-xs">
                  <span className="text-muted-light dark:text-muted-dark">
                    {t('dashboard.riskCol')}
                  </span>
                  <span className="font-mono font-semibold tabular-nums">
                    {h.devaluationRiskPct.toFixed(1)}% (DEMO)
                  </span>
                </div>
                <div className="mt-2">
                  <MaturityBadge maturity={h.thresholdMaturity} />
                </div>
              </div>
            ))}
          </div>
        </Panel>
      </div>

      {/* Forecast Horizon Overview Table + AAM Status & Model Health */}
      <div className="grid gap-6 lg:grid-cols-12">
        <Panel
          className="lg:col-span-7"
          title={t('dashboard.horizonsTitle')}
          provenance="DEMO Placeholders · 6-12m horizon is exploratory only"
        >
          <div className="overflow-x-auto">
            <table className="w-full text-start text-xs">
              <thead>
                <tr className="border-b border-border-light text-muted-light dark:border-border-dark dark:text-muted-dark">
                  <th className="py-2 text-start font-medium">{t('dashboard.horizonCol')}</th>
                  <th className="py-2 text-start font-medium">{t('dashboard.medianCol')}</th>
                  <th className="py-2 text-start font-medium">{t('dashboard.intervalCol')}</th>
                  <th className="py-2 text-start font-medium">{t('dashboard.statusCol')}</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border-light dark:divide-border-dark">
                {data.horizons.map((h) => (
                  <tr key={h.horizon}>
                    <td className="py-2.5 font-mono font-semibold">
                      {h.horizon}
                      {h.isExploratory ? ' (Exp)' : ''}
                    </td>
                    <td className="py-2.5 font-mono tabular-nums">
                      {h.demoMedianRate.toFixed(1)} SDG
                    </td>
                    <td className="py-2.5 font-mono tabular-nums text-muted-light dark:text-muted-dark" dir="ltr">
                      [{h.demoLower80.toFixed(1)} – {h.demoUpper80.toFixed(1)}]
                    </td>
                    <td className="py-2.5">
                      <MaturityBadge maturity={h.thresholdMaturity} />
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Panel>

        <Panel
          className="lg:col-span-5"
          title={t('dashboard.aamStatusTitle')}
          provenance="Governed by docs/aam-governance.md — Approved pool only"
          action={
            <Link
              to="/aam"
              className="text-xs font-medium text-brand hover:underline dark:text-brand-dark"
            >
              {t('nav.items.aam')}
            </Link>
          }
        >
          <div className="space-y-3">
            <div className="flex items-center justify-between rounded bg-subtle-light p-2.5 text-xs dark:bg-subtle-dark">
              <span>Approved Models Active</span>
              <span className="font-mono font-semibold">{approvedModels.length} / {data.models.length}</span>
            </div>
            {data.latestDecision ? (
              <div className="flex items-center justify-between rounded bg-subtle-light p-2.5 text-xs dark:bg-subtle-dark">
                <span>Disagreement Index (DEMO)</span>
                <StatusBadge
                  label={`${data.latestDecision.disagreementIndex.toFixed(2)} (${t(`common.status.${data.latestDecision.disagreementLevel}`)})`}
                  tone="success"
                />
              </div>
            ) : null}
            <div className="space-y-2 pt-1">
              <div className="text-xs font-semibold text-muted-light dark:text-muted-dark">
                {t('dashboard.modelHealthTitle')}
              </div>
              {data.models.map((m) => (
                <div key={m.id} className="flex items-center justify-between text-xs">
                  <span className="truncate font-mono">{m.name}</span>
                  <StatusBadge
                    label={m.status}
                    tone={m.status === 'APPROVED' ? 'success' : 'warning'}
                  />
                </div>
              ))}
            </div>
          </div>
        </Panel>
      </div>

      {/* Recent Research Activities */}
      <Panel
        title={t('dashboard.activitiesTitle')}
        provenance="Audit-linked activity summary (DEMO)"
      >
        <ul className="divide-y divide-border-light dark:divide-border-dark">
          {data.activities.map((act) => (
            <li key={act.id} className="flex flex-wrap items-center justify-between gap-2 py-2.5 text-xs">
              <div className="flex items-center gap-2">
                <ShieldAlert className="h-3.5 w-3.5 text-brand dark:text-brand-dark" />
                <span className="font-medium">
                  {locale === 'ar' ? act.messageAr : act.messageEn}
                </span>
              </div>
              <div className="flex items-center gap-3 font-mono text-[11px] text-muted-light dark:text-muted-dark">
                <span>{act.actor}</span>
                <span>{act.timestamp}</span>
                <Link to={act.route} className="text-brand hover:underline dark:text-brand-dark">
                  View
                </Link>
              </div>
            </li>
          ))}
        </ul>
      </Panel>
    </div>
  );
}
