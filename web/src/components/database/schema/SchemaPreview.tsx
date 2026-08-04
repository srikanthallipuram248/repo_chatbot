import {
  ArrowRight,
  CheckCircle2,
  Database,
  HardDrive,
  Layers3,
  Table2,
  FileCode2,
  ShieldCheck,
} from "lucide-react";

interface Props {
  connection: any;
  onContinue: () => void;
}

export default function SchemaPreview({
  connection,
  onContinue,
}: Props) {

  // TODO:
  // Replace with API response

  const schema = {
    version: "PostgreSQL 16.2",
    schemas: 3,
    tables: 42,
    views: 8,
    indexes: 57,
    procedures: 6,
    size: "1.8 GB",
    rows: "3.4 Million",
  };

  const previewTables = [
    {
      name: "users",
      rows: "1.2 M",
    },
    {
      name: "orders",
      rows: "846 K",
    },
    {
      name: "products",
      rows: "18 K",
    },
    {
      name: "payments",
      rows: "201 K",
    },
    {
      name: "audit_logs",
      rows: "5.6 M",
    },
    {
      name: "notifications",
      rows: "92 K",
    },
  ];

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
              Review your database before AI indexing.
            </p>

          </div>

          <CheckCircle2
            className="text-green-300"
            size={52}
          />

        </div>

      </div>

      {/* Top Cards */}

      <div className="grid gap-6 lg:grid-cols-4">

        <StatCard
          title="Database"
          value={
            connection?.database ??
            "sales_db"
          }
          icon={<Database />}
        />

        <StatCard
          title="Version"
          value={schema.version}
          icon={<ShieldCheck />}
        />

        <StatCard
          title="Size"
          value={schema.size}
          icon={<HardDrive />}
        />

        <StatCard
          title="Rows"
          value={schema.rows}
          icon={<Layers3 />}
        />

      </div>

      {/* Statistics */}

      <div className="grid gap-6 lg:grid-cols-4">

        <MetricCard
          title="Schemas"
          value={schema.schemas}
        />

        <MetricCard
          title="Tables"
          value={schema.tables}
        />

        <MetricCard
          title="Views"
          value={schema.views}
        />

        <MetricCard
          title="Indexes"
          value={schema.indexes}
        />

      </div>

      {/* Sample Tables */}

      <div className="rounded-3xl border border-slate-200 bg-white p-8 shadow-sm">

        <div className="mb-6 flex items-center gap-3">

          <Table2
            className="text-violet-600"
          />

          <h2 className="text-2xl font-bold">
            Top Tables
          </h2>

        </div>

        <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">

          {previewTables.map((table) => (

            <div
              key={table.name}
              className="rounded-2xl border border-slate-200 p-5 transition hover:border-violet-400 hover:bg-violet-50"
            >

              <div className="flex items-center justify-between">

                <div>

                  <p className="font-semibold">
                    {table.name}
                  </p>

                  <p className="text-sm text-slate-500">
                    {table.rows} rows
                  </p>

                </div>

                <FileCode2
                  className="text-violet-600"
                />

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
            transition
            hover:scale-105
          "
        >
          Select Tables

          <ArrowRight size={18} />

        </button>

      </div>

    </div>
  );
}

/* -------------------------------- */

interface StatCardProps {
  title: string;
  value: string;
  icon: React.ReactNode;
}

function StatCard({
  title,
  value,
  icon,
}: StatCardProps) {
  return (
    <div className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">

      <div className="mb-4 text-violet-600">
        {icon}
      </div>

      <p className="text-sm text-slate-500">
        {title}
      </p>

      <p className="mt-2 text-2xl font-bold">
        {value}
      </p>

    </div>
  );
}

interface MetricCardProps {
  title: string;
  value: number;
}

function MetricCard({
  title,
  value,
}: MetricCardProps) {
  return (
    <div className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm text-center">

      <p className="text-sm text-slate-500">
        {title}
      </p>

      <p className="mt-3 text-4xl font-bold text-violet-600">
        {value}
      </p>

    </div>
  );
}