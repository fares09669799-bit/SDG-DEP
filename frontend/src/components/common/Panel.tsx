import type { ReactNode } from 'react';

interface PanelProps {
  title: string;
  subtitle?: string;
  provenance?: string;
  action?: ReactNode;
  children: ReactNode;
  className?: string;
}

export function Panel({
  title,
  subtitle,
  provenance,
  action,
  children,
  className = '',
}: PanelProps) {
  return (
    <section
      className={`flex flex-col rounded-md border border-border-light bg-surface-light dark:border-border-dark dark:bg-surface-dark ${className}`}
    >
      <header className="flex flex-wrap items-start justify-between gap-2 border-b border-border-light px-4 py-3 dark:border-border-dark">
        <div>
          <h2 className="text-sm font-semibold text-ink-light dark:text-ink-dark">{title}</h2>
          {subtitle ? (
            <p className="mt-0.5 text-xs text-muted-light dark:text-muted-dark">{subtitle}</p>
          ) : null}
        </div>
        {action ? <div className="flex items-center gap-2">{action}</div> : null}
      </header>

      <div className="flex-1 p-4">{children}</div>

      {provenance ? (
        <footer className="border-t border-border-light bg-subtle-light/50 px-4 py-2 font-mono text-[11px] text-muted-light dark:border-border-dark dark:bg-subtle-dark/40 dark:text-muted-dark">
          {provenance}
        </footer>
      ) : null}
    </section>
  );
}
