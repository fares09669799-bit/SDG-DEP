import { useQuery } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { PageHeader } from '../components/common/PageHeader';
import { Panel } from '../components/common/Panel';
import { StatusBadge } from '../components/common/StatusBadge';
import { researchGateway } from '../services/researchGateway';
import { usePlatformStore } from '../stores/usePlatformStore';

export function AuditCenterPage() {
  const { t } = useTranslation();
  const dataSourceMode = usePlatformStore((s) => s.dataSourceMode);
  const roleContext = usePlatformStore((s) => s.roleContext);
  const canReadAudit = dataSourceMode === 'mock' || roleContext !== 'viewer';

  const { data } = useQuery({
    queryKey: ['audit-events', dataSourceMode, roleContext],
    queryFn: () => researchGateway.getAuditEvents(),
    enabled: canReadAudit,
  });

  return (
    <div className="space-y-6">
      <PageHeader title={t('audit.title')} subtitle={t('audit.subtitle')} />

      {!canReadAudit ? (
        <Panel
          title="Governance Access Restricted"
          provenance="Audit trail access requires Principal Researcher or Research Analyst authorization"
        >
          <p className="text-xs text-muted-light dark:text-muted-dark">
            Viewer sessions may inspect approved models and published research reports only. Internal
            audit logs and approval queues are restricted to Principal Researcher and Analyst roles.
          </p>
        </Panel>
      ) : (
        <Panel
          title="Immutable Audit Trail & Reproducibility Manifests (DEMO)"
          provenance="Append-only conceptual ledger · Phase 1 mock log"
        >
          <div className="overflow-x-auto">
            <table className="w-full text-start text-xs">
              <thead>
                <tr className="border-b border-border-light text-muted-light dark:border-border-dark dark:text-muted-dark">
                  <th className="py-2 text-start font-medium">Audit ID</th>
                  <th className="py-2 text-start font-medium">Timestamp</th>
                  <th className="py-2 text-start font-medium">Actor</th>
                  <th className="py-2 text-start font-medium">Action</th>
                  <th className="py-2 text-start font-medium">Target</th>
                  <th className="py-2 text-start font-medium">Manifest Hash</th>
                  <th className="py-2 text-start font-medium">Integrity</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border-light dark:divide-border-dark">
                {data?.map((ev) => (
                  <tr key={ev.id}>
                    <td className="py-2.5 font-mono">{ev.id}</td>
                    <td className="py-2.5 font-mono">{ev.timestamp}</td>
                    <td className="py-2.5">{ev.actor}</td>
                    <td className="py-2.5 font-mono text-[11px]">{ev.actionType}</td>
                    <td className="py-2.5 font-mono">{ev.targetArtifact}</td>
                    <td className="py-2.5 font-mono text-[11px] text-muted-light dark:text-muted-dark">
                      {ev.manifestHash}
                    </td>
                    <td className="py-2.5">
                      <StatusBadge
                        label={ev.integrityVerified ? 'VERIFIED' : 'CHECK'}
                        tone={ev.integrityVerified ? 'success' : 'warning'}
                      />
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Panel>
      )}
    </div>
  );
}
