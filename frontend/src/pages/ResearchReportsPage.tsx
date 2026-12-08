import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Download, FileText } from 'lucide-react';
import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { PageHeader } from '../components/common/PageHeader';
import { Panel } from '../components/common/Panel';
import { StatusBadge } from '../components/common/StatusBadge';
import { researchGateway } from '../services/researchGateway';
import { usePlatformStore } from '../stores/usePlatformStore';

export function ResearchReportsPage() {
  const { t } = useTranslation();
  const { locale, roleContext, dataSourceMode, activeVintage } = usePlatformStore();
  const queryClient = useQueryClient();
  const [draftTitleEn, setDraftTitleEn] = useState('Special Regime & Devaluation Risk Brief (DEMO)');
  const [manifestPreview, setManifestPreview] = useState<string | null>(null);

  const { data } = useQuery({
    queryKey: ['research-reports', dataSourceMode, roleContext],
    queryFn: () => researchGateway.getResearchReports(),
  });

  const createDraftMutation = useMutation({
    mutationFn: () =>
      researchGateway.createReportDraft({
        titleAr: `مذكرة بحثية: ${draftTitleEn}`,
        titleEn: draftTitleEn,
        type: 'regime_brief',
        vintageId: activeVintage,
      }),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ['research-reports'] });
      void queryClient.invalidateQueries({ queryKey: ['audit-events'] });
    },
  });

  const submitMutation = useMutation({
    mutationFn: (reportId: string) => researchGateway.submitReport(reportId),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ['research-reports'] });
      void queryClient.invalidateQueries({ queryKey: ['approvals'] });
      void queryClient.invalidateQueries({ queryKey: ['audit-events'] });
    },
  });

  const handleInspectManifest = async (reportId: string) => {
    const bundle = await researchGateway.getReportManifest(reportId);
    setManifestPreview(JSON.stringify(bundle, null, 2));
  };

  const handleExportFormatted = async (reportId: string, fmt: 'markdown' | 'latex') => {
    const exported = await researchGateway.exportReport(reportId, fmt);
    setManifestPreview(exported.content);
  };

  const visibleReports =
    data?.filter((r) => (roleContext === 'viewer' ? r.status === 'PUBLISHED' : true)) ?? [];

  return (
    <div className="space-y-6">
      <PageHeader title={t('reports.title')} subtitle={t('reports.subtitle')} />

      {roleContext !== 'viewer' && dataSourceMode === 'api' ? (
        <Panel
          title="Draft New Reproducible Research Report"
          provenance="Automatically binds active Data Vintage, Approved Models, and AAM Weights"
        >
          <div className="flex flex-wrap items-center gap-3 text-xs">
            <input
              type="text"
              value={draftTitleEn}
              onChange={(e) => setDraftTitleEn(e.target.value)}
              className="min-w-[280px] flex-1 rounded border border-border-light bg-canvas-light px-2.5 py-1.5 dark:border-border-dark dark:bg-canvas-dark"
            />
            <button
              type="button"
              disabled={createDraftMutation.isPending || draftTitleEn.trim().length < 3}
              onClick={() => createDraftMutation.mutate()}
              className="rounded bg-brand px-3 py-1.5 font-medium text-white hover:bg-brand-light disabled:opacity-50 dark:bg-brand-dark dark:text-canvas-dark"
            >
              {createDraftMutation.isPending ? 'Creating Draft...' : 'Create Report Draft'}
            </button>
          </div>
        </Panel>
      ) : null}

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
            <div className="space-y-3 text-xs text-muted-light dark:text-muted-dark">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <FileText className="h-4 w-4 text-brand dark:text-brand-dark" />
                  <span>Date: {rep.publishedAt}</span>
                </div>
                {rep.approvedBy ? <span>Approved by: {rep.approvedBy}</span> : <span>Draft / Review</span>}
              </div>

              {dataSourceMode === 'api' ? (
                <div className="flex flex-wrap gap-2 pt-1">
                  <button
                    type="button"
                    onClick={() => void handleInspectManifest(rep.id)}
                    className="inline-flex items-center gap-1 rounded border border-border-light px-2.5 py-1 font-medium text-ink-light hover:bg-subtle-light dark:border-border-dark dark:text-ink-dark dark:hover:bg-subtle-dark"
                  >
                    <Download className="h-3.5 w-3.5" />
                    <span>Manifest JSON</span>
                  </button>
                  <button
                    type="button"
                    onClick={() => void handleExportFormatted(rep.id, 'markdown')}
                    className="rounded border border-border-light px-2.5 py-1 font-medium hover:bg-subtle-light dark:border-border-dark dark:hover:bg-subtle-dark"
                  >
                    Markdown
                  </button>
                  <button
                    type="button"
                    onClick={() => void handleExportFormatted(rep.id, 'latex')}
                    className="rounded border border-border-light px-2.5 py-1 font-medium hover:bg-subtle-light dark:border-border-dark dark:hover:bg-subtle-dark"
                  >
                    LaTeX / BibTeX
                  </button>
                  {rep.status === 'DRAFT' && roleContext !== 'viewer' ? (
                    <button
                      type="button"
                      onClick={() => submitMutation.mutate(rep.id)}
                      className="rounded bg-emerald-research px-2.5 py-1 font-medium text-white"
                    >
                      Submit for Approval
                    </button>
                  ) : null}
                </div>
              ) : null}
            </div>
          </Panel>
        ))}
      </div>

      {manifestPreview ? (
        <Panel
          title="Reproducibility Manifest Bundle (JSON)"
          provenance="Verifiable snapshot of models, weights, and horizons"
          action={
            <button
              type="button"
              onClick={() => setManifestPreview(null)}
              className="text-xs text-muted-light hover:underline"
            >
              Close
            </button>
          }
        >
          <pre
            dir="ltr"
            className="max-h-72 overflow-auto rounded bg-canvas-light p-3 font-mono text-[11px] dark:bg-canvas-dark"
          >
            {manifestPreview}
          </pre>
        </Panel>
      ) : null}
    </div>
  );
}
