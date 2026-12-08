import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import type { AAMWeightEntry } from '../../types/domain';
import { ChartContainer } from './ChartContainer';

interface AAMWeightsChartProps {
  weights: AAMWeightEntry[];
}

export function AAMWeightsChart({ weights }: AAMWeightsChartProps) {
  const chartData = weights.map((w) => ({
    name: w.modelName.replace(' (DEMO)', ''),
    weightPct: Number((w.weight * 100).toFixed(1)),
    minPct: Number((w.minBound * 100).toFixed(1)),
    maxPct: Number((w.maxBound * 100).toFixed(1)),
  }));

  return (
    <ChartContainer heightClass="h-64">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={chartData} layout="vertical" margin={{ top: 8, right: 20, left: 20, bottom: 4 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="rgba(148, 163, 184, 0.25)" />
          <XAxis type="number" domain={[0, 100]} tick={{ fontSize: 11 }} unit="%" stroke="#64748B" />
          <YAxis type="category" dataKey="name" width={135} tick={{ fontSize: 11 }} stroke="#64748B" />
          <Tooltip
            formatter={(value: number | string) => [`${value}%`, 'Weight (DEMO)']}
            contentStyle={{ fontSize: '12px', borderRadius: '6px' }}
          />
          <Bar dataKey="maxPct" name="Max Policy Cap %" fill="rgba(148, 163, 184, 0.28)" radius={[0, 3, 3, 0]} />
          <Bar dataKey="weightPct" name="Active Weight %" fill="#163A5F" radius={[0, 3, 3, 0]} />
        </BarChart>
      </ResponsiveContainer>
    </ChartContainer>
  );
}
