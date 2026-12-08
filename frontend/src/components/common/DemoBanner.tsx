import { AlertTriangle, FlaskConical } from 'lucide-react';
import { useTranslation } from 'react-i18next';

export function DemoBanner() {
  const { t } = useTranslation();

  return (
    <div
      role="status"
      className="flex flex-wrap items-center justify-between gap-2 border-b border-amber-300/80 bg-amber-50/90 px-4 py-2 text-xs text-amber-950 dark:border-amber-700/60 dark:bg-amber-950/40 dark:text-amber-200"
    >
      <div className="flex items-center gap-2">
        <FlaskConical className="h-4 w-4 shrink-0 text-amber-700 dark:text-amber-300" />
        <span className="rounded border border-amber-500/50 bg-amber-100 px-1.5 py-0.5 font-mono text-[11px] font-semibold uppercase tracking-wide dark:bg-amber-900/60">
          DEMO
        </span>
        <span className="font-medium">{t('common.demoDisclaimer')}</span>
      </div>
      <div className="flex items-center gap-1.5 font-mono text-[11px] text-amber-800 dark:text-amber-300">
        <AlertTriangle className="h-3.5 w-3.5 shrink-0" />
        <span>{t('common.backendDisconnected')}</span>
      </div>
    </div>
  );
}
