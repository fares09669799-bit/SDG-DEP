import { useTranslation } from 'react-i18next';
import type { EpistemicClass, ThresholdMaturity } from '../../types/domain';

interface EpistemicBadgeProps {
  kind: EpistemicClass;
}

const EPISTEMIC_STYLES: Record<EpistemicClass, string> = {
  observed:
    'border-blue-700/30 bg-blue-50 text-blue-800 dark:border-blue-400/40 dark:bg-blue-950/50 dark:text-blue-200',
  estimated:
    'border-violet-700/30 border-dashed bg-violet-50 text-violet-800 dark:border-violet-400/40 dark:bg-violet-950/50 dark:text-violet-200',
  derived:
    'border-cyan-700/30 border-dotted bg-cyan-50 text-cyan-900 dark:border-cyan-400/40 dark:bg-cyan-950/50 dark:text-cyan-200',
  revised:
    'border-amber-700/40 bg-amber-50 text-amber-900 dark:border-amber-400/40 dark:bg-amber-950/50 dark:text-amber-200',
};

export function EpistemicBadge({ kind }: EpistemicBadgeProps) {
  const { t } = useTranslation();

  return (
    <span
      className={`inline-flex items-center gap-1 rounded border px-2 py-0.5 text-[11px] font-medium ${EPISTEMIC_STYLES[kind]}`}
    >
      <span
        className={`h-1.5 w-1.5 rounded-full ${
          kind === 'observed'
            ? 'bg-blue-600'
            : kind === 'estimated'
              ? 'border border-violet-600 bg-transparent'
              : kind === 'derived'
                ? 'bg-cyan-600'
                : 'bg-amber-600'
        }`}
      />
      <span>{t(`common.epistemic.${kind}`)}</span>
    </span>
  );
}

export function MaturityBadge({ maturity }: { maturity: ThresholdMaturity }) {
  const { t } = useTranslation();
  const isExp = maturity === 'experimental';

  return (
    <span
      className={`inline-flex items-center rounded border px-2 py-0.5 text-[11px] font-medium ${
        isExp
          ? 'experimental-hatch border-orange-600/50 text-orange-900 dark:border-orange-400/50 dark:text-orange-200'
          : 'border-emerald-700/30 bg-emerald-50 text-emerald-900 dark:border-emerald-400/40 dark:bg-emerald-950/50 dark:text-emerald-200'
      }`}
    >
      {t(`common.maturity.${maturity}`)}
    </span>
  );
}
