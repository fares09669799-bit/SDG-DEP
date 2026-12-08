import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import type { DataSeriesPoint } from '../../types/domain';
import { ChartContainer } from './ChartContainer';

interface ExchangeTrendChartProps {
  data: DataSeriesPoint[];
  officialLabel: string;
  parallelLabel: string;
}

export function ExchangeTrendChart({
  data,
  officialLabel,
  parallelLabel,
}: ExchangeTrendChartProps) {
  return (
    <ChartContainer heightClass="h-72">
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={data} margin={{ top: 10, right: 16, left: 0, bottom: 4 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="rgba(148, 163, 184, 0.25)" />
          <XAxis dataKey="date" tick={{ fontSize: 11 }} stroke="#64748B" />
          <YAxis tick={{ fontSize: 11 }} stroke="#64748B" domain={['auto', 'auto']} />
          <Tooltip
            contentStyle={{
              fontSize: '12px',
              borderRadius: '6px',
              borderColor: '#CBD5E1',
            }}
          />
          <Legend wrapperStyle={{ fontSize: '12px' }} />
          <Line
            type="monotone"
            dataKey="officialRate"
            name={officialLabel}
            stroke="#1D4ED8"
            strokeWidth={2}
            dot={{ r: 3 }}
          />
          <Line
            type="monotone"
            dataKey="parallelRate"
            name={parallelLabel}
            stroke="#6D28D9"
            strokeWidth={2}
            strokeDasharray="5 4"
            dot={{ r: 3 }}
          />
        </LineChart>
      </ResponsiveContainer>
    </ChartContainer>
  );
}
