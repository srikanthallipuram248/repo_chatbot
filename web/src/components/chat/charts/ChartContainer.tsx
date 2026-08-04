import {
  BarChart3,
  Loader2,
} from "lucide-react";

interface Props {
  title?: string;

  subtitle?: string;

  loading?: boolean;

  empty?: boolean;

  actions?: React.ReactNode;

  children: React.ReactNode;
}

export default function ChartContainer({
  title,
  subtitle,
  loading = false,
  empty = false,
  actions,
  children,
}: Props) {
  return (
    <div
      className="
        overflow-hidden
        rounded-3xl
        border
        border-slate-200
        bg-white
        shadow-sm
      "
    >
      {/* Header */}

      <div
        className="
          flex
          items-center
          justify-between
          border-b
          border-slate-200
          px-6
          py-5
        "
      >
        <div>

          <div className="flex items-center gap-3">

            <div
              className="
                flex
                h-11
                w-11
                items-center
                justify-center
                rounded-xl
                bg-violet-100
              "
            >
              <BarChart3
                size={22}
                className="text-violet-600"
              />
            </div>

            <div>

              <h3 className="text-lg font-bold text-slate-900">
                {title}
              </h3>

              {subtitle && (
                <p className="text-sm text-slate-500">
                  {subtitle}
                </p>
              )}

            </div>

          </div>

        </div>

        {actions && (
          <div>
            {actions}
          </div>
        )}

      </div>
            {/* =====================================================
          Body
      ===================================================== */}

      <div
        className="
          min-h-[450px]
          bg-slate-50
          p-6
        "
      >

        {/* Loading */}

        {loading && (

          <div
            className="
              flex
              h-[420px]
              flex-col
              items-center
              justify-center
            "
          >

            <Loader2
              size={42}
              className="
                animate-spin
                text-violet-600
              "
            />

            <h4 className="mt-6 text-lg font-semibold text-slate-900">
              Preparing Visualization...
            </h4>

            <p className="mt-2 text-slate-500">
              AI is generating your chart.
            </p>

          </div>

        )}

        {/* Empty */}

        {!loading && empty && (

          <div
            className="
              flex
              h-[420px]
              flex-col
              items-center
              justify-center
            "
          >

            <div
              className="
                flex
                h-20
                w-20
                items-center
                justify-center
                rounded-full
                bg-slate-200
              "
            >

              <BarChart3
                size={38}
                className="text-slate-400"
              />

            </div>

            <h4 className="mt-6 text-xl font-semibold text-slate-900">
              No Chart Data Available
            </h4>

            <p className="mt-2 max-w-md text-center text-slate-500">
              AI could not generate a visualization for
              this response.
            </p>

          </div>

        )}

        {/* Chart */}

        {!loading && !empty && (

          <div
            className="
              h-[420px]
              rounded-2xl
              border
              border-slate-200
              bg-white
              p-5
              shadow-sm
            "
          >

            {children}

          </div>

        )}

      </div>

    </div>

  );
}