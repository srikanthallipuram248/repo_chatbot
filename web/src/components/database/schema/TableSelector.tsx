import { useMemo, useState } from "react";

import {
  ArrowRight,
  Database,
  HardDrive,
  Rows3,
  Search,
  Star,
} from "lucide-react";

interface Props {
  connection?: {
    database?: string;
  };

  onStartIndex: () => void;
}

interface TableInfo {
  name: string;
  rows: string;
  size: string;
  recommended: boolean;
}

const TABLES: TableInfo[] = [
  {
    name: "users",
    rows: "1.2 M",
    size: "280 MB",
    recommended: true,
  },
  {
    name: "orders",
    rows: "846 K",
    size: "190 MB",
    recommended: true,
  },
  {
    name: "products",
    rows: "18 K",
    size: "15 MB",
    recommended: true,
  },
  {
    name: "payments",
    rows: "201 K",
    size: "62 MB",
    recommended: false,
  },
  {
    name: "audit_logs",
    rows: "5.6 M",
    size: "1.1 GB",
    recommended: false,
  },
  {
    name: "notifications",
    rows: "92 K",
    size: "24 MB",
    recommended: false,
  },
];

export default function TableSelector({
  connection,
  onStartIndex,
}: Props) {
  const [search, setSearch] = useState("");

  const [selected, setSelected] = useState<string[]>(
    TABLES.map((table) => table.name),
  );

  const filtered = useMemo(() => {
    return TABLES.filter((table) =>
      table.name
        .toLowerCase()
        .includes(search.toLowerCase()),
    );
  }, [search]);

  const toggleTable = (name: string) => {
    setSelected((prev) =>
      prev.includes(name)
        ? prev.filter((item) => item !== name)
        : [...prev, name],
    );
  };

  return (
    <div className="space-y-8">
      {/* Header */}

      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">
            Select Tables
          </h1>

          <p className="mt-2 text-slate-500">
            Choose which tables AI should
            index.
          </p>
        </div>

        <div className="rounded-2xl bg-violet-50 px-6 py-4 text-center">
          <p className="text-sm text-violet-600">
            Selected
          </p>

          <p className="text-3xl font-bold text-violet-700">
            {selected.length}
          </p>
        </div>
      </div>

      {/* Toolbar */}

      <div className="flex flex-wrap items-center gap-4 rounded-3xl border border-slate-200 bg-white p-5 shadow-sm">
        <div className="relative flex-1">
          <Search
            size={18}
            className="absolute left-4 top-3.5 text-slate-400"
          />

          <input
            value={search}
            onChange={(e) =>
              setSearch(e.target.value)
            }
            placeholder="Search tables..."
            className="w-full rounded-xl border border-slate-200 py-3 pl-11 pr-4 outline-none focus:border-violet-500"
          />
        </div>

        <button
          onClick={() =>
            setSelected(
              TABLES.map(
                (table) => table.name,
              ),
            )
          }
          className="rounded-xl border border-violet-500 px-5 py-3 font-medium text-violet-600 hover:bg-violet-50"
        >
          Select All
        </button>

        <button
          onClick={() => setSelected([])}
          className="rounded-xl border border-slate-300 px-5 py-3 font-medium hover:bg-slate-100"
        >
          Clear
        </button>
      </div>

      {/* Table Cards */}

      <div className="grid gap-6 md:grid-cols-2 xl:grid-cols-3">
        {filtered.map((table) => {
          const checked =
            selected.includes(table.name);

          return (
            <button
              key={table.name}
              type="button"
              onClick={() =>
                toggleTable(table.name)
              }
              className={[
                "rounded-3xl",
                "border",
                "bg-white",
                "p-6",
                "text-left",
                "shadow-sm",
                "transition-all",
                checked
                  ? "border-violet-500 ring-2 ring-violet-100"
                  : "border-slate-200 hover:border-violet-300 hover:shadow-lg",
              ].join(" ")}
            >
              <div className="flex items-center justify-between">
                <Database className="text-violet-600" />

                <input
                  type="checkbox"
                  checked={checked}
                  readOnly
                />
              </div>

              <h3 className="mt-6 text-xl font-semibold">
                {table.name}
              </h3>

              <div className="mt-5 space-y-3 text-sm text-slate-500">
                <div className="flex items-center gap-2">
                  <Rows3 size={16} />
                  {table.rows}
                </div>

                <div className="flex items-center gap-2">
                  <HardDrive size={16} />
                  {table.size}
                </div>
              </div>

              {table.recommended && (
                <div className="mt-5 inline-flex items-center gap-2 rounded-full bg-green-100 px-3 py-1 text-sm font-medium text-green-700">
                  <Star size={14} />
                  Recommended
                </div>
              )}
            </button>
          );
        })}
      </div>

      {/* Footer */}

      <div className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
        <div className="flex items-center justify-between">
          <div>
            <p className="text-sm text-slate-500">
              Database
            </p>

            <p className="mt-1 text-lg font-semibold">
              {connection?.database ??
                "sales_db"}
            </p>
          </div>

          <button
            disabled={selected.length === 0}
            onClick={onStartIndex}
            className="flex items-center gap-2 rounded-xl bg-gradient-to-r from-violet-600 to-indigo-600 px-8 py-3 font-semibold text-white shadow-lg transition hover:scale-105 disabled:cursor-not-allowed disabled:opacity-50"
          >
            Start AI Indexing

            <ArrowRight size={18} />
          </button>
        </div>
      </div>
    </div>
  );
}