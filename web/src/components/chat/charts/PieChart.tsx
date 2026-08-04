import {
  ResponsiveContainer,
  PieChart as RePieChart,
  Pie,
  Cell,
  Tooltip,
  Legend,
} from "recharts";

import ChartContainer from "./ChartContainer";

export interface PieChartData {
  label: string;
  value: number;
}

interface Props {
  title?: string;

  subtitle?: string;

  data: PieChartData[];

  loading?: boolean;
}

const COLORS = [
  "#7C3AED",
  "#4F46E5",
  "#2563EB",
  "#0EA5E9",
  "#14B8A6",
  "#10B981",
  "#84CC16",
  "#F59E0B",
  "#F97316",
  "#EF4444",
];

export default function PieChart({
  title = "Distribution",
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
        <RePieChart>
                      <Tooltip
            contentStyle={{
              borderRadius: 16,
              border: "1px solid #E2E8F0",
              boxShadow:
                "0 10px 25px rgba(0,0,0,.08)",
            }}
          />

          <Legend />

          <Pie
            data={data}
            dataKey="value"
            nameKey="label"
            outerRadius={150}
            innerRadius={70}
            paddingAngle={3}
            animationDuration={900}
            label
          >
            {data.map((_, index) => (
              <Cell
                key={index}
                fill={
                  COLORS[
                    index %
                      COLORS.length
                  ]
                }
              />
            ))}
          </Pie>

        </RePieChart>

      </ResponsiveContainer>

    </ChartContainer>

  );
}