import { Fragment } from "react";

import { Dialog, Transition } from "@headlessui/react";

import {
  X,
  BarChart3,
  Download,
  FileText,
  Image,
  Table2,
} from "lucide-react";

interface Props {
  open: boolean;

  title?: string;

  chartType?:
    | "line"
    | "bar"
    | "pie"
    | "area"
    | "table";

  onClose: () => void;

  children?: React.ReactNode;
}

export default function VisualizationDialog({
  open,
  title = "Visualization",
  chartType = "bar",
  onClose,
  children,
}: Props) {
  return (
    <Transition.Root
      show={open}
      as={Fragment}
    >
      <Dialog
        as="div"
        className="relative z-[100]"
        onClose={onClose}
      >
        {/* Background */}

        <Transition.Child
          as={Fragment}
          enter="ease-out duration-300"
          enterFrom="opacity-0"
          enterTo="opacity-100"
          leave="ease-in duration-200"
          leaveFrom="opacity-100"
          leaveTo="opacity-0"
        >
          <div className="fixed inset-0 bg-black/40 backdrop-blur-sm" />
        </Transition.Child>

        {/* Dialog */}

        <div className="fixed inset-0 overflow-hidden">

          <div className="flex min-h-full items-center justify-center p-8">

            <Transition.Child
              as={Fragment}
              enter="ease-out duration-300"
              enterFrom="translate-y-6 opacity-0 scale-95"
              enterTo="translate-y-0 opacity-100 scale-100"
              leave="ease-in duration-200"
              leaveFrom="opacity-100 scale-100"
              leaveTo="opacity-0 scale-95"
            >
              <Dialog.Panel
                className="
                  flex
                  h-[88vh]
                  w-full
                  max-w-7xl
                  flex-col
                  overflow-hidden
                  rounded-3xl
                  bg-white
                  shadow-2xl
                "
              >
                                {/* =====================================================
                    Header
                ===================================================== */}

                <div className="flex items-center justify-between border-b border-slate-200 bg-white px-8 py-6">

                  {/* Left */}

                  <div className="flex items-center gap-5">

                    <div
                      className="
                        flex
                        h-14
                        w-14
                        items-center
                        justify-center
                        rounded-2xl
                        bg-gradient-to-br
                        from-violet-600
                        to-indigo-600
                        text-white
                        shadow-lg
                      "
                    >
                      <BarChart3 size={28} />
                    </div>

                    <div>

                      <Dialog.Title className="text-2xl font-bold text-slate-900">
                        {title}
                      </Dialog.Title>

                      <p className="mt-1 text-sm text-slate-500">
                        Interactive AI generated visualization
                      </p>

                    </div>

                  </div>

                  {/* Right */}

                  <div className="flex items-center gap-3">

                    {/* Chart Type */}

                    <span
                      className="
                        rounded-full
                        bg-violet-100
                        px-4
                        py-2
                        text-xs
                        font-semibold
                        uppercase
                        tracking-wide
                        text-violet-700
                      "
                    >
                      {chartType}
                    </span>

                    {/* Export PNG */}

                    <button
                      className="
                        flex
                        items-center
                        gap-2
                        rounded-xl
                        border
                        border-slate-200
                        bg-white
                        px-4
                        py-2
                        text-sm
                        font-medium
                        text-slate-700
                        transition
                        hover:border-violet-300
                        hover:bg-violet-50
                      "
                    >
                      <Image size={16} />

                      PNG

                    </button>

                    {/* Export PDF */}

                    <button
                      className="
                        flex
                        items-center
                        gap-2
                        rounded-xl
                        border
                        border-slate-200
                        bg-white
                        px-4
                        py-2
                        text-sm
                        font-medium
                        text-slate-700
                        transition
                        hover:border-violet-300
                        hover:bg-violet-50
                      "
                    >
                      <FileText size={16} />

                      PDF

                    </button>

                    {/* Export Excel */}

                    <button
                      className="
                        flex
                        items-center
                        gap-2
                        rounded-xl
                        border
                        border-slate-200
                        bg-white
                        px-4
                        py-2
                        text-sm
                        font-medium
                        text-slate-700
                        transition
                        hover:border-violet-300
                        hover:bg-violet-50
                      "
                    >
                      <Table2 size={16} />

                      Excel

                    </button>

                    {/* Download */}

                    <button
                      className="
                        flex
                        items-center
                        gap-2
                        rounded-xl
                        bg-gradient-to-r
                        from-violet-600
                        to-indigo-600
                        px-5
                        py-2
                        text-sm
                        font-semibold
                        text-white
                        shadow-lg
                        transition
                        hover:scale-105
                      "
                    >
                      <Download size={16} />

                      Export

                    </button>

                    {/* Close */}

                    <button
                      onClick={onClose}
                      className="
                        rounded-xl
                        p-3
                        transition
                        hover:bg-slate-100
                      "
                    >
                      <X
                        size={20}
                        className="text-slate-500"
                      />
                    </button>

                  </div>

                </div>
                                {/* =====================================================
                    Content
                ===================================================== */}

                <div className="flex flex-1 overflow-hidden">

                  {/* =======================
                      Main Chart
                  ======================== */}

                  <div className="flex-1 overflow-auto bg-slate-50 p-8">

                    <div
                      className="
                        flex
                        h-full
                        min-h-[600px]
                        items-center
                        justify-center
                        rounded-3xl
                        border
                        border-slate-200
                        bg-white
                        shadow-sm
                      "
                    >

                      {children ? (

                        children

                      ) : (

                        <div className="text-center">

                          <BarChart3
                            size={70}
                            className="mx-auto text-violet-500"
                          />

                          <h3 className="mt-6 text-2xl font-bold text-slate-900">
                            Visualization Preview
                          </h3>

                          <p className="mt-3 max-w-lg text-slate-500">
                            Render your Recharts, Chart.js,
                            ECharts or Plotly component
                            here.
                          </p>

                        </div>

                      )}

                    </div>

                  </div>

                  {/* =======================
                      Right Sidebar
                  ======================== */}

                  <div
                    className="
                      w-[360px]
                      overflow-y-auto
                      border-l
                      border-slate-200
                      bg-white
                    "
                  >

                    {/* AI Summary */}

                    <div className="border-b border-slate-200 p-6">

                      <h3 className="text-lg font-bold text-slate-900">
                        AI Summary
                      </h3>

                      <p className="mt-3 text-sm leading-7 text-slate-600">

                        This visualization was generated
                        automatically from your AI query.

                        It highlights the most important
                        insights and trends available
                        in your data.

                      </p>

                    </div>

                    {/* Quick Statistics */}

                    <div className="border-b border-slate-200 p-6">

                      <h3 className="mb-4 text-lg font-bold">
                        Quick Statistics
                      </h3>

                      <div className="space-y-4">

                        <div className="flex items-center justify-between">

                          <span className="text-slate-500">
                            Records
                          </span>

                          <span className="font-semibold">
                            12,548
                          </span>

                        </div>

                        <div className="flex items-center justify-between">

                          <span className="text-slate-500">
                            Last Updated
                          </span>

                          <span className="font-semibold">
                            Today
                          </span>

                        </div>

                        <div className="flex items-center justify-between">

                          <span className="text-slate-500">
                            Confidence
                          </span>

                          <span className="font-semibold text-green-600">
                            98%
                          </span>

                        </div>

                      </div>

                    </div>

                    {/* Insights */}

                    <div className="p-6">

                      <h3 className="mb-5 text-lg font-bold">
                        Key Insights
                      </h3>

                      <div className="space-y-3">

                        <div className="rounded-xl bg-green-50 p-4 text-sm text-green-700">

                          ✓ Revenue increased compared to
                          previous period.

                        </div>

                        <div className="rounded-xl bg-blue-50 p-4 text-sm text-blue-700">

                          ✓ Highest activity occurred in
                          Q4.

                        </div>

                        <div className="rounded-xl bg-violet-50 p-4 text-sm text-violet-700">

                          ✓ AI recommends reviewing
                          monthly trends.

                        </div>

                      </div>

                    </div>

                  </div>

                </div>
                                {/* =====================================================
                    Footer
                ===================================================== */}

                <div
                  className="
                    flex
                    items-center
                    justify-between
                    border-t
                    border-slate-200
                    bg-slate-50
                    px-8
                    py-5
                  "
                >

                  <div>

                    <h4 className="font-semibold text-slate-900">
                      AI Generated Visualization
                    </h4>

                    <p className="mt-1 text-sm text-slate-500">
                      Review the chart, export it, or continue
                      exploring with additional AI questions.
                    </p>

                  </div>

                  <div className="flex items-center gap-3">

                    <button
                      onClick={onClose}
                      className="
                        rounded-xl
                        border
                        border-slate-300
                        bg-white
                        px-5
                        py-2.5
                        font-medium
                        text-slate-700
                        transition
                        hover:bg-slate-100
                      "
                    >
                      Close
                    </button>

                    <button
                      className="
                        rounded-xl
                        bg-gradient-to-r
                        from-violet-600
                        to-indigo-600
                        px-6
                        py-2.5
                        font-semibold
                        text-white
                        shadow-lg
                        transition-all
                        hover:scale-105
                      "
                    >
                      Ask AI About This Chart
                    </button>

                  </div>

                </div>

              </Dialog.Panel>

            </Transition.Child>

          </div>

        </div>

      </Dialog>

    </Transition.Root>

  );
}