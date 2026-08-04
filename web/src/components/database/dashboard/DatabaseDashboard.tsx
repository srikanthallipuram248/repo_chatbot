import { useEffect } from "react";

import {
  Activity,
  Brain,
  Database,
  FileText,
  HardDrive,
  Layers3,
  PlayCircle,
  RefreshCw,
  Search,
  Server,
  Table2,
  Zap,
} from "lucide-react";

import {
  useAppDispatch,
  useAppSelector,
} from "../../../redux/hooks";

import {
  loadDatabaseDashboard,
  reindexDatabase,
  selectActiveConnection,
  selectDatabaseDashboard,
  selectDatabaseLoading,
} from "../../../redux/database";

interface Props {
  onOpenChat?: () => void;
  onRunSql?: () => void;
}

export default function DatabaseDashboard({
  onOpenChat,
  onRunSql,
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

  const dashboard =
    useAppSelector(
      selectDatabaseDashboard,
    );

  useEffect(() => {

    if (!connection?.id) {
      return;
    }

    dispatch(
      loadDatabaseDashboard(
        connection.id,
      ) as any,
    );

  }, [
    dispatch,
    connection,
  ]);

  const statistics =
    dashboard?.statistics;

  const topTables =
    dashboard?.largestTables ?? [];

  const recentQueries =
    dashboard?.recentQueries ?? [];

  const summary =
    dashboard?.summary;

  const handleReindex = () => {

    if (!connection?.id) {
      return;
    }

    dispatch(
      reindexDatabase(
        connection.id,
      ) as any,
    );

  };
  return (
  <div className="space-y-8">

    {/* =======================================================
        Header
    ======================================================= */}

    <div className="overflow-hidden rounded-3xl bg-gradient-to-r from-violet-700 via-indigo-700 to-blue-700 shadow-2xl">

      <div className="flex flex-wrap items-center justify-between gap-8 p-8">

        <div>

          <div className="flex items-center gap-4">

            <div className="rounded-2xl bg-white/20 p-4">

              <Database size={34} />

            </div>

            <div>

              <h1 className="text-4xl font-bold text-white">

                Database Dashboard

              </h1>

              <p className="mt-2 text-violet-100">

                {connection?.database}

                {" • "}

                {connection?.databaseType}

              </p>

            </div>

          </div>

        </div>

        <div className="flex flex-col items-end gap-3">

          <div className="rounded-full bg-green-500/20 px-5 py-2 font-semibold text-green-100">

            AI Ready

          </div>

          <div className="text-right">

            <p className="text-sm text-violet-100">

              Last Indexed

            </p>

            <p className="font-semibold text-white">

              {summary?.lastIndexed ?? "-"}

            </p>

          </div>

        </div>

      </div>

    </div>

    {/* =======================================================
        AI Summary
    ======================================================= */}

    <div className="rounded-3xl border border-violet-200 bg-violet-50 p-6">

      <div className="flex items-start gap-4">

        <div className="rounded-2xl bg-violet-600 p-3 text-white">

          <Brain size={24} />

        </div>

        <div>

          <h2 className="text-xl font-bold text-violet-900">

            AI Summary

          </h2>

          <p className="mt-2 text-violet-700">

            {summary?.message ??

              "Database successfully indexed and optimized for AI search."}

          </p>

        </div>

      </div>

    </div>

    {/* =======================================================
        Statistics
    ======================================================= */}

    <div className="grid gap-6 md:grid-cols-2 xl:grid-cols-3">

      <DashboardStatCard
        icon={<Table2 />}
        title="Tables"
        value={statistics?.tables ?? 0}
        color="violet"
      />

      <DashboardStatCard
        icon={<Layers3 />}
        title="Schemas"
        value={statistics?.schemas ?? 0}
        color="blue"
      />

      <DashboardStatCard
        icon={<Database />}
        title="Views"
        value={statistics?.views ?? 0}
        color="green"
      />

      <DashboardStatCard
        icon={<HardDrive />}
        title="Database Size"
        value={statistics?.size ?? "-"}
        color="orange"
      />

      <DashboardStatCard
        icon={<Activity />}
        title="Health"
        value={statistics?.health ?? "-"}
        color="emerald"
      />

      <DashboardStatCard
        icon={<Search />}
        title="AI Queries"
        value={
          (
            statistics?.queries ?? 0
          ).toLocaleString()
        }
        color="indigo"
      />

    </div>
        {/* =======================================================
        Quick Actions
    ======================================================= */}

    <div className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">

      <div className="mb-6 flex items-center justify-between">

        <div>

          <h2 className="text-2xl font-bold">
            AI Quick Actions
          </h2>

          <p className="mt-1 text-slate-500">
            Common database operations.
          </p>

        </div>

      </div>

      <div className="grid gap-5 md:grid-cols-2 xl:grid-cols-4">

        <ActionCard
          icon={<Brain />}
          title="Open AI Chat"
          subtitle="Ask questions using natural language"
          onClick={onOpenChat}
        />

        <ActionCard
          icon={<RefreshCw />}
          title="Re-index Database"
          subtitle="Refresh embeddings and metadata"
          onClick={handleReindex}
        />

        <ActionCard
          icon={<Search />}
          title="Search Tables"
          subtitle="Browse database objects"
        />

        <ActionCard
          icon={<PlayCircle />}
          title="SQL Playground"
          subtitle="Execute SQL queries"
          onClick={onRunSql}
        />

      </div>

    </div>

    {/* =======================================================
        Dashboard Content
    ======================================================= */}

    <div className="grid gap-8 xl:grid-cols-2">

      {/* Largest Tables */}

      <div className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">

        <div className="mb-6 flex items-center gap-3">

          <Table2 className="text-violet-600" />

          <div>

            <h2 className="text-xl font-bold">
              Largest Tables
            </h2>

            <p className="text-sm text-slate-500">
              Largest objects in the database
            </p>

          </div>

        </div>

        <div className="space-y-4">

          {topTables.length === 0 ? (

            <div className="rounded-2xl border border-dashed border-slate-300 p-10 text-center">

              <Database
                size={40}
                className="mx-auto text-slate-300"
              />

              <p className="mt-4 text-slate-500">
                No table information available.
              </p>

            </div>

          ) : (

            topTables.map((table: any) => (

              <div
                key={table.name}
                className="
                  flex
                  items-center
                  justify-between
                  rounded-2xl
                  border
                  border-slate-200
                  p-5
                  transition
                  hover:border-violet-300
                  hover:bg-violet-50
                "
              >

                <div>

                  <p className="font-semibold">
                    {table.name}
                  </p>

                  <p className="mt-1 text-sm text-slate-500">

                    {(table.rows ?? 0).toLocaleString()} rows

                  </p>

                </div>

                <div className="text-right">

                  <Server
                    className="ml-auto text-violet-600"
                    size={20}
                  />

                  <p className="mt-2 text-sm text-slate-500">

                    {table.size}

                  </p>

                </div>

              </div>

            ))

          )}

        </div>

      </div>

      {/* Recent AI Queries */}

      <div className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">

        <div className="mb-6 flex items-center gap-3">

          <Brain className="text-violet-600" />

          <div>

            <h2 className="text-xl font-bold">
              Recent AI Queries
            </h2>

            <p className="text-sm text-slate-500">
              Latest natural language requests
            </p>

          </div>

        </div>

        <div className="space-y-4">

          {recentQueries.length === 0 ? (

            <div className="rounded-2xl border border-dashed border-slate-300 p-10 text-center">

              <FileText
                size={42}
                className="mx-auto text-slate-300"
              />

              <p className="mt-4 text-slate-500">
                No recent AI queries.
              </p>

            </div>

          ) : (

            recentQueries.map((query: any, index: number) => (

              <div
                key={index}
                className="
                  flex
                  items-center
                  gap-4
                  rounded-2xl
                  border
                  border-slate-200
                  p-4
                  transition
                  hover:border-violet-300
                  hover:bg-violet-50
                "
              >

                <div className="rounded-xl bg-violet-100 p-3">

                  <FileText
                    className="text-violet-600"
                    size={18}
                  />

                </div>

                <div className="flex-1">

                  <p className="font-medium">

                    {query.question ?? query}

                  </p>

                  <p className="mt-1 text-xs text-slate-500">

                    {query.createdAt ?? ""}

                  </p>

                </div>

              </div>

            ))

          )}

        </div>

      </div>

    </div>
    </div>
  );
}
    /* ==========================================================
   Dashboard Statistics Card
========================================================== */

interface DashboardStatCardProps {
  icon: React.ReactNode;
  title: string;
  value: string | number;
  color?:
    | "violet"
    | "blue"
    | "green"
    | "orange"
    | "emerald"
    | "indigo";
}

function DashboardStatCard({
  icon,
  title,
  value,
  color = "violet",
}: DashboardStatCardProps) {
  const colors = {
    violet:
      "bg-violet-100 text-violet-600",
    blue:
      "bg-blue-100 text-blue-600",
    green:
      "bg-green-100 text-green-600",
    orange:
      "bg-orange-100 text-orange-600",
    emerald:
      "bg-emerald-100 text-emerald-600",
    indigo:
      "bg-indigo-100 text-indigo-600",
  };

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
        hover:shadow-xl
      "
    >
      <div className="flex items-center justify-between">

        <div
          className={[
            "flex",
            "h-14",
            "w-14",
            "items-center",
            "justify-center",
            "rounded-2xl",
            colors[color],
            "transition-all",
            "group-hover:scale-110",
          ].join(" ")}
        >
          {icon}
        </div>

        <span className="text-3xl font-bold">
          {value}
        </span>

      </div>

      <p className="mt-5 text-sm text-slate-500">
        {title}
      </p>

    </div>
  );
}

/* ==========================================================
   Quick Action Card
========================================================== */

interface ActionCardProps {
  icon: React.ReactNode;
  title: string;
  subtitle: string;
  onClick?: () => void;
}

function ActionCard({
  icon,
  title,
  subtitle,
  onClick,
}: ActionCardProps) {
  return (
    <button
      onClick={onClick}
      className="
        group
        rounded-3xl
        border
        border-slate-200
        bg-white
        p-6
        text-left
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
          duration-300
          group-hover:bg-violet-600
          group-hover:text-white
        "
      >
        {icon}
      </div>

      <h3 className="text-lg font-semibold">
        {title}
      </h3>

      <p className="mt-2 text-sm text-slate-500">
        {subtitle}
      </p>
    </button>
  );
}
