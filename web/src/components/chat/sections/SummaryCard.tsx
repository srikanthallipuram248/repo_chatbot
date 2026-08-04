import { Sparkles } from "lucide-react";

interface SummaryCardProps {
  title?: string;
  summary: string;
}

export default function SummaryCard({
  title = "Summary",
  summary,
}: SummaryCardProps) {
  if (!summary.trim()) return null;

  return (
    <div
      className="
        mb-8
        overflow-hidden
        rounded-2xl
        border
        border-violet-100
        bg-gradient-to-r
        from-violet-50
        via-white
        to-indigo-50
        shadow-sm
      "
    >
      {/* Header */}

      <div className="flex items-center gap-3 border-b border-violet-100 px-6 py-4">

        <div
          className="
            flex
            h-10
            w-10
            items-center
            justify-center
            rounded-xl
            bg-violet-100
          "
        >
          <Sparkles
            size={20}
            className="text-violet-600"
          />
        </div>

        <div>

          <h3 className="text-lg font-semibold text-slate-900">
            {title}
          </h3>

          <p className="text-sm text-slate-500">
            AI generated overview
          </p>

        </div>

      </div>

      {/* Body */}

      <div className="px-6 py-5">

        <p className="text-[15px] leading-8 text-slate-700">
          {summary}
        </p>

      </div>

    </div>
  );
}