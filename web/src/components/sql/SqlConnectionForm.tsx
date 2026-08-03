import { useState } from "react";

import {
  Database,
  Lock,
  Server,
  User,
} from "lucide-react";

interface SqlConnectionFormProps {
  onTestConnection: (
    connection: SqlConnectionData,
  ) => void;
}

export interface SqlConnectionData {
  databaseType: string;
  host: string;
  port: number;
  database: string;
  username: string;
  password: string;
  ssl: boolean;
}

const DATABASES = [
  {
    value: "postgresql",
    label: "PostgreSQL",
    defaultPort: 5432,
  },
  {
    value: "mysql",
    label: "MySQL",
    defaultPort: 3306,
  },
  {
    value: "sqlserver",
    label: "SQL Server",
    defaultPort: 1433,
  },
];

export default function SqlConnectionForm({
  onTestConnection,
}: SqlConnectionFormProps) {
  const [form, setForm] =
    useState<SqlConnectionData>({
      databaseType: "postgresql",
      host: "localhost",
      port: 5432,
      database: "",
      username: "",
      password: "",
      ssl: false,
    });

  const updateField = <
    K extends keyof SqlConnectionData,
  >(
    key: K,
    value: SqlConnectionData[K],
  ) => {
    setForm((prev) => ({
      ...prev,
      [key]: value,
    }));
  };

    return (
    <div className="mx-auto max-w-4xl">

      <div className="mb-8">
        <h2 className="text-3xl font-bold text-slate-900">
          Connect SQL Database
        </h2>

        <p className="mt-2 text-slate-500">
          Connect PostgreSQL, MySQL or SQL Server
          to enable AI-powered database analysis.
        </p>
      </div>

      <div className="rounded-3xl border border-slate-200 bg-white p-8 shadow-sm">

        <div className="grid gap-6 md:grid-cols-2">

          {/* Database Type */}

          <div className="md:col-span-2">
            <label className="mb-2 block text-sm font-semibold text-slate-700">
              Database Type
            </label>

            <select
              value={form.databaseType}
              onChange={(e) => {
                const database =
                  DATABASES.find(
                    (item) =>
                      item.value ===
                      e.target.value,
                  );

                updateField(
                  "databaseType",
                  e.target.value,
                );

                if (database) {
                  updateField(
                    "port",
                    database.defaultPort,
                  );
                }
              }}
              className="
                w-full
                rounded-xl
                border
                border-slate-200
                bg-white
                px-4
                py-3
                outline-none
                transition
                focus:border-violet-500
              "
            >
              {DATABASES.map((database) => (
                <option
                  key={database.value}
                  value={database.value}
                >
                  {database.label}
                </option>
              ))}
            </select>
          </div>

          {/* Host */}

          <div>
            <label className="mb-2 block text-sm font-semibold text-slate-700">
              Host
            </label>

            <div className="relative">
              <Server
                size={18}
                className="absolute left-4 top-4 text-slate-400"
              />

              <input
                value={form.host}
                onChange={(e) =>
                  updateField(
                    "host",
                    e.target.value,
                  )
                }
                placeholder="localhost"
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
          </div>

          {/* Port */}

          <div>
            <label className="mb-2 block text-sm font-semibold text-slate-700">
              Port
            </label>

            <input
              type="number"
              value={form.port}
              onChange={(e) =>
                updateField(
                  "port",
                  Number(e.target.value),
                )
              }
              className="
                w-full
                rounded-xl
                border
                border-slate-200
                px-4
                py-3
                outline-none
                transition
                focus:border-violet-500
              "
            />
          </div>

          {/* Database */}

          <div className="md:col-span-2">
            <label className="mb-2 block text-sm font-semibold text-slate-700">
              Database Name
            </label>

            <div className="relative">
              <Database
                size={18}
                className="absolute left-4 top-4 text-slate-400"
              />

              <input
                value={form.database}
                onChange={(e) =>
                  updateField(
                    "database",
                    e.target.value,
                  )
                }
                placeholder="chatbot"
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
          </div>

          {/* Username */}

          <div>
            <label className="mb-2 block text-sm font-semibold text-slate-700">
              Username
            </label>

            <div className="relative">
              <User
                size={18}
                className="absolute left-4 top-4 text-slate-400"
              />

              <input
                value={form.username}
                onChange={(e) =>
                  updateField(
                    "username",
                    e.target.value,
                  )
                }
                placeholder="postgres"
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
          </div>

          {/* Password */}

          <div>
            <label className="mb-2 block text-sm font-semibold text-slate-700">
              Password
            </label>

            <div className="relative">
              <Lock
                size={18}
                className="absolute left-4 top-4 text-slate-400"
              />

              <input
                type="password"
                value={form.password}
                onChange={(e) =>
                  updateField(
                    "password",
                    e.target.value,
                  )
                }
                placeholder="••••••••"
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
          </div>

                    {/* SSL */}

          <div className="md:col-span-2">
            <label className="flex items-center gap-3 rounded-xl border border-slate-200 p-4 hover:border-violet-300">
              <input
                type="checkbox"
                checked={form.ssl}
                onChange={(e) =>
                  updateField(
                    "ssl",
                    e.target.checked,
                  )
                }
                className="h-5 w-5 rounded text-violet-600"
              />

              <div>
                <p className="font-semibold text-slate-800">
                  Enable SSL
                </p>

                <p className="text-sm text-slate-500">
                  Encrypt communication between
                  the application and database.
                </p>
              </div>
            </label>
          </div>

        </div>

        {/* Footer */}

        <div className="mt-8 border-t border-slate-200 pt-6">

          <div className="flex flex-col gap-4 sm:flex-row sm:justify-end">

            <button
              type="button"
              onClick={() =>
                onTestConnection(form)
              }
              className="
                rounded-xl
                border
                border-violet-500
                bg-white
                px-6
                py-3
                font-semibold
                text-violet-600
                transition-all
                hover:bg-violet-50
              "
            >
              Test Connection
            </button>

            <button
              type="button"
              onClick={() =>
                onTestConnection(form)
              }
              className="
                rounded-xl
                bg-gradient-to-r
                from-violet-600
                to-indigo-600
                px-6
                py-3
                font-semibold
                text-white
                shadow-lg
                transition-all
                hover:scale-[1.02]
                hover:shadow-xl
              "
            >
              Connect & Index
            </button>

          </div>

        </div>

      </div>

      {/* Information Card */}

      <div className="mt-8 rounded-2xl border border-blue-200 bg-blue-50 p-6">

        <h3 className="mb-3 text-lg font-semibold text-slate-900">
          Supported Databases
        </h3>

        <div className="grid gap-4 md:grid-cols-3">

          <div className="rounded-xl bg-white p-4 shadow-sm">
            <p className="font-semibold">
              PostgreSQL
            </p>

            <p className="mt-1 text-sm text-slate-500">
              Version 12+
            </p>
          </div>

          <div className="rounded-xl bg-white p-4 shadow-sm">
            <p className="font-semibold">
              MySQL
            </p>

            <p className="mt-1 text-sm text-slate-500">
              Version 8+
            </p>
          </div>

          <div className="rounded-xl bg-white p-4 shadow-sm">
            <p className="font-semibold">
              SQL Server
            </p>

            <p className="mt-1 text-sm text-slate-500">
              SQL Server 2019+
            </p>
          </div>

        </div>

      </div>

    </div>
  );
}