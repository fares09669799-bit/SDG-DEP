import { useQuery } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { Link } from 'react-router-dom';
import { PageHeader } from '../components/common/PageHeader';
import { Panel } from '../components/common/Panel';
import { StatusBadge } from '../components/common/StatusBadge';
import { researchGateway } from '../services/researchGateway';
import { usePlatformStore } from '../stores/usePlatformStore';

export function ModelRegistryPage() {
  const { t } = useTranslation();
  const locale = usePlatformStore((s) => s.locale);
  const dataSourceMode = usePlatformStore((s) => s.dataSourceMode);
  const roleContext = usePlatformStore((s) => s.roleContext);

  const { data } = useQuery({
    queryKey: ['model-registry', dataSourceMode, roleContext],
    queryFn: () => researchGateway.getModelRegistry(),
  });

  return (
    <div className="space-y-6">
      <PageHeader
        title={t('registry.title')}
        subtitle={t('registry.subtitle')}
        actions={
          <Link
            to="/approvals"
            className="rounded bg-brand px-3 py-1.5 text-xs font-medium text-white hover:bg-brand-light dark:bg-brand-dark dark:text-canvas-dark"
          >
            {t('nav.items.approvals')}
          </Link>
        }
      />

      <div className="rounded-md border border-border-light bg-subtle-light px-4 py-2.5 text-xs dark:border-border-dark dark:bg-subtle-dark">
        {t('registry.noAutoApprovalNotice')}
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        {data?.map((model) => (
          <Panel
            key={model.id}
            title={`${model.name} (${model.version})`}
            subtitle={`${model.family} · Horizons: ${model.horizons.join(', ')}`}
            action={
              <StatusBadge
                label={model.status}
                tone={model.status === 'APPROVED' ? 'success' : 'warning'}
              />
            }
            provenance={
              model.approvedBy
                ? `Approved by ${model.approvedBy} on ${model.approvedAt}`
                : 'Not approved for AAM production inference'
            }
          >
            <div className="space-y-2.5 text-xs">
              <div className="grid grid-cols-3 gap-2 rounded bg-subtle-light p-2.5 font-mono tabular-nums dark:bg-subtle-dark">
                <div>
                  <div className="text-[10px] text-muted-light dark:text-muted-dark">AAM Eligible</div>
                  <div className="font-semibold">{model.aamEligible ? 'YES' : 'NO'}</div>
                </div>
                <div>
                  <div className="text-[10px] text-muted-light dark:text-muted-dark">DEMO RMSE</div>
                  <div className="font-semibold">{model.demoBacktestRmse.toFixed(2)}</div>
                </div>
                <div>
                  <div className="text-[10px] text-muted-light dark:text-muted-dark">Calibration</div>
                  <div className="font-semibold">{model.demoCalibrationScore.toFixed(2)}</div>
                </div>
              </div>
              <p className="text-muted-light dark:text-muted-dark">
                {locale === 'ar' ? model.limitationsAr : model.limitationsEn}
              </p>
            </div>
          </Panel>
        ))}
      </div>
    </div>
  );
}
