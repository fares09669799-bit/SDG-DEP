import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { PageHeader } from '../components/common/PageHeader';
import { Panel } from '../components/common/Panel';
import { StatusBadge } from '../components/common/StatusBadge';
import { researchGateway } from '../services/researchGateway';
import { usePlatformStore } from '../stores/usePlatformStore';
import type { ApprovalRequestItem } from '../types/domain';

export function ApprovalCenterPage() {
  const { t } = useTranslation();
  const { locale, roleContext, dataSourceMode } = usePlatformStore();
  const queryClient = useQueryClient();
  const [localDecisions, setLocalDecisions] = useState<Record<string, ApprovalRequestItem['status']>>({});
  const [actionError, setActionError] = useState<string | null>(null);

  const { data } = useQuery({
    queryKey: ['approvals', dataSourceMode, roleContext],
    queryFn: () => researchGateway.getApprovals(),
    enabled: dataSourceMode === 'mock' || roleContext !== 'viewer',
  });

  const decideMutation = useMutation({
    mutationFn: (vars: {
      requestId: string;
      decision: 'APPROVED' | 'RETURNED' | 'REJECTED';
      rationale: string;
    }) => researchGateway.decideApproval(vars.requestId, { decision: vars.decision, rationale: vars.rationale }),
    onSuccess: () => {
      setActionError(null);
      void queryClient.invalidateQueries({ queryKey: ['approvals'] });
      void queryClient.invalidateQueries({ queryKey: ['model-registry'] });
      void queryClient.invalidateQueries({ queryKey: ['audit-events'] });
    },
    onError: (err: Error) => {
      setActionError(err.message);
    },
  });

  const canApprove = roleContext === 'principal';

  const handleDecision = (reqId: string, decision: 'APPROVED' | 'RETURNED' | 'REJECTED') => {
    if (dataSourceMode === 'api') {
      decideMutation.mutate({
        requestId: reqId,
        decision,
        rationale: `Governance review decision (${decision}) by Principal Researcher.`,
      });
    } else {
      setLocalDecisions((prev) => ({ ...prev, [reqId]: decision }));
    }
  };

  return (
    <div className="space-y-6">
      <PageHeader title={t('approvals.title')} subtitle={t('approvals.subtitle')} />

      <div
        className={`rounded-md border px-4 py-2.5 text-xs font-medium ${
          canApprove
            ? 'border-emerald-600/40 bg-emerald-50/70 text-emerald-950 dark:bg-emerald-950/30 dark:text-emerald-200'
            : 'border-amber-600/40 bg-amber-50/70 text-amber-950 dark:bg-amber-950/30 dark:text-amber-200'
        }`}
      >
        {canApprove ? t('approvals.principalNotice') : t('approvals.readOnlyNotice')}
      </div>

      {actionError ? (
        <div className="rounded-md border border-rose-500/50 bg-rose-50 px-4 py-2.5 text-xs text-rose-900 dark:bg-rose-950/40 dark:text-rose-200">
          {actionError}
        </div>
      ) : null}

      <div className="space-y-4">
        {data?.map((req) => {
          const effectiveStatus =
            dataSourceMode === 'api' ? req.status : (localDecisions[req.id] ?? req.status);
          return (
            <Panel
              key={req.id}
              title={locale === 'ar' ? req.titleAr : req.titleEn}
              subtitle={`${req.id} · Target: ${req.targetRef} · Submitted by ${req.submittedBy}`}
              action={
                <StatusBadge
                  label={effectiveStatus}
                  tone={
                    effectiveStatus === 'APPROVED'
                      ? 'success'
                      : effectiveStatus === 'PENDING'
                        ? 'warning'
                        : 'danger'
                  }
                />
              }
              provenance={`Submitted at ${req.submittedAt} · Mandatory Checklist: ${req.checklistCompleted ? 'COMPLETE' : 'INCOMPLETE'}`}
            >
              <div className="flex flex-wrap items-center justify-between gap-4 text-xs">
                <p className="max-w-2xl text-muted-light dark:text-muted-dark">
                  {locale === 'ar' ? req.summaryAr : req.summaryEn}
                </p>
                {canApprove && effectiveStatus === 'PENDING' ? (
                  <div className="flex items-center gap-2">
                    <button
                      type="button"
                      disabled={!req.checklistCompleted || decideMutation.isPending}
                      onClick={() => handleDecision(req.id, 'APPROVED')}
                      className="rounded bg-emerald-research px-3 py-1.5 font-medium text-white disabled:cursor-not-allowed disabled:opacity-40"
                    >
                      {dataSourceMode === 'api' ? 'Approve (Persist)' : 'Approve (DEMO Preview)'}
                    </button>
                    <button
                      type="button"
                      disabled={decideMutation.isPending}
                      onClick={() => handleDecision(req.id, 'RETURNED')}
                      className="rounded border border-border-light px-3 py-1.5 font-medium hover:bg-subtle-light dark:border-border-dark dark:hover:bg-subtle-dark"
                    >
                      Return
                    </button>
                  </div>
                ) : null}
              </div>
            </Panel>
          );
        })}
      </div>
    </div>
  );
}
