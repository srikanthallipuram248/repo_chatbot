import {
  ResponsiveContainer,
  CartesianGrid,
  Tooltip,
  XAxis,
  YAxis,
  LineChart as ReLineChart,
  Line,
} from "recharts";

import ChartContainer from "./ChartContainer";

export interface LineChartData {
  label: string;
  value: number;
}

interface Props {
  title?: string;

  subtitle?: string;

  data: LineChartData[];

  loading?: boolean;
}

export default function LineChart({
  title = "Line Chart",
  subtitle,
  data,
  loading = false,
}: Props) {
  return (
    <ChartContainer
      title={title}
      subtitle={subtitle}
      loading={loading}
      empty={data.length === 0}
    >
      <ResponsiveContainer
        width="100%"
        height="100%"
      >
        <ReLineChart
          data={data}
          margin={{
            top: 20,
            right: 20,
            left: 0,
            bottom: 20,
          }}
        >
                      <CartesianGrid
            strokeDasharray="4 4"
            stroke="#E2E8F0"
            vertical={false}
          />

          <XAxis
            dataKey="label"
            tick={{
              fill: "#64748B",
              fontSize: 13,
            }}
            tickLine={false}
            axisLine={false}
          />

          <YAxis
            tick={{
              fill: "#64748B",
              fontSize: 13,
            }}
            tickLine={false}
            axisLine={false}
          />

          <Tooltip
            cursor={{
              stroke: "#7C3AED",
              strokeDasharray: "4 4",
            }}
            contentStyle={{
              borderRadius: 16,
              border: "1px solid #E2E8F0",
              boxShadow:
                "0 10px 25px rgba(0,0,0,.08)",
            }}
          />

          <Line
            type="monotone"
            dataKey="value"
            stroke="#7C3AED"
            strokeWidth={4}
            dot={{
              r: 5,
              fill: "#7C3AED",
            }}
            activeDot={{
              r: 8,
              fill: "#4F46E5",
            }}
            animationDuration={900}
          />

        </ReLineChart>

      </ResponsiveContainer>

    </ChartContainer>

  );
}