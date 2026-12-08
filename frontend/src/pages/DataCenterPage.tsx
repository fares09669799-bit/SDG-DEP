import { useQuery } from '@tanstack/react-query';
import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { EpistemicBadge } from '../components/common/EpistemicBadge';
import { PageHeader } from '../components/common/PageHeader';
import { Panel } from '../components/common/Panel';
import { StatusBadge } from '../components/common/StatusBadge';
import { researchGateway } from '../services/researchGateway';
import { usePlatformStore } from '../stores/usePlatformStore';
import type { EpistemicClass } from '../types/domain';

export function DataCenterPage() {
  const { t } = useTranslation();
  const locale = usePlatformStore((s) => s.locale);
  const dataSourceMode = usePlatformStore((s) => s.dataSourceMode);
  const [epistemicFilter, setEpistemicFilter] = useState<'all' | EpistemicClass>('all');

  const { data } = useQuery({
    queryKey: ['data-center-bundle', dataSourceMode],
    queryFn: () => researchGateway.getDataCenterBundle(),
  });

  const filteredObservations =
    data?.observations.filter((obs) =>
      epistemicFilter === 'all' ? true : obs.epistemic === epistemicFilter,
    ) ?? [];

  return (
    <div className="space-y-6">
      <PageHeader
        title={t('dataCenter.title')}
        subtitle={t('dataCenter.subtitle')}
      />

      <div className="rounded-md border border-blue-300/60 bg-blue-50/70 px-4 py-2.5 text-xs text-blue-950 dark:border-blue-800/60 dark:bg-blue-950/30 dark:text-blue-200">
        {t('dataCenter.provenanceNote')}
      </div>

      {/* Data Sources */}
      <Panel
        title={t('dataCenter.sourcesTab')}
        provenance="Provenance Tiering · DEMO Source Catalog"
      >
        <div className="overflow-x-auto">
          <table className="w-full text-start text-xs">
            <thead>
              <tr className="border-b border-border-light text-muted-light dark:border-border-dark dark:text-muted-dark">
                <th className="py-2 text-start font-medium">ID</th>
                <th className="py-2 text-start font-medium">Source</th>
                <th className="py-2 text-start font-medium">Category</th>
                <th className="py-2 text-start font-medium">Tier</th>
                <th className="py-2 text-start font-medium">Completeness</th>
                <th className="py-2 text-start font-medium">Epistemic Classes</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border-light dark:divide-border-dark">
              {data?.sources.map((src) => (
                <tr key={src.id}>
                  <td className="py-2.5 font-mono">{src.id}</td>
                  <td className="py-2.5 font-medium">
                    {locale === 'ar' ? src.nameAr : src.nameEn}
                  </td>
                  <td className="py-2.5 uppercase">{src.category}</td>
                  <td className="py-2.5 font-mono">{src.reliabilityTier}</td>
                  <td className="py-2.5 font-mono tabular-nums">{src.completenessPct}%</td>
                  <td className="py-2.5">
                    <div className="flex flex-wrap gap-1">
                      {src.epistemicMix.map((k) => (
                        <EpistemicBadge key={k} kind={k} />
                      ))}
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Panel>

      {/* Dataset Vintages */}
      <Panel
        title={t('dataCenter.versionsTab')}
        provenance="Immutable Snapshot History (As-Of Vintages)"
      >
        <div className="grid gap-4 md:grid-cols-2">
          {data?.versions.map((ver) => (
            <div
              key={ver.vintageId}
              className="rounded border border-border-light p-3.5 dark:border-border-dark"
            >
              <div className="flex items-center justify-between gap-2">
                <span className="font-mono text-xs font-semibold" dir="ltr">
                  {ver.vintageId}
                </span>
                <StatusBadge
                  label={t(`common.status.${ver.readinessStatus}`)}
                  tone={ver.readinessStatus === 'pass' ? 'success' : 'warning'}
                />
              </div>
              <p className="mt-1.5 text-xs text-muted-light dark:text-muted-dark">
                {locale === 'ar' ? ver.notesAr : ver.notesEn}
              </p>
              <div className="mt-3 grid grid-cols-4 gap-2 border-t border-border-light pt-2.5 font-mono text-[11px] tabular-nums dark:border-border-dark">
                <div>Obs: {ver.observedPct}%</div>
                <div>Est: {ver.estimatedPct}%</div>
                <div>Der: {ver.derivedPct}%</div>
                <div>Rev: {ver.revisedRecords}</div>
              </div>
            </div>
          ))}
        </div>
      </Panel>

      {/* Classified Observations Ledger */}
      <Panel
        title={t('dataCenter.observationsTab')}
        provenance="DEMO Observations Ledger · Filtered by Epistemic State"
        action={
          <select
            value={epistemicFilter}
            onChange={(e) => setEpistemicFilter(e.target.value as 'all' | EpistemicClass)}
            className="rounded border border-border-light bg-canvas-light px-2 py-1 text-xs dark:border-border-dark dark:bg-canvas-dark"
          >
            <option value="all">All Classes</option>
            <option value="observed">{t('common.epistemic.observed')}</option>
            <option value="estimated">{t('common.epistemic.estimated')}</option>
            <option value="derived">{t('common.epistemic.derived')}</option>
            <option value="revised">{t('common.epistemic.revised')}</option>
          </select>
        }
      >
        <div className="overflow-x-auto">
          <table className="w-full text-start text-xs">
            <thead>
              <tr className="border-b border-border-light text-muted-light dark:border-border-dark dark:text-muted-dark">
                <th className="py-2 text-start font-medium">Period</th>
                <th className="py-2 text-start font-medium">Official (DEMO)</th>
                <th className="py-2 text-start font-medium">Parallel (DEMO)</th>
                <th className="py-2 text-start font-medium">Spread %</th>
                <th className="py-2 text-start font-medium">Epistemic Class</th>
                <th className="py-2 text-start font-medium">Confirmed Event / Note</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border-light dark:divide-border-dark">
              {filteredObservations.map((row) => (
                <tr key={row.date}>
                  <td className="py-2.5 font-mono">{row.date}</td>
                  <td className="py-2.5 font-mono tabular-nums">{row.officialRate.toFixed(1)}</td>
                  <td className="py-2.5 font-mono tabular-nums">{row.parallelRate.toFixed(1)}</td>
                  <td className="py-2.5 font-mono tabular-nums">+{row.spreadPct.toFixed(1)}%</td>
                  <td className="py-2.5">
                    <EpistemicBadge kind={row.epistemic} />
                  </td>
                  <td className="py-2.5 text-muted-light dark:text-muted-dark">
                    {row.eventNote ?? '—'}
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
