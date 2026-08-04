import { useState } from "react";

import {
  Database,
  Eye,
  EyeOff,
  Lock,
  Server,
  User,
  HardDrive,
  Settings,
  Activity,
} from "lucide-react";

import DatabaseTypeCard from "../common/DatabaseTypeCard";

interface Props {
  onTestConnection: (connection: any) => void;
}

const DATABASES = [
  {
    id: "postgresql",
    title: "PostgreSQL",
    logo: <Database className="h-8 w-8 text-[#336791]" />,
  },
  {
    id: "mysql",
    title: "MySQL",
    logo: <Database className="h-8 w-8 text-[#00758F]" />,
  },
  {
    id: "sqlserver",
    title: "SQL Server",
    logo: <Database className="h-8 w-8 text-red-500" />,
  },
  {
    id: "oracle",
    title: "Oracle",
    logo: <Database className="h-8 w-8 text-red-600" />,
  },
  {
    id: "sqlite",
    title: "SQLite",
    logo: <Database className="h-8 w-8 text-indigo-500" />,
  },
  {
    id: "mongodb",
    title: "MongoDB",
    logo: <Database className="h-8 w-8 text-green-600" />,
  },
];

export default function DatabaseConnectionForm({
  onTestConnection,
}: Props) {
  const [showPassword, setShowPassword] =
    useState(false);

  const [form, setForm] = useState({
    databaseType: "postgresql",
    connectionName: "",
    host: "localhost",
    port: "5432",
    database: "",
    username: "",
    password: "",
  });

  const updateField = (
    key: string,
    value: string,
  ) => {
    setForm((prev) => ({
      ...prev,
      [key]: value,
    }));
  };

  return (
    <div className="grid gap-8 lg:grid-cols-[280px_1fr]">

      {/* Left Panel */}

      <div className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">

        <h2 className="text-xl font-bold">
          Setup Progress
        </h2>

        <div className="mt-8 space-y-6">

          {[
            "Connect Database",
            "Verify Connection",
            "Preview Schema",
            "Select Tables",
            "AI Index",
            "Dashboard",
          ].map((step, index) => (
            <div
              key={step}
              className="flex items-center gap-4"
            >
              <div
                className={`flex h-10 w-10 items-center justify-center rounded-full ${
                  index === 0
                    ? "bg-violet-600 text-white"
                    : "border border-slate-300"
                }`}
              >
                {index + 1}
              </div>

              <div>
                <p className="font-medium">
                  {step}
                </p>
              </div>
            </div>
          ))}

        </div>

      </div>

      {/* Right */}

      <div className="rounded-3xl border border-slate-200 bg-white p-8 shadow-sm">

        <h1 className="text-3xl font-bold">
          Connect Database
        </h1>

        <p className="mt-2 text-slate-500">
          Choose your database and provide
          connection details.
        </p>

        {/* Database Cards */}

        <div className="mt-8 grid gap-5 md:grid-cols-3 xl:grid-cols-6">

          {DATABASES.map((item) => (
            <DatabaseTypeCard
              key={item.id}
              title={item.title}
              logo={item.logo}
              selected={
                form.databaseType ===
                item.id
              }
              onClick={() =>
                updateField(
                  "databaseType",
                  item.id,
                )
              }
            />
          ))}

        </div>

        {/* Form */}

        <div className="mt-10 grid gap-6 md:grid-cols-2">

          <Input
            icon={<Activity size={18} />}
            label="Connection Name"
            value={form.connectionName}
            onChange={(v) =>
              updateField(
                "connectionName",
                v,
              )
            }
          />

          <Input
            icon={<Server size={18} />}
            label="Host"
            value={form.host}
            onChange={(v) =>
              updateField("host", v)
            }
          />

          <Input
            icon={<HardDrive size={18} />}
            label="Port"
            value={form.port}
            onChange={(v) =>
              updateField("port", v)
            }
          />

          <Input
            icon={<Database size={18} />}
            label="Database"
            value={form.database}
            onChange={(v) =>
              updateField(
                "database",
                v,
              )
            }
          />

          <Input
            icon={<User size={18} />}
            label="Username"
            value={form.username}
            onChange={(v) =>
              updateField(
                "username",
                v,
              )
            }
          />

          <div>

            <label className="mb-2 block text-sm font-medium">
              Password
            </label>

            <div className="flex items-center rounded-xl border border-slate-200">

              <div className="px-4 text-slate-400">
                <Lock size={18} />
              </div>

              <input
                type={
                  showPassword
                    ? "text"
                    : "password"
                }
                value={form.password}
                onChange={(e) =>
                  updateField(
                    "password",
                    e.target.value,
                  )
                }
                className="flex-1 py-3 outline-none"
              />

              <button
                type="button"
                className="px-4"
                onClick={() =>
                  setShowPassword(
                    !showPassword,
                  )
                }
              >
                {showPassword ? (
                  <EyeOff size={18} />
                ) : (
                  <Eye size={18} />
                )}
              </button>

            </div>

          </div>

        </div>

        {/* Advanced */}

        <button
          className="mt-8 flex w-full items-center justify-center gap-2 rounded-2xl border border-slate-200 py-4 font-medium hover:bg-slate-50"
        >
          <Settings size={18} />

          Advanced Options
        </button>

        {/* Footer */}

        <div className="mt-8 flex justify-end gap-4">

          <button
            className="rounded-xl border border-violet-500 px-6 py-3 font-semibold text-violet-600 hover:bg-violet-50"
          >
            Test Connection
          </button>

          <button
            onClick={() =>
              onTestConnection(form)
            }
            className="rounded-xl bg-gradient-to-r from-violet-600 to-indigo-600 px-8 py-3 font-semibold text-white shadow-lg transition hover:scale-105"
          >
            Connect & Continue
          </button>

        </div>

      </div>

    </div>
  );
}

/* -------------------------------- */

interface InputProps {
  label: string;
  value: string;
  icon: React.ReactNode;
  onChange: (value: string) => void;
}

function Input({
  label,
  value,
  icon,
  onChange,
}: InputProps) {
  return (
    <div>

      <label className="mb-2 block text-sm font-medium">
        {label}
      </label>

      <div className="flex items-center rounded-xl border border-slate-200">

        <div className="px-4 text-slate-400">
          {icon}
        </div>

        <input
          value={value}
          onChange={(e) =>
            onChange(
              e.target.value,
            )
          }
          className="flex-1 py-3 outline-none"
        />

      </div>

    </div>
  );
}