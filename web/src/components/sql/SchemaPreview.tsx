import {
  ArrowRight,
  Database,
  FileText,
  Layers,
  Table2,
} from "lucide-react";

interface Props {
  connection: any;
  onContinue: () => void;
}

export default function SchemaPreview({
  connection,
  onContinue,
}: Props) {
  const databaseInfo = {
    version: "PostgreSQL 16.2",
    schemas: 3,
    tables: 42,
    views: 8,
    procedures: 5,
    estimatedRows: "3.4 Million",
  };

  const previewTables = [
    "users",
    "orders",
    "products",
    "payments",
    "audit_logs",
    "notifications",
  ];

  return (
    <div className="mx-auto max-w-6xl space-y-8">

      {/* Header */}

      <div>
        <h2 className="text-3xl font-bold text-slate-900">
          Database Preview
        </h2>

        <p className="mt-2 text-slate-500">
          Review your database before AI indexing begins.
        </p>
      </div>

      {/* Database Information */}

      <div className="grid gap-5 md:grid-cols-3">

        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
          <div className="mb-4 flex items-center gap-3">
            <Database className="text-violet-600" />
            <h3 className="font-semibold">
              Database
            </h3>
          </div>

          <p className="text-lg font-bold text-slate-900">
            {connection?.database || "chatbot"}
          </p>

          <p className="mt-2 text-sm text-slate-500">
            {databaseInfo.version}
          </p>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
          <div className="mb-4 flex items-center gap-3">
            <Layers className="text-indigo-600" />
            <h3 className="font-semibold">
              Schemas
            </h3>
          </div>

          <p className="text-3xl font-bold">
            {databaseInfo.schemas}
          </p>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
          <div className="mb-4 flex items-center gap-3">
            <Table2 className="text-green-600" />
            <h3 className="font-semibold">
              Tables
            </h3>
          </div>

          <p className="text-3xl font-bold">
            {databaseInfo.tables}
          </p>
        </div>

      </div>

      {/* Statistics */}

      <div className="grid gap-5 md:grid-cols-3">

        <div className="rounded-xl border border-slate-200 bg-slate-50 p-5">
          <p className="text-sm text-slate-500">
            Views
          </p>

          <p className="mt-2 text-2xl font-bold">
            {databaseInfo.views}
          </p>
        </div>

        <div className="rounded-xl border border-slate-200 bg-slate-50 p-5">
          <p className="text-sm text-slate-500">
            Stored Procedures
          </p>

          <p className="mt-2 text-2xl font-bold">
            {databaseInfo.procedures}
          </p>
        </div>

        <div className="rounded-xl border border-slate-200 bg-slate-50 p-5">
          <p className="text-sm text-slate-500">
            Estimated Rows
          </p>

          <p className="mt-2 text-2xl font-bold">
            {databaseInfo.estimatedRows}
          </p>
        </div>

      </div>

      {/* Preview Tables */}

      <div className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">

        <div className="mb-6 flex items-center gap-3">

          <FileText className="text-violet-600" />

          <h3 className="text-xl font-bold">
            Sample Tables
          </h3>

        </div>

        <div className="grid gap-3 md:grid-cols-2 lg:grid-cols-3">

          {previewTables.map((table) => (
            <div
              key={table}
              className="rounded-xl border border-slate-200 p-4 transition hover:border-violet-400 hover:bg-violet-50"
            >
              <div className="flex items-center gap-3">

                <Table2
                  size={18}
                  className="text-violet-600"
                />

                <span className="font-medium">
                  {table}
                </span>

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