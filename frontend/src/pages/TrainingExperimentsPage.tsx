import { useQuery } from '@tanstack/react-query';
import { FlaskConical } from 'lucide-react';
import { useTranslation } from 'react-i18next';
import { EmptyState } from '../components/common/EmptyState';
import { PageHeader } from '../components/common/PageHeader';
import { Panel } from '../components/common/Panel';
import { StatusBadge } from '../components/common/StatusBadge';
import { mockResearchService } from '../services/mock/researchService';
import { usePlatformStore } from '../stores/usePlatformStore';

export function TrainingExperimentsPage() {
  const { t } = useTranslation();
  const roleContext = usePlatformStore((s) => s.roleContext);

  const { data } = useQuery({
    queryKey: ['experiments'],
    queryFn: () => mockResearchService.getExperiments(),
  });

  if (roleContext === 'viewer') {
    return (
      <div className="space-y-6">
        <PageHeader title={t('training.title')} subtitle={t('training.subtitle')} />
        <EmptyState message="Read-only Viewer role cannot access isolated experimental training sandboxes." />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <PageHeader title={t('training.title')} subtitle={t('training.subtitle')} />

      <div className="experimental-hatch flex items-center gap-2 rounded-md border border-orange-500/50 p-3 text-xs font-semibold text-orange-950 dark:text-orange-200">
        <FlaskConical className="h-4 w-4 shrink-0" />
        <span>{t('training.isolatedBanner')}</span>
      </div>

      <Panel
        title="Experiment Runs Registry (DEMO)"
        provenance="Isolated Sandbox · Promotion requires Approval Center (/approvals)"
      >
        <div className="overflow-x-auto">
          <table className="w-full text-start text-xs">
            <thead>
              <tr className="border-b border-border-light text-muted-light dark:border-border-dark dark:text-muted-dark">
                <th className="py-2 text-start font-medium">ID</th>
                <th className="py-2 text-start font-medium">Experiment Name</th>
                <th className="py-2 text-start font-medium">Family</th>
                <th className="py-2 text-start font-medium">Horizon</th>
                <th className="py-2 text-start font-medium">DEMO Error</th>
                <th className="py-2 text-start font-medium">Status</th>
                <th className="py-2 text-start font-medium">Submitted</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border-light dark:divide-border-dark">
              {data?.map((exp) => (
                <tr key={exp.id}>
                  <td className="py-2.5 font-mono">{exp.id}</td>
                  <td className="py-2.5 font-medium">{exp.name}</td>
                  <td className="py-2.5">{exp.family}</td>
                  <td className="py-2.5 font-mono">{exp.targetHorizon}</td>
                  <td className="py-2.5 font-mono tabular-nums">{exp.demoErrorMetric.toFixed(2)}</td>
                  <td className="py-2.5">
                    <StatusBadge
                      label={exp.status}
                      tone={
                        exp.status === 'COMPLETED'
                          ? 'success'
                          : exp.status === 'RUNNING'
                            ? 'info'
                            : 'danger'
                      }
                    />
                  </td>
                  <td className="py-2.5 font-mono">
                    {exp.submittedForApproval ? 'Queued in /approvals' : 'Local Only'}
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
