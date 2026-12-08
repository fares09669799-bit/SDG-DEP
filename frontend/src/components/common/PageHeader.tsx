import type { ReactNode } from 'react';
import { usePlatformStore } from '../../stores/usePlatformStore';

interface PageHeaderProps {
  title: string;
  subtitle: string;
  badge?: ReactNode;
  actions?: ReactNode;
}

export function PageHeader({ title, subtitle, badge, actions }: PageHeaderProps) {
  const activeVintage = usePlatformStore((s) => s.activeVintage);

  return (
    <div className="mb-5 flex flex-wrap items-start justify-between gap-3 border-b border-border-light pb-4 dark:border-border-dark">
      <div className="space-y-1">
        <div className="flex flex-wrap items-center gap-2">
          <h1 className="text-xl font-bold tracking-tight text-ink-light dark:text-ink-dark">
            {title}
          </h1>
          <span className="rounded border border-amber-500/40 bg-amber-50 px-1.5 py-0.5 font-mono text-[11px] font-semibold text-amber-800 dark:bg-amber-950/50 dark:text-amber-200">
            DEMO
          </span>
          {badge}
        </div>
        <p className="text-sm text-muted-light dark:text-muted-dark">{subtitle}</p>
      </div>

      <div className="flex flex-wrap items-center gap-2">
        <span
          dir="ltr"
          className="rounded border border-border-light bg-subtle-light px-2.5 py-1 font-mono text-xs text-muted-light dark:border-border-dark dark:bg-subtle-dark dark:text-muted-dark"
        >
          {activeVintage}
        </span>
        {actions}
      </div>
    </div>
  );
}
