import {
  ChevronLeft,
  ChevronRight,
} from "lucide-react";

interface Props {
  page: number;
  totalPages: number;
  totalItems: number;
  rowsPerPage: number;
  onPageChange: (page: number) => void;
}

export default function DocumentPagination({
  page,
  totalPages,
  totalItems,
  rowsPerPage,
  onPageChange,
}: Props) {
  if (totalItems === 0) return null;

  const start =
    (page - 1) * rowsPerPage + 1;

  const end = Math.min(
    page * rowsPerPage,
    totalItems,
  );

  const pages = [];

  for (
    let i = 1;
    i <= totalPages;
    i++
  ) {
    pages.push(i);
  }

  return (
    <div className="mt-6 flex flex-col gap-5 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm lg:flex-row lg:items-center lg:justify-between">

      {/* Left */}

      <div>

        <p className="text-sm text-slate-500">
          Showing{" "}
          <span className="font-semibold text-slate-900">
            {start}
          </span>{" "}
          -
          <span className="font-semibold text-slate-900">
            {" "}
            {end}
          </span>{" "}
          of{" "}
          <span className="font-semibold text-slate-900">
            {totalItems}
          </span>{" "}
          documents
        </p>

      </div>

      {/* Right */}

      <div className="flex items-center gap-2">

        {/* Previous */}

        <button
          onClick={() =>
            onPageChange(page - 1)
          }
          disabled={page === 1}
          className="
            flex
            items-center
            gap-2
            rounded-xl
            border
            border-slate-200
            px-4
            py-2
            text-sm
            font-medium
            transition
            hover:bg-slate-100
            disabled:cursor-not-allowed
            disabled:opacity-40
          "
        >
          <ChevronLeft size={16} />
          Previous
        </button>

        {/* Page Numbers */}

        {pages.map((number) => (
          <button
            key={number}
            onClick={() =>
              onPageChange(number)
            }
            className={`h-10 w-10 rounded-xl text-sm font-semibold transition ${
              number === page
                ? "bg-violet-600 text-white"
                : "border border-slate-200 bg-white hover:bg-slate-100"
            }`}
          >
            {number}
          </button>
        ))}

        {/* Next */}

        <button
          onClick={() =>
            onPageChange(page + 1)
          }
          disabled={
            page === totalPages
          }
          className="
            flex
            items-center
            gap-2
            rounded-xl
            border
            border-slate-200
            px-4
            py-2
            text-sm
            font-medium
            transition
            hover:bg-slate-100
            disabled:cursor-not-allowed
            disabled:opacity-40
          "
        >
          Next
          <ChevronRight size={16} />
        </button>

      </div>

    </div>
  );
}