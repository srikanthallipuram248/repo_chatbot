import {
  RotateCcw,
  Search,
} from "lucide-react";

interface Props {
  search: string;
  type: string;
  status: string;
  sortBy: string;

  onSearchChange: (
    value: string,
  ) => void;

  onTypeChange: (
    value: string,
  ) => void;

  onStatusChange: (
    value: string,
  ) => void;

  onSortChange: (
    value: string,
  ) => void;

  onClearFilters: () => void;
}

export default function DocumentFilters({
  search,
  type,
  status,
  sortBy,
  onSearchChange,
  onTypeChange,
  onStatusChange,
  onSortChange,
  onClearFilters,
}: Props) {
      return (
    <div className="mb-6 rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">

      <div className="grid gap-4 lg:grid-cols-5">

        {/* Search */}

        <div className="relative lg:col-span-2">

          <Search
            size={18}
            className="absolute left-4 top-3.5 text-slate-400"
          />

          <input
            value={search}
            onChange={(e) =>
              onSearchChange(
                e.target.value,
              )
            }
            placeholder="Search documents..."
            className="
              w-full
              rounded-xl
              border
              border-slate-200
              py-3
              pl-11
              pr-4
              outline-none
              transition
              focus:border-violet-500
            "
          />

        </div>

        {/* File Type */}

        <select
          value={type}
          onChange={(e) =>
            onTypeChange(
              e.target.value,
            )
          }
          className="
            rounded-xl
            border
            border-slate-200
            px-4
            outline-none
            focus:border-violet-500
          "
        >
          <option value="all">
            All Types
          </option>

          <option value="pdf">
            PDF
          </option>

          <option value="docx">
            DOCX
          </option>

          <option value="xlsx">
            XLSX
          </option>

          <option value="csv">
            CSV
          </option>

          <option value="pptx">
            PPTX
          </option>

        </select>

        {/* Status */}

        <select
          value={status}
          onChange={(e) =>
            onStatusChange(
              e.target.value,
            )
          }
          className="
            rounded-xl
            border
            border-slate-200
            px-4
            outline-none
            focus:border-violet-500
          "
        >
          <option value="all">
            All Status
          </option>

          <option value="indexed">
            Indexed
          </option>

          <option value="processing">
            Processing
          </option>

          <option value="ready">
            AI Ready
          </option>

          <option value="failed">
            Failed
          </option>

        </select>

        {/* Sort */}

        <select
          value={sortBy}
          onChange={(e) =>
            onSortChange(
              e.target.value,
            )
          }
          className="
            rounded-xl
            border
            border-slate-200
            px-4
            outline-none
            focus:border-violet-500
          "
        >
          <option value="newest">
            Newest
          </option>

          <option value="oldest">
            Oldest
          </option>

          <option value="name">
            Name
          </option>

          <option value="size">
            File Size
          </option>

          <option value="type">
            Type
          </option>

        </select>

      </div>
            {/* Footer */}

      <div className="mt-5 flex items-center justify-between border-t border-slate-200 pt-5">

        <p className="text-sm text-slate-500">
          Filter your uploaded documents
        </p>

        <button
          onClick={onClearFilters}
          className="
            inline-flex
            items-center
            gap-2
            rounded-xl
            border
            border-slate-200
            px-4
            py-2
            text-sm
            font-medium
            text-slate-600
            transition
            hover:border-violet-300
            hover:bg-violet-50
            hover:text-violet-700
          "
        >
          <RotateCcw size={16} />
          Clear Filters
        </button>

      </div>

    </div>
  );
}