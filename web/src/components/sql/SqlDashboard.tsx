import {
  Brain,
  Database,
  RefreshCw,
  Search,
  Server,
  Table2,
  Activity,
  CheckCircle2,
} from "lucide-react";

interface Props {
  connection: any;
}

export default function SqlDashboard({
  connection,
}: Props) {
  const stats = [
    {
      title: "Tables",
      value: 42,
      icon: <Table2 size={20} />,
      color: "bg-violet-100 text-violet-600",
    },
    {
      title: "Schemas",
      value: 3,
      icon: <Database size={20} />,
      color: "bg-blue-100 text-blue-600",
    },
    {
      title: "Views",
      value: 8,
      icon: <Server size={20} />,
      color: "bg-green-100 text-green-600",
    },
    {
      title: "Health",
      value: "100%",
      icon: <Activity size={20} />,
      color: "bg-orange-100 text-orange-600",
    },
  ];

  const aiSuggestions = [
    "Show database schema",
    "List all foreign keys",
    "Generate ER Diagram",
    "Find unused tables",
    "Explain relationships",
    "Show largest tables",
  ];

  return (
    <div className="mx-auto max-w-7xl space-y-8">

      {/* Header */}

      <div className="rounded-3xl bg-gradient-to-r from-violet-600 to-indigo-600 p-8 text-white shadow-xl">

        <div className="flex items-center justify-between">

          <div>

            <div className="mb-3 flex items-center gap-3">

              <Database size={34} />

              <h1 className="text-3xl font-bold">
                SQL Dashboard
              </h1>

            </div>

            <p className="text-violet-100">
              Database successfully connected and indexed for AI.
            </p>

          </div>

          <div className="rounded-full bg-white/20 px-5 py-2 font-semibold">
            AI Ready
          </div>

        </div>

      </div>

      {/* Connection */}

      <div className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">

        <div className="flex items-center justify-between">

          <div>

            <h2 className="text-xl font-bold">
              Connection Information
            </h2>

            <p className="mt-1 text-slate-500">
              Active SQL Connection
            </p>

          </div>

          <CheckCircle2 className="text-green-600" />

        </div>

        <div className="mt-6 grid gap-5 md:grid-cols-3">

          <div>

            <p className="text-sm text-slate-500">
              Database
            </p>

            <p className="font-semibold">
              {connection?.database ??
                "chatbot"}
            </p>

          </div>

          <div>

            <p className="text-sm text-slate-500">
              Host
            </p>

            <p className="font-semibold">
              {connection?.host ??
                "localhost"}
            </p>

          </div>

          <div>

            <p className="text-sm text-slate-500">
              Database Type
            </p>

            <p className="font-semibold capitalize">
              {connection?.databaseType ??
                "PostgreSQL"}
            </p>

          </div>

        </div>

      </div>

      {/* Statistics */}

      <div className="grid gap-6 md:grid-cols-2 xl:grid-cols-4">

        {stats.map((item) => (

          <div
            key={item.title}
            className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm transition hover:-translate-y-1 hover:shadow-lg"
          >

            <div
              className={`mb-5 flex h-12 w-12 items-center justify-center rounded-2xl ${item.color}`}
            >
              {item.icon}
            </div>

            <p className="text-sm text-slate-500">
              {item.title}
            </p>

            <p className="mt-2 text-3xl font-bold">
              {item.value}
            </p>

          </div>

        ))}

      </div>

      {/* AI Suggestions */}

      <div className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">

        <div className="mb-6 flex items-center gap-3">

          <Brain className="text-violet-600" />

          <h2 className="text-xl font-bold">
            Ask AI
          </h2>

        </div>

        <div className="grid gap-3 md:grid-cols-2 lg:grid-cols-3">

          {aiSuggestions.map((question) => (

            <button
              key={question}
              className="
                rounded-2xl
                border
                border-slate-200
                bg-slate-50
                p-4
                text-left
                font-medium
                transition
                hover:border-violet-400
                hover:bg-violet-50
              "
            >
              {question}
            </button>

          ))}

        </div>

      </div>

      {/* Actions */}

      <div className="flex flex-wrap justify-end gap-4">

        <button
          className="
            flex
            items-center
            gap-2
            rounded-xl
            border
            border-slate-300
            px-6
            py-3
            font-semibold
            hover:bg-slate-100
          "
        >
          <RefreshCw size={18} />
          Re-index
        </button>

        <button
          className="
            flex
            items-center
            gap-2
            rounded-xl
            border
            border-slate-300
            px-6
            py-3
            font-semibold
            hover:bg-slate-100
          "
        >
          <Search size={18} />
          Search Tables
        </button>

        <button
          className="
            flex
            items-center
            gap-2
            rounded-xl
            bg-gradient-to-r
            from-violet-600
            to-indigo-600
            px-6
            py-3
            font-semibold
            text-white
            shadow-lg
            transition
            hover:scale-105
          "
        >
          <Brain size={18} />
          Open AI Chat
        </button>

      </div>

    </div>
  );
}