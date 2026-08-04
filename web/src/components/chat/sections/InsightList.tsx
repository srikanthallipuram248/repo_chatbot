interface Props {
  insights: string[];
}

export default function InsightList({
  insights,
}: Props) {
  return (
    <div>
      <h3 className="mb-4 text-lg font-semibold text-slate-900">
        💡 Key Insights
      </h3>

      <div className="space-y-3">
        {insights.map((item, index) => (
          <div
            key={index}
            className="
              rounded-xl
              border
              border-emerald-200
              bg-emerald-50
              px-4
              py-3
              text-sm
              text-slate-700
            "
          >
            ✓ {item}
          </div>
        ))}
      </div>
    </div>
  );
}