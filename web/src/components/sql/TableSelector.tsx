import { useMemo, useState } from "react";

import {
  ArrowRight,
  Database,
  Search,
  Table2,
} from "lucide-react";

interface Props {
  connection?: {
    database?: string;
    host?: string;
    databaseType?: string;
  };
  onStartIndex: () => void;
}

const SAMPLE_TABLES = [
  "users",
  "roles",
  "permissions",
  "products",
  "categories",
  "orders",
  "order_items",
  "payments",
  "customers",
  "employees",
  "suppliers",
  "inventory",
  "audit_logs",
  "notifications",
  "settings",
];

export default function TableSelector({
  connection,
  onStartIndex,
}: Props) {
  const [search, setSearch] =
    useState("");

  const [selectedTables, setSelectedTables] =
    useState<string[]>(SAMPLE_TABLES);

  const filteredTables = useMemo(() => {
    return SAMPLE_TABLES.filter((table) =>
      table
        .toLowerCase()
        .includes(search.toLowerCase()),
    );
  }, [search]);

  const toggleTable = (
    table: string,
  ) => {
    setSelectedTables((prev) =>
      prev.includes(table)
        ? prev.filter(
            (item) => item !== table,
          )
        : [...prev, table],
    );
  };

  const selectAll = () => {
    setSelectedTables(SAMPLE_TABLES);
  };

  const clearAll = () => {
    setSelectedTables([]);
  };

  return (
    <div className="mx-auto max-w-6xl space-y-8">

      {/* Header */}

      <div>

        <h2 className="text-3xl font-bold text-slate-900">
          Select Tables
        </h2>

        <p className="mt-2 text-slate-500">
          Choose the tables you want
          AI to index.
        </p>

      </div>

      {/* Statistics */}

      <div className="grid gap-5 md:grid-cols-3">

        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">

          <p className="text-sm text-slate-500">
            Total Tables
          </p>

          <p className="mt-2 text-3xl font-bold">
            {SAMPLE_TABLES.length}
          </p>

        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">

          <p className="text-sm text-slate-500">
            Selected
          </p>

          <p className="mt-2 text-3xl font-bold text-violet-600">
            {selectedTables.length}
          </p>

        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">

          <p className="text-sm text-slate-500">
            Database
          </p>

          <p className="mt-2 text-xl font-semibold">
            {connection?.database ??
              "chatbot"}
          </p>

        </div>

      </div>

      {/* Table List */}

      <div className="rounded-3xl border border-slate-200 bg-white shadow-sm">

        {/* Toolbar */}

        <div className="border-b border-slate-200 p-6">

          <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">

            <div className="relative w-full lg:max-w-md">

              <Search
                size={18}
                className="absolute left-4 top-3.5 text-slate-400"
              />

              <input
                value={search}
                onChange={(e) =>
                  setSearch(
                    e.target.value,
                  )
                }
                placeholder="Search tables..."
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

            <div className="flex gap-3">

              <button
                onClick={selectAll}
                className="rounded-xl border border-violet-500 px-4 py-2 font-medium text-violet-600 hover:bg-violet-50"
              >
                Select All
              </button>

              <button
                onClick={clearAll}
                className="rounded-xl border border-slate-300 px-4 py-2 font-medium hover:bg-slate-100"
              >
                Clear
              </button>

            </div>

          </div>

        </div>

        {/* Tables */}

        <div className="grid gap-4 p-6 md:grid-cols-2 lg:grid-cols-3">

          {filteredTables.map((table) => {

            const checked =
              selectedTables.includes(
                table,
              );

            return (
              <label
                key={table}
                className={`
                  cursor-pointer
                  rounded-2xl
                  border
                  p-5
                  transition-all
                  ${
                    checked
                      ? "border-violet-500 bg-violet-50"
                      : "border-slate-200 hover:border-violet-300"
                  }
                `}
              >

                <div className="flex items-center gap-3">

                  <input
                    type="checkbox"
                    checked={checked}
                    onChange={() =>
                      toggleTable(
                        table,
                      )
                    }
                    className="h-5 w-5 rounded"
                  />

                  <Database
                    size={18}
                    className="text-violet-600"
                  />

                  <span className="font-medium">
                    {table}
                  </span>

                </div>

                <div className="mt-4 flex items-center gap-2 text-sm text-slate-500">

                  <Table2 size={16} />

                  Sample table

                </div>

              </label>
            );
          })}

        </div>

      </div>

      {/* Footer */}

      <div className="flex justify-end">

        <button
          disabled={
            selectedTables.length === 0
          }
          onClick={onStartIndex}
          className="
            flex
            items-center
            gap-2
            rounded-xl
            bg-gradient-to-r
            from-violet-600
            to-indigo-600
            px-8
            py-3
            font-semibold
            text-white
            shadow-lg
            transition
            hover:scale-105
            disabled:cursor-not-allowed
            disabled:opacity-50
          "
        >
          Start AI Indexing

          <ArrowRight size={18} />

        </button>

      </div>

    </div>
  );
}