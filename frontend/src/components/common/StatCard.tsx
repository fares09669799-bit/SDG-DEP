import type { ReactNode } from 'react';

interface StatCardProps {
  label: string;
  value: string;
  meta?: string;
  badge?: ReactNode;
  accent?: 'default' | 'risk' | 'emerald' | 'amber';
}

const ACCENT_TOP: Record<NonNullable<StatCardProps['accent']>, string> = {
  default: 'border-t-brand dark:border-t-brand-dark',
  risk: 'border-t-epistemic-risk',
  emerald: 'border-t-emerald-research',
  amber: 'border-t-epistemic-revised',
};

export function StatCard({
  label,
  value,
  meta,
  badge,
  accent = 'default',
}: StatCardProps) {
  return (
    <div
      className={`rounded-md border border-t-2 border-border-light bg-surface-light p-4 dark:border-border-dark dark:bg-surface-dark ${ACCENT_TOP[accent]}`}
    >
      <div className="flex items-start justify-between gap-2">
        <span className="text-xs font-medium text-muted-light dark:text-muted-dark">{label}</span>
        {badge}
      </div>
      <div className="mt-2 font-mono text-2xl font-semibold tabular-nums text-ink-light dark:text-ink-dark">
        {value}
      </div>
      {meta ? (
        <div className="mt-1.5 text-xs text-muted-light dark:text-muted-dark">{meta}</div>
      ) : null}
    </div>
  );
}
