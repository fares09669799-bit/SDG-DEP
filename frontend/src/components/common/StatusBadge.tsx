interface StatusBadgeProps {
  label: string;
  tone: 'success' | 'warning' | 'danger' | 'neutral' | 'info';
}

const TONE_MAP: Record<StatusBadgeProps['tone'], string> = {
  success:
    'border-emerald-700/30 bg-emerald-50 text-emerald-800 dark:border-emerald-400/40 dark:bg-emerald-950/50 dark:text-emerald-200',
  warning:
    'border-amber-700/30 bg-amber-50 text-amber-800 dark:border-amber-400/40 dark:bg-amber-950/50 dark:text-amber-200',
  danger:
    'border-rose-700/30 bg-rose-50 text-rose-800 dark:border-rose-400/40 dark:bg-rose-950/50 dark:text-rose-200',
  info: 'border-blue-700/30 bg-blue-50 text-blue-800 dark:border-blue-400/40 dark:bg-blue-950/50 dark:text-blue-200',
  neutral:
    'border-border-light bg-subtle-light text-muted-light dark:border-border-dark dark:bg-subtle-dark dark:text-muted-dark',
};

export function StatusBadge({ label, tone }: StatusBadgeProps) {
  return (
    <span
      className={`inline-flex items-center rounded border px-2 py-0.5 text-[11px] font-medium ${TONE_MAP[tone]}`}
    >
      {label}
    </span>
  );
}
