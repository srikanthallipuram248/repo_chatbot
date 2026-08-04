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

interface Props {
  connection: any;
}

const stats = [
  {
    title: "Tables",
    value: 42,
    icon: Table2,
  },
  {
    title: "Schemas",
    value: 3,
    icon: Layers3,
  },
  {
    title: "Views",
    value: 8,
    icon: Database,
  },
  {
    title: "Size",
    value: "1.8 GB",
    icon: HardDrive,
  },
  {
    title: "Health",
    value: "100%",
    icon: Activity,
  },
  {
    title: "Queries",
    value: "12K",
    icon: Search,
  },
];

const recentQueries = [
  "Show top 10 customers",
  "Find inactive users",
  "Monthly sales report",
  "Largest tables",
];

const topTables = [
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
];

export default function DatabaseDashboard({
  connection,
}: Props) {
  return (
    <div className="space-y-8">

      {/* Header */}

      <div className="rounded-3xl bg-gradient-to-r from-violet-600 via-indigo-600 to-blue-600 p-8 text-white shadow-xl">

        <div className="flex flex-wrap items-center justify-between gap-6">

          <div>

            <div className="flex items-center gap-3">

              <Database size={36} />

              <h1 className="text-4xl font-bold">
                Database Dashboard
              </h1>

            </div>

            <p className="mt-3 text-violet-100">

              {connection?.database ??
                "sales_db"}

              {" • "}

              {connection?.databaseType ??
                "PostgreSQL"}

            </p>

          </div>

          <div className="rounded-full bg-green-500/20 px-5 py-2 font-semibold text-green-100">

            AI Ready

          </div>

        </div>

      </div>

      {/* Statistics */}

      <div className="grid gap-6 md:grid-cols-2 xl:grid-cols-3">

        {stats.map((item) => {

          const Icon = item.icon;

          return (

            <div
              key={item.title}
              className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm"
            >

              <div className="mb-5 flex items-center justify-between">

                <Icon className="text-violet-600" />

                <span className="text-3xl font-bold">

                  {item.value}

                </span>

              </div>

              <p className="text-slate-500">

                {item.title}

              </p>

            </div>

          );

        })}

      </div>

      {/* Quick Actions */}

      <div className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">

        <h2 className="mb-6 text-xl font-bold">

          AI Quick Actions

        </h2>

        <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">

          <ActionCard
            icon={<Brain />}
            title="Open AI Chat"
          />

          <ActionCard
            icon={<RefreshCw />}
            title="Re-index"
          />

          <ActionCard
            icon={<Search />}
            title="Search Tables"
          />

          <ActionCard
            icon={<PlayCircle />}
            title="Run SQL"
          />

        </div>

      </div>

      {/* Bottom */}

      <div className="grid gap-8 xl:grid-cols-2">

        {/* Tables */}

        <div className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">

          <div className="mb-6 flex items-center gap-3">

            <Table2 className="text-violet-600" />

            <h2 className="text-xl font-bold">

              Largest Tables

            </h2>

          </div>

          <div className="space-y-4">

            {topTables.map((table) => (

              <div
                key={table.name}
                className="flex items-center justify-between rounded-xl border border-slate-200 p-4"
              >

                <div>

                  <p className="font-semibold">

                    {table.name}

                  </p>

                  <p className="text-sm text-slate-500">

                    {table.rows}

                  </p>

                </div>

                <Server className="text-violet-600" />

              </div>

            ))}

          </div>

        </div>

        {/* Recent AI */}

        <div className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">

          <div className="mb-6 flex items-center gap-3">

            <Brain className="text-violet-600" />

            <h2 className="text-xl font-bold">

              Recent AI Queries

            </h2>

          </div>

          <div className="space-y-4">

            {recentQueries.map((query) => (

              <div
                key={query}
                className="flex items-center gap-3 rounded-xl border border-slate-200 p-4"
              >

                <FileText
                  size={18}
                  className="text-violet-600"
                />

                <span>

                  {query}

                </span>

              </div>

            ))}

          </div>

        </div>

      </div>

      {/* Footer */}

      <div className="rounded-3xl bg-green-50 border border-green-200 p-6">

        <div className="flex items-center gap-3">

          <Zap className="text-green-600" />

          <div>

            <h3 className="font-semibold text-green-700">

              AI Database Ready

            </h3>

            <p className="text-green-600">

              Your database has been indexed successfully and is ready for natural language queries.

            </p>

          </div>

        </div>

      </div>

    </div>
  );
}

interface ActionCardProps {
  icon: React.ReactNode;
  title: string;
}

function ActionCard({
  icon,
  title,
}: ActionCardProps) {
  return (
    <button className="rounded-2xl border border-slate-200 bg-slate-50 p-5 text-left transition hover:border-violet-400 hover:bg-violet-50">

      <div className="mb-4 text-violet-600">

        {icon}

      </div>

      <h3 className="font-semibold">

        {title}

      </h3>

    </button>
  );
}