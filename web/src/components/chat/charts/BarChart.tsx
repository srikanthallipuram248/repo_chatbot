import {
  ResponsiveContainer,
  CartesianGrid,
  Tooltip,
  XAxis,
  YAxis,
  BarChart as ReBarChart,
  Bar,
} from "recharts";

import ChartContainer from "./ChartContainer";

export interface BarChartData {
  label: string;
  value: number;
}

interface Props {
  title?: string;

  subtitle?: string;

  data: BarChartData[];

  loading?: boolean;
}

export default function BarChart({
  title = "Bar Chart",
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
        <ReBarChart
          data={data}
          margin={{
            top: 20,
            right: 20,
            left: 0,
            bottom: 20,
          }}
        >
                      {/* Grid */}

          <CartesianGrid
            strokeDasharray="4 4"
            stroke="#E2E8F0"
            vertical={false}
          />

          {/* X Axis */}

          <XAxis
            dataKey="label"
            tick={{
              fill: "#64748B",
              fontSize: 13,
            }}
            tickLine={false}
            axisLine={false}
          />

          {/* Y Axis */}

          <YAxis
            tick={{
              fill: "#64748B",
              fontSize: 13,
            }}
            tickLine={false}
            axisLine={false}
          />

          {/* Tooltip */}

          <Tooltip
            cursor={{
              fill: "#F8FAFC",
            }}
            contentStyle={{
              borderRadius: 16,
              border: "1px solid #E2E8F0",
              boxShadow:
                "0 10px 25px rgba(0,0,0,.08)",
            }}
          />

          {/* Gradient */}

          <defs>

            <linearGradient
              id="barGradient"
              x1="0"
              y1="0"
              x2="0"
              y2="1"
            >

              <stop
                offset="0%"
                stopColor="#7C3AED"
              />

              <stop
                offset="100%"
                stopColor="#4F46E5"
              />

            </linearGradient>

          </defs>

          {/* Bars */}

          <Bar
            dataKey="value"
            fill="url(#barGradient)"
            radius={[8, 8, 0, 0]}
            animationDuration={900}
          />

        </ReBarChart>

      </ResponsiveContainer>

    </ChartContainer>

  );
}