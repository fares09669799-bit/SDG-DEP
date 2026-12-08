import { useQuery } from '@tanstack/react-query';
import { FileText } from 'lucide-react';
import { useTranslation } from 'react-i18next';
import { PageHeader } from '../components/common/PageHeader';
import { Panel } from '../components/common/Panel';
import { StatusBadge } from '../components/common/StatusBadge';
import { researchGateway } from '../services/researchGateway';
import { usePlatformStore } from '../stores/usePlatformStore';

export function ResearchReportsPage() {
  const { t } = useTranslation();
  const { locale, roleContext, dataSourceMode } = usePlatformStore();

  const { data } = useQuery({
    queryKey: ['research-reports', dataSourceMode, roleContext],
    queryFn: () => researchGateway.getResearchReports(),
  });

  const visibleReports =
    data?.filter((r) => (roleContext === 'viewer' ? r.status === 'PUBLISHED' : true)) ?? [];

  return (
    <div className="space-y-6">
      <PageHeader title={t('reports.title')} subtitle={t('reports.subtitle')} />

      <div className="grid gap-4 md:grid-cols-2">
        {visibleReports.map((rep) => (
          <Panel
            key={rep.id}
            title={locale === 'ar' ? rep.titleAr : rep.titleEn}
            subtitle={`${rep.id} · Author: ${rep.author}`}
            action={
              <StatusBadge
                label={rep.status}
                tone={rep.status === 'PUBLISHED' ? 'success' : 'warning'}
              />
            }
            provenance={`Vintage: ${rep.vintageId} · Manifest: ${rep.manifestHash}`}
          >
            <div className="flex items-center justify-between text-xs text-muted-light dark:text-muted-dark">
              <div className="flex items-center gap-2">
                <FileText className="h-4 w-4 text-brand dark:text-brand-dark" />
                <span>Date: {rep.publishedAt}</span>
              </div>
              {rep.approvedBy ? <span>Approved by: {rep.approvedBy}</span> : <span>Draft / Review</span>}
            </div>
          </Panel>
        ))}
      </div>
    </div>
  );
}
