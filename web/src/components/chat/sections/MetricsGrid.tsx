import {
  ArrowDownRight,
  ArrowUpRight,
  Minus,
} from "lucide-react";

export interface MetricItem {
  label: string;
  value: string | number;
  trend?: "up" | "down" | "neutral";
  change?: string;
  color?:
    | "violet"
    | "green"
    | "blue"
    | "amber"
    | "red";
}

interface Props {
  title?: string;
  metrics: MetricItem[];
}

const colorMap = {
  violet:
    "bg-violet-50 border-violet-200 text-violet-700",

  green:
    "bg-emerald-50 border-emerald-200 text-emerald-700",

  blue:
    "bg-sky-50 border-sky-200 text-sky-700",

  amber:
    "bg-amber-50 border-amber-200 text-amber-700",

  red:
    "bg-red-50 border-red-200 text-red-700",
};

export default function MetricsGrid({
  title = "Highlights",
  metrics,
}: Props) {
  if (!metrics.length) return null;

  return (
    <div className="mb-8">

      {/* Header */}

      <div className="mb-5">

        <h3 className="text-lg font-semibold text-slate-900">
          📊 {title}
        </h3>

        <p className="mt-1 text-sm text-slate-500">
          Important metrics extracted by AI
        </p>

      </div>

      {/* Cards */}

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">

        {metrics.map((metric) => {

          const color =
            colorMap[
              metric.color ??
                "violet"
            ];

          return (

            <div
              key={metric.label}
              className={`rounded-2xl border p-5 shadow-sm ${color}`}
            >

              <div className="text-sm font-medium opacity-80">
                {metric.label}
              </div>

              <div className="mt-3 text-3xl font-bold">
                {metric.value}
              </div>

              {metric.change && (

                <div className="mt-4 flex items-center gap-2 text-sm">

                  {metric.trend === "up" && (
                    <ArrowUpRight size={16} />
                  )}

                  {metric.trend === "down" && (
                    <ArrowDownRight size={16} />
                  )}

                  {metric.trend ===
                    "neutral" && (
                    <Minus size={16} />
                  )}

                  <span>
                    {metric.change}
                  </span>

                </div>

              )}

            </div>

          );
        })}

      </div>

    </div>
  );
}