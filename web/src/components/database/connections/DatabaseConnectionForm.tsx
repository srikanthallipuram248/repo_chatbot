import { useState } from "react";

import {
  Activity,
  Database,
  Eye,
  EyeOff,
  HardDrive,
  Lock,
  Server,
  Settings,
  User,
} from "lucide-react";

import DatabaseTypeCard from "../common/DatabaseTypeCard";

import {
  useAppDispatch,
  useAppSelector,
} from "../../../redux/hooks";

import {
  connectDatabase,
  selectDatabaseLoading,
} from "../../../redux/database";

interface Props {
  onTestConnection: (connection: any) => void;
}

const DATABASES = [
  {
    id: "postgresql",
    title: "PostgreSQL",
    logo: (
      <Database className="h-8 w-8 text-[#336791]" />
    ),
  },
  {
    id: "mysql",
    title: "MySQL",
    logo: (
      <Database className="h-8 w-8 text-[#00758F]" />
    ),
  },
  {
    id: "sqlserver",
    title: "SQL Server",
    logo: (
      <Database className="h-8 w-8 text-red-500" />
    ),
  },
  {
    id: "oracle",
    title: "Oracle",
    logo: (
      <Database className="h-8 w-8 text-red-600" />
    ),
  },
  {
    id: "sqlite",
    title: "SQLite",
    logo: (
      <Database className="h-8 w-8 text-indigo-500" />
    ),
  },
  {
    id: "mongodb",
    title: "MongoDB",
    logo: (
      <Database className="h-8 w-8 text-green-600" />
    ),
  },
];

const DEFAULT_PORTS: Record<
  string,
  string
> = {
  postgresql: "5432",
  mysql: "3306",
  sqlserver: "1433",
  oracle: "1521",
  sqlite: "",
  mongodb: "27017",
};

export default function DatabaseConnectionForm({
  onTestConnection,
}: Props) {
  const dispatch =
    useAppDispatch();

  const loading =
    useAppSelector(
      selectDatabaseLoading,
    );

  const [showPassword, setShowPassword] =
    useState(false);

  const [form, setForm] =
    useState({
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

  const updateDatabaseType = (
    databaseType: string,
  ) => {
    setForm((prev) => ({
      ...prev,
      databaseType,
      port:
        DEFAULT_PORTS[
          databaseType
        ] ?? prev.port,
    }));
  };

  const isFormValid =
    form.connectionName.trim() !==
      "" &&
    form.host.trim() !== "" &&
    form.database.trim() !== "" &&
    form.username.trim() !== "" &&
    form.password.trim() !== "";

  const handleConnect =
    async () => {
      try {
        const response =
          await dispatch(
            connectDatabase({
              connectionName:
                form.connectionName,

              databaseType:
                form.databaseType,

              host: form.host,

              port: Number(
                form.port,
              ),

              database:
                form.database,

              username:
                form.username,

              password:
                form.password,
            }) as any,
          );

        onTestConnection(
          response,
        );
      } catch (error) {
        console.error(error);
      }
    };
      return (
    <div className="grid gap-8 lg:grid-cols-[280px_1fr]">

      {/* Left Progress */}

      <div className="sticky top-6 h-fit rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">

        <h2 className="text-xl font-bold">
          Database Setup
        </h2>

        <p className="mt-2 text-sm text-slate-500">
          Complete these steps to enable AI-powered database analysis.
        </p>

        <div className="mt-8 space-y-6">

          {[
            "Connect Database",
            "Verify Connection",
            "Preview Schema",
            "Select Tables",
            "AI Indexing",
            "Dashboard",
          ].map((step, index) => (

            <div
              key={step}
              className="flex items-center gap-4"
            >

              <div
                className={`flex h-10 w-10 items-center justify-center rounded-full text-sm font-bold transition-all ${
                  index === 0
                    ? "bg-gradient-to-r from-violet-600 to-indigo-600 text-white shadow-lg"
                    : "border border-slate-300 bg-white text-slate-500"
                }`}
              >
                {index + 1}
              </div>

              <div>

                <p
                  className={`font-medium ${
                    index === 0
                      ? "text-violet-700"
                      : "text-slate-600"
                  }`}
                >
                  {step}
                </p>

              </div>

            </div>

          ))}

        </div>

      </div>

      {/* Right */}

      <div className="rounded-3xl border border-slate-200 bg-white p-8 shadow-sm">

        <div className="flex items-start justify-between">

          <div>

            <h1 className="text-3xl font-bold text-slate-900">
              Connect Database
            </h1>

            <p className="mt-2 text-slate-500">
              Connect your database securely and let AI understand your schema.
            </p>

          </div>

          <div className="rounded-2xl bg-violet-50 px-5 py-3">

            <p className="text-xs font-medium uppercase text-violet-600">
              Step
            </p>

            <p className="text-2xl font-bold text-violet-700">
              1 / 6
            </p>

          </div>

        </div>

        {/* Database Types */}

        <div className="mt-10">

          <h3 className="mb-4 text-lg font-semibold">
            Database Type
          </h3>

          <div className="grid gap-5 md:grid-cols-3 xl:grid-cols-6">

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
                  updateDatabaseType(
                    item.id,
                  )
                }
              />

            ))}

          </div>

        </div>

        {/* Form */}

        <div className="mt-10 grid gap-6 md:grid-cols-2">

          <Input
            icon={<Activity size={18} />}
            label="Connection Name"
            value={form.connectionName}
            placeholder="Production PostgreSQL"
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
            placeholder="localhost"
            onChange={(v) =>
              updateField(
                "host",
                v,
              )
            }
          />

          <Input
            icon={<HardDrive size={18} />}
            label="Port"
            value={form.port}
            placeholder="5432"
            onChange={(v) =>
              updateField(
                "port",
                v,
              )
            }
          />

          <Input
            icon={<Database size={18} />}
            label="Database"
            value={form.database}
            placeholder="sales_db"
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
            placeholder="postgres"
            onChange={(v) =>
              updateField(
                "username",
                v,
              )
            }
          />

          {/* Password */}

          <div>

            <label className="mb-2 block text-sm font-medium">
              Password
            </label>

            <div className="flex items-center rounded-xl border border-slate-200 focus-within:border-violet-500">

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
                placeholder="••••••••"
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
                className="px-4 text-slate-500"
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
          className="mt-8 flex w-full items-center justify-center gap-2 rounded-2xl border border-slate-200 py-4 font-medium transition hover:bg-slate-50"
        >

          <Settings size={18} />

          Advanced Connection Settings

        </button>

        {/* Footer */}

        <div className="mt-10 flex justify-end gap-4">

          <button
            type="button"
            className="rounded-xl border border-violet-500 px-6 py-3 font-semibold text-violet-600 transition hover:bg-violet-50"
          >
            Test Connection
          </button>

          <button
            type="button"
            disabled={
              !isFormValid ||
              loading
            }
            onClick={handleConnect}
            className="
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
              disabled:cursor-not-allowed
              disabled:opacity-50
            "
          >
            {loading
              ? "Connecting..."
              : "Connect & Continue"}
          </button>

        </div>

      </div>

    </div>
  );

  /* ------------------------------------------------------------ */

interface InputProps {
  label: string;
  value: string;
  icon: React.ReactNode;
  onChange: (value: string) => void;

  placeholder?: string;

  type?: string;

  disabled?: boolean;

  required?: boolean;

  error?: string;
}

function Input({
  label,
  value,
  icon,
  onChange,
  placeholder,
  type = "text",
  disabled = false,
  required = false,
  error,
}: InputProps) {
  return (
    <div className="space-y-2">

      <label className="flex items-center gap-1 text-sm font-semibold text-slate-700">

        {label}

        {required && (
          <span className="text-red-500">*</span>
        )}

      </label>

      <div
        className={[
          "flex items-center",
          "rounded-xl",
          "border",
          "bg-white",
          "transition-all",
          "duration-200",

          error
            ? "border-red-500"

            : "border-slate-200 focus-within:border-violet-500 focus-within:ring-4 focus-within:ring-violet-100",

          disabled
            ? "cursor-not-allowed bg-slate-100"
            : "",
        ].join(" ")}
      >

        <div className="px-4 text-slate-400">
          {icon}
        </div>

        <input
          type={type}
          value={value}
          disabled={disabled}
          placeholder={placeholder}
          onChange={(e) =>
            onChange(e.target.value)
          }
          className="
            flex-1
            rounded-r-xl
            bg-transparent
            py-3
            pr-4
            outline-none
            placeholder:text-slate-400
            disabled:cursor-not-allowed
          "
        />

      </div>

      {error && (
        <p className="text-xs text-red-500">
          {error}
        </p>
      )}

    </div>
  );
}
}