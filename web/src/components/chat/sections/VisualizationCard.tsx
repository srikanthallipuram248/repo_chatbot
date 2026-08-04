import {
  BarChart3,
  ArrowRight,
} from "lucide-react";

interface Props {
  title?: string;
  description?: string;
  chartType?:
    | "line"
    | "bar"
    | "pie"
    | "area"
    | "table";

  onOpen?: () => void;
}

export default function VisualizationCard({
  title = "Visualization Available",
  description = "Interactive charts are available for this response.",
  chartType = "bar",
  onOpen,
}: Props) {
  return (
    <div className="mb-8 overflow-hidden rounded-2xl border border-violet-200 bg-gradient-to-r from-violet-50 via-white to-indigo-50">

      {/* Header */}

      <div className="flex items-center justify-between border-b border-violet-100 px-6 py-5">

        <div className="flex items-center gap-4">

          <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-violet-100">

            <BarChart3
              size={24}
              className="text-violet-600"
            />

          </div>

          <div>

            <h3 className="text-lg font-semibold text-slate-900">
              {title}
            </h3>

            <p className="mt-1 text-sm text-slate-500">
              {description}
            </p>

          </div>

        </div>

        <span className="rounded-full bg-violet-100 px-3 py-1 text-xs font-semibold text-violet-700 uppercase">
          {chartType}
        </span>

      </div>

      {/* Preview */}

      <div className="flex items-center justify-center bg-slate-50 px-6 py-12">

        <div className="flex h-40 w-full max-w-3xl items-center justify-center rounded-2xl border-2 border-dashed border-slate-300 bg-white">

          <div className="text-center">

            <BarChart3
              size={48}
              className="mx-auto text-slate-400"
            />

            <p className="mt-4 text-sm text-slate-500">
              Interactive visualization preview
            </p>

          </div>

        </div>

      </div>

      {/* Footer */}

      <div className="flex justify-end border-t border-slate-100 bg-white px-6 py-4">

        <button
          onClick={onOpen}
          className="
            flex
            items-center
            gap-2
            rounded-xl
            bg-gradient-to-r
            from-violet-600
            to-indigo-600
            px-5
            py-3
            font-semibold
            text-white
            shadow-lg
            transition
            hover:scale-105
          "
        >
          View Visualization

          <ArrowRight size={18} />

        </button>

      </div>

    </div>
  );
}