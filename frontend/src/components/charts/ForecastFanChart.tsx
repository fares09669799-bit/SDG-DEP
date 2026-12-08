import {
  Area,
  CartesianGrid,
  ComposedChart,
  Line,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import type { ForecastSeriesPoint } from '../../types/domain';
import { ChartContainer } from './ChartContainer';

interface ForecastFanChartProps {
  data: ForecastSeriesPoint[];
  isExploratory: boolean;
}

export function ForecastFanChart({ data, isExploratory }: ForecastFanChartProps) {
  const transformed = data.map((point) => ({
    stepLabel: point.stepLabel,
    historicalRate: point.historicalRate,
    demoMedian: point.demoMedian,
    band95: point.demoInterval95 ?? null,
    band80: point.demoInterval80 ?? null,
  }));

  return (
    <ChartContainer heightClass="h-80">
      <ResponsiveContainer width="100%" height="100%">
        <ComposedChart data={transformed} margin={{ top: 12, right: 20, left: 4, bottom: 4 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="rgba(148, 163, 184, 0.25)" />
          <XAxis dataKey="stepLabel" tick={{ fontSize: 11 }} stroke="#64748B" />
          <YAxis tick={{ fontSize: 11 }} stroke="#64748B" domain={['auto', 'auto']} />
          <Tooltip contentStyle={{ fontSize: '12px', borderRadius: '6px' }} />
          <ReferenceLine
            x="T0"
            stroke="#9F1239"
            strokeDasharray="4 4"
            label={{ value: 'Forecast Origin T0', position: 'top', fontSize: 10, fill: '#9F1239' }}
          />
          <Area
            type="monotone"
            dataKey="band95"
            name="95% Uncertainty Placeholder (DEMO)"
            fill={isExploratory ? 'rgba(194, 65, 12, 0.14)' : 'rgba(22, 58, 95, 0.12)'}
            stroke="none"
          />
          <Area
            type="monotone"
            dataKey="band80"
            name="80% Uncertainty Placeholder (DEMO)"
            fill={isExploratory ? 'rgba(194, 65, 12, 0.24)' : 'rgba(22, 58, 95, 0.22)'}
            stroke="none"
          />
          <Line
            type="monotone"
            dataKey="historicalRate"
            name="Historical Placeholder (DEMO)"
            stroke="#1D4ED8"
            strokeWidth={2.2}
            dot={{ r: 3 }}
          />
          <Line
            type="monotone"
            dataKey="demoMedian"
            name={isExploratory ? 'Exploratory Median (DEMO)' : 'AAM Median Placeholder (DEMO)'}
            stroke={isExploratory ? '#C2410C' : '#1F6E5C'}
            strokeWidth={2.2}
            strokeDasharray="5 4"
            dot={{ r: 3 }}
          />
        </ComposedChart>
      </ResponsiveContainer>
    </ChartContainer>
  );
}
