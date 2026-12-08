import type { ReactNode } from 'react';

interface ChartContainerProps {
  children: ReactNode;
  heightClass?: string;
}

/**
 * Enforces Left-to-Right econometric time-series orientation even inside RTL Arabic pages,
 * preventing timeline inversion while keeping surrounding labels localized.
 */
export function ChartContainer({ children, heightClass = 'h-72' }: ChartContainerProps) {
  return (
    <div dir="ltr" className={`chart-ltr-axis w-full ${heightClass}`}>
      {children}
    </div>
  );
}
