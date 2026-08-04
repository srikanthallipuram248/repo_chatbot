import { useEffect } from "react";

import {
  ArrowRight,
  CheckCircle2,
  Database,
  FileCode2,
  HardDrive,
  Layers3,
  ShieldCheck,
  Table2,
} from "lucide-react";

import {
  useAppDispatch,
  useAppSelector,
} from "../../../redux/hooks";

import {
  loadSchema,
  loadTables,
  selectActiveConnection,
  selectDatabaseSchema,
  selectDatabaseTables,
  selectDatabaseLoading,
} from "../../../redux/database";

interface Props {
  onContinue: () => void;
}

export default function SchemaPreview({
  onContinue,
}: Props) {
  const dispatch = useAppDispatch();

  const loading =
    useAppSelector(
      selectDatabaseLoading,
    );

  const connection =
    useAppSelector(
      selectActiveConnection,
    );

  const schema =
    useAppSelector(
      selectSchema,
    );

  const tables =
    useAppSelector(
      selectTables,
    );

  useEffect(() => {
    if (!connection?.id) return;

    dispatch(
      loadSchema(
        connection.id,
      ) as any,
    );

    dispatch(
      loadTables(
        connection.id,
      ) as any,
    );
  }, [
    dispatch,
    connection,
  ]);

  const previewTables =
    tables.slice(0, 6);
    return (
  <div className="space-y-8">

    {/* Header */}

    <div className="rounded-3xl bg-gradient-to-r from-violet-600 via-indigo-600 to-blue-600 p-8 text-white shadow-xl">

      <div className="flex items-center justify-between">

        <div>

          <h1 className="text-4xl font-bold">
            Database Overview
          </h1>

          <p className="mt-2 text-violet-100">
            AI analyzed your database successfully.
          </p>

        </div>

        <div className="rounded-full bg-white/20 p-4">

          <CheckCircle2
            size={48}
            className="text-green-300"
          />

        </div>

      </div>

    </div>

    {/* Loading */}

    {loading && (

      <div className="rounded-3xl border border-slate-200 bg-white p-16 shadow-sm">

        <div className="flex flex-col items-center justify-center">

          <div className="h-16 w-16 animate-spin rounded-full border-4 border-violet-200 border-t-violet-600" />

          <p className="mt-6 text-lg font-semibold">
            Loading Database Schema...
          </p>

          <p className="mt-2 text-slate-500">
            Please wait while we analyze your database.
          </p>

        </div>

      </div>

    )}

    {!loading && (

      <>

        {/* Overview */}

        <div className="grid gap-6 xl:grid-cols-4">

          <StatCard
            title="Database"
            value={
              connection?.database ??
              "-"
            }
            icon={<Database />}
          />

          <StatCard
            title="Version"
            value={
              schema?.version ??
              "-"
            }
            icon={<ShieldCheck />}
          />

          <StatCard
            title="Database Size"
            value={
              schema?.size ??
              "-"
            }
            icon={<HardDrive />}
          />

          <StatCard
            title="Estimated Rows"
            value={
              schema?.rows ??
              "-"
            }
            icon={<Layers3 />}
          />

        </div>

        {/* Statistics */}

        <div className="grid gap-6 sm:grid-cols-2 xl:grid-cols-4">

          <MetricCard
            title="Schemas"
            value={
              schema?.schemas ?? 0
            }
          />

          <MetricCard
            title="Tables"
            value={
              schema?.tables ?? 0
            }
          />

          <MetricCard
            title="Views"
            value={
              schema?.views ?? 0
            }
          />

          <MetricCard
            title="Indexes"
            value={
              schema?.indexes ?? 0
            }
          />

        </div>

        {/* Top Tables */}

        <div className="rounded-3xl border border-slate-200 bg-white p-8 shadow-sm">

          <div className="mb-6 flex items-center justify-between">

            <div className="flex items-center gap-3">

              <Table2 className="text-violet-600" />

              <h2 className="text-2xl font-bold">
                Preview Tables
              </h2>

            </div>

            <span className="rounded-full bg-violet-100 px-4 py-2 text-sm font-medium text-violet-700">

              {tables.length} Tables

            </span>

          </div>

          <div className="grid gap-5 md:grid-cols-2 xl:grid-cols-3">

            {previewTables.map((table: any) => (

              <div
                key={table.name}
                className="
                  rounded-2xl
                  border
                  border-slate-200
                  bg-white
                  p-5
                  transition-all
                  hover:-translate-y-1
                  hover:border-violet-400
                  hover:shadow-lg
                "
              >

                <div className="flex items-start justify-between">

                  <div>

                    <h3 className="font-semibold">

                      {table.name}

                    </h3>

                    <p className="mt-2 text-sm text-slate-500">

                      {(table.rows ?? 0).toLocaleString()} rows

                    </p>

                  </div>

                  <div className="rounded-xl bg-violet-100 p-3">

                    <FileCode2 className="text-violet-600" />

                  </div>

                </div>

              </div>

            ))}

          </div>

        </div>

        {/* Footer */}

        <div className="flex justify-end">

          <button
            onClick={onContinue}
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
              transition-all
              hover:scale-105
            "
          >

            Select Tables

            <ArrowRight size={18} />

          </button>

        </div>

      </>

    )}

  </div>
);
/* ------------------------------------------------------------ */

interface StatCardProps {
  title: string;
  value: string | number;
  icon: React.ReactNode;
}

function StatCard({
  title,
  value,
  icon,
}: StatCardProps) {
  return (
    <div
      className="
        group
        rounded-3xl
        border
        border-slate-200
        bg-white
        p-6
        shadow-sm
        transition-all
        duration-300
        hover:-translate-y-1
        hover:border-violet-300
        hover:shadow-xl
      "
    >
      <div
        className="
          mb-5
          flex
          h-14
          w-14
          items-center
          justify-center
          rounded-2xl
          bg-violet-100
          text-violet-600
          transition-all
          group-hover:scale-110
          group-hover:bg-violet-600
          group-hover:text-white
        "
      >
        {icon}
      </div>

      <p className="text-sm font-medium text-slate-500">
        {title}
      </p>

      <p
        className="
          mt-2
          truncate
          text-2xl
          font-bold
          text-slate-900
        "
      >
        {value || "-"}
      </p>
    </div>
  );
}

/* ------------------------------------------------------------ */

interface MetricCardProps {
  title: string;
  value: number;
}

function MetricCard({
  title,
  value,
}: MetricCardProps) {
  return (
    <div
      className="
        group
        rounded-3xl
        border
        border-slate-200
        bg-white
        p-6
        text-center
        shadow-sm
        transition-all
        duration-300
        hover:-translate-y-1
        hover:border-violet-300
        hover:shadow-xl
      "
    >
      <div
        className="
          mx-auto
          flex
          h-14
          w-14
          items-center
          justify-center
          rounded-full
          bg-gradient-to-r
          from-violet-500
          to-indigo-600
          text-xl
          font-bold
          text-white
        "
      >
        {value}
      </div>

      <p className="mt-4 text-sm font-medium text-slate-500">
        {title}
      </p>
    </div>
  );
}
}