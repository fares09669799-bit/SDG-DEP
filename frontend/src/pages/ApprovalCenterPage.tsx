import { useQuery } from '@tanstack/react-query';
import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { PageHeader } from '../components/common/PageHeader';
import { Panel } from '../components/common/Panel';
import { StatusBadge } from '../components/common/StatusBadge';
import { mockResearchService } from '../services/mock/researchService';
import { usePlatformStore } from '../stores/usePlatformStore';
import type { ApprovalRequestItem } from '../types/domain';

export function ApprovalCenterPage() {
  const { t } = useTranslation();
  const { locale, roleContext } = usePlatformStore();
  const [localDecisions, setLocalDecisions] = useState<Record<string, ApprovalRequestItem['status']>>({});

  const { data } = useQuery({
    queryKey: ['approvals'],
    queryFn: () => mockResearchService.getApprovals(),
  });

  const canApprove = roleContext === 'principal';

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

      <div className="space-y-4">
        {data?.map((req) => {
          const effectiveStatus = localDecisions[req.id] ?? req.status;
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
                      disabled={!req.checklistCompleted}
                      onClick={() =>
                        setLocalDecisions((prev) => ({ ...prev, [req.id]: 'APPROVED' }))
                      }
                      className="rounded bg-emerald-research px-3 py-1.5 font-medium text-white disabled:cursor-not-allowed disabled:opacity-40"
                    >
                      Approve (DEMO Preview)
                    </button>
                    <button
                      type="button"
                      onClick={() =>
                        setLocalDecisions((prev) => ({ ...prev, [req.id]: 'RETURNED' }))
                      }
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
