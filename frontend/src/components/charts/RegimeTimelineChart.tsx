import {
  Area,
  AreaChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import type { RegimeTimelinePoint } from '../../types/domain';
import { ChartContainer } from './ChartContainer';

export function RegimeTimelineChart({ data }: { data: RegimeTimelinePoint[] }) {
  const formatted = data.map((d) => ({
    period: d.period,
    calmPct: Number((d.calmProb * 100).toFixed(0)),
    pressurePct: Number((d.pressureProb * 100).toFixed(0)),
    shockPct: Number((d.shockProb * 100).toFixed(0)),
  }));

  return (
    <ChartContainer heightClass="h-72">
      <ResponsiveContainer width="100%" height="100%">
        <AreaChart data={formatted} margin={{ top: 10, right: 16, left: 0, bottom: 4 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="rgba(148, 163, 184, 0.25)" />
          <XAxis dataKey="period" tick={{ fontSize: 11 }} stroke="#64748B" />
          <YAxis domain={[0, 100]} unit="%" tick={{ fontSize: 11 }} stroke="#64748B" />
          <Tooltip contentStyle={{ fontSize: '12px', borderRadius: '6px' }} />
          <Legend wrapperStyle={{ fontSize: '12px' }} />
          <Area
            type="monotone"
            dataKey="calmPct"
            stackId="1"
            name="Calm / Baseline (DEMO)"
            stroke="#1F6E5C"
            fill="rgba(31, 110, 92, 0.35)"
          />
          <Area
            type="monotone"
            dataKey="pressurePct"
            stackId="1"
            name="Liquidity Pressure (DEMO)"
            stroke="#B45309"
            fill="rgba(180, 83, 9, 0.35)"
          />
          <Area
            type="monotone"
            dataKey="shockPct"
            stackId="1"
            name="Severe Shock Risk (DEMO)"
            stroke="#9F1239"
            fill="rgba(159, 18, 57, 0.35)"
          />
        </AreaChart>
      </ResponsiveContainer>
    </ChartContainer>
  );
}
