import { useEffect, useMemo, useState } from "react";

import {
  ArrowRight,
  CheckCircle2,
  Circle,
  Database,
  HardDrive,
  Rows3,
  Search,
  Star,
} from "lucide-react";

import {
  useAppDispatch,
  useAppSelector,
} from "../../../redux/hooks";

import {
  loadTables,
  selectActiveConnection,
  selectDatabaseLoading,
  selectDatabaseTables,
  startIndexing,
} from "../../../redux/database";

interface Props {
  onStartIndex: () => void;
}

export default function TableSelector({
  onStartIndex,
}: Props) {
  const dispatch = useAppDispatch();

  const loading = useAppSelector(
    selectDatabaseLoading,
  );

  const connection = useAppSelector(
    selectActiveConnection,
  );

  const tables = useAppSelector(selectDatabaseTables);

  const [search, setSearch] =
    useState("");

  const [selected, setSelected] =
    useState<string[]>([]);

  // -----------------------------------------
  // Load Tables
  // -----------------------------------------

  useEffect(() => {
    if (!connection?.id) return;

    dispatch(
      loadTables(
        connection.id,
      ) as any,
    );
  }, [
    dispatch,
    connection,
  ]);

  // -----------------------------------------
  // Select all by default
  // -----------------------------------------

  useEffect(() => {
    if (!tables.length) return;

    setSelected(
      tables.map(
        (table: any) => table.name,
      ),
    );
  }, [tables]);

  // -----------------------------------------
  // Search
  // -----------------------------------------

  const filtered = useMemo(() => {

    return tables.filter(
      (table: any) =>
        table.name
          .toLowerCase()
          .includes(
            search.toLowerCase(),
          ),
    );

  }, [
    tables,
    search,
  ]);

  // -----------------------------------------
  // Toggle
  // -----------------------------------------

  const toggleTable = (
    tableName: string,
  ) => {

    setSelected((prev) =>
      prev.includes(tableName)
        ? prev.filter(
            (item) =>
              item !== tableName,
          )
        : [
            ...prev,
            tableName,
          ],
    );

  };

  // -----------------------------------------
  // Select All
  // -----------------------------------------

  const handleSelectAll =
    () => {

      setSelected(
        tables.map(
          (table: any) =>
            table.name,
        ),
      );

    };

  // -----------------------------------------
  // Clear
  // -----------------------------------------

  const handleClear = () => {

    setSelected([]);

  };

  // -----------------------------------------
  // Start Indexing
  // -----------------------------------------

  const handleStartIndexing =
    async () => {

      if (!connection?.id) return;

      try {

        await dispatch(
          startIndexing(
            connection.id,
            selected,
          ) as any,
        );

        onStartIndex();

      } catch (error) {

        console.error(error);

      }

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
          Choose which tables should be indexed by AI.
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

    <div className="rounded-3xl border border-slate-200 bg-white p-5 shadow-sm">

      <div className="flex flex-wrap items-center gap-4">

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

        <button
          onClick={handleSelectAll}
          className="
            rounded-xl
            border
            border-violet-500
            px-5
            py-3
            font-medium
            text-violet-600
            hover:bg-violet-50
          "
        >
          Select All
        </button>

        <button
          onClick={handleClear}
          className="
            rounded-xl
            border
            border-slate-300
            px-5
            py-3
            font-medium
            hover:bg-slate-100
          "
        >
          Clear
        </button>

      </div>

    </div>

    {/* Loading */}

    {loading && (

      <div className="rounded-3xl border border-slate-200 bg-white p-16 shadow-sm">

        <div className="flex flex-col items-center">

          <div className="h-16 w-16 animate-spin rounded-full border-4 border-violet-200 border-t-violet-600" />

          <p className="mt-6 text-lg font-semibold">
            Loading database tables...
          </p>

        </div>

      </div>

    )}

    {/* Empty */}

    {!loading &&
      filtered.length === 0 && (

        <div className="rounded-3xl border border-dashed border-slate-300 bg-white p-16 text-center">

          <Database
            size={60}
            className="mx-auto text-slate-300"
          />

          <h2 className="mt-6 text-2xl font-bold">
            No Tables Found
          </h2>

          <p className="mt-2 text-slate-500">
            Try another search.
          </p>

        </div>

      )}

    {/* Tables */}

    {!loading &&
      filtered.length > 0 && (

        <div className="grid gap-6 md:grid-cols-2 xl:grid-cols-3">

          {filtered.map((table: any) => {

            const checked =
              selected.includes(
                table.name,
              );

            return (

              <button
                key={table.name}
                type="button"
                onClick={() =>
                  toggleTable(
                    table.name,
                  )
                }
                className={[
                  "rounded-3xl",
                  "border",
                  "bg-white",
                  "p-6",
                  "text-left",
                  "shadow-sm",
                  "transition-all",
                  "hover:-translate-y-1",
                  "hover:shadow-lg",

                  checked
                    ? "border-violet-500 ring-2 ring-violet-100"

                    : "border-slate-200 hover:border-violet-300",
                ].join(" ")}
              >

                <div className="flex items-center justify-between">

                  <div className="rounded-xl bg-violet-100 p-3">

                    <Database className="text-violet-600" />

                  </div>

                  <input
                    checked={checked}
                    readOnly
                    type="checkbox"
                  />

                </div>

                <h3 className="mt-6 text-xl font-semibold">

                  {table.name}

                </h3>

                <div className="mt-5 space-y-3 text-sm text-slate-500">

                  <div className="flex items-center gap-2">

                    <Rows3 size={16} />

                    {(table.rows ?? 0).toLocaleString()} rows

                  </div>

                  <div className="flex items-center gap-2">

                    <HardDrive size={16} />

                    {table.size ?? "-"}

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

      )}

    {/* Footer */}

    <div className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">

      <div className="flex items-center justify-between">

        <div>

          <p className="text-sm text-slate-500">
            Database
          </p>

          <p className="mt-1 text-lg font-semibold">
            {connection?.database ?? "-"}
          </p>

        </div>

        <button
          disabled={
            selected.length === 0 ||
            loading
          }
          onClick={
            handleStartIndexing
          }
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

  </div>
);

{filtered.map((table: any) => {

  const checked =
    selected.includes(table.name);

  return (

    <button
      key={table.name}
      type="button"
      disabled={loading}
      onClick={() =>
        toggleTable(table.name)
      }
      className={[
        "group",
        "rounded-3xl",
        "border",
        "bg-white",
        "p-6",
        "text-left",
        "shadow-sm",
        "transition-all",
        "duration-300",
        "hover:-translate-y-1",
        "hover:shadow-lg",

        checked
          ? "border-violet-500 ring-2 ring-violet-100"

          : "border-slate-200 hover:border-violet-300",

        loading
          ? "cursor-not-allowed opacity-60"

          : "",
      ].join(" ")}
    >

      <div className="flex items-center justify-between">

        <div
          className="
            flex
            h-12
            w-12
            items-center
            justify-center
            rounded-xl
            bg-violet-100
            text-violet-600
            transition-all
            group-hover:scale-105
          "
        >

          <Database size={22} />

        </div>

        {checked ? (

          <CheckCircle2
            size={22}
            className="text-violet-600"
          />

        ) : (

          <Circle
            size={22}
            className="text-slate-400"
          />

        )}

      </div>

      <h3 className="mt-6 text-xl font-semibold text-slate-900">
        {table.name}
      </h3>

      <div className="mt-5 space-y-3 text-sm text-slate-500">

        <div className="flex items-center gap-2">

          <Rows3 size={16} />

          {(table.rows ?? 0).toLocaleString()} rows

        </div>

        <div className="flex items-center gap-2">

          <HardDrive size={16} />

          {table.size ?? "-"}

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

})};
}
