import { useState } from "react";

import {
  ArrowLeft,
  Database,
  CheckCircle2,
} from "lucide-react";

import { useNavigate } from "react-router-dom";

import DatabaseConnectionForm from "@/components/database/connections/DatabaseConnectionForm";
import ConnectionStatus from "@/components/database/connections/ConnectionStatus";
import SchemaPreview from "@/components/database/schema/SchemaPreview";
import TableSelector from "@/components/database/schema/TableSelector";
import IndexProgress from "@/components/database/dashboard/IndexProgress";
import DatabaseDashboard from "@/components/database/dashboard/DatabaseDashboard";

export type SqlStep =
  | "connect"
  | "testing"
  | "preview"
  | "tables"
  | "indexing"
  | "dashboard";

export default function SqlConnectionPage() {
  const navigate = useNavigate();

  const [step, setStep] =
    useState<SqlStep>("connect");

  const [connectionInfo, setConnectionInfo] =
    useState<any>(null);

  const renderContent = () => {
    switch (step) {
      case "connect":
        return (
          <DatabaseConnectionForm
            onTestConnection={(
              data,
            ) => {
              setConnectionInfo(data);
              setStep("testing");
            }}
          />
        );

      case "testing":
        return (
          <ConnectionStatus
            connection={connectionInfo}
            onSuccess={() =>
              setStep("preview")
            }
            onFailed={() =>
              setStep("connect")
            }
          />
        );

      case "preview":
        return (
          <SchemaPreview
            connection={connectionInfo}
            onContinue={() =>
              setStep("tables")
            }
          />
        );

      case "tables":
        return (
          <TableSelector
            connection={connectionInfo}
            onStartIndex={() =>
              setStep("indexing")
            }
          />
        );

      case "indexing":
        return (
          <IndexProgress
            connection={connectionInfo}
            onCompleted={() =>
              setStep("dashboard")
            }
          />
        );

      case "dashboard":
        return (
          <DatabaseDashboard
            connection={connectionInfo}
          />
        );

      default:
        return null;
    }
  };

  return (
    <div className="min-h-screen bg-slate-50">
      <div className="mx-auto max-w-7xl px-8 py-8">

        {/* Header */}

        <div className="mb-8 flex items-center justify-between">

          <div className="flex items-center gap-4">

            <button
              onClick={() =>
                navigate(-1)
              }
              className="rounded-xl border border-slate-200 bg-white p-3 transition hover:bg-slate-100"
            >
              <ArrowLeft size={20} />
            </button>

            <div
              className="flex h-14 w-14 items-center justify-center rounded-2xl
              bg-gradient-to-br from-violet-500 to-indigo-600 text-white shadow-lg"
            >
              <Database size={28} />
            </div>

            <div>
              <h1 className="text-3xl font-bold text-slate-900">
                SQL Database
              </h1>

              <p className="mt-1 text-slate-500">
                Connect PostgreSQL,
                MySQL and SQL Server
                to AI.
              </p>
            </div>

          </div>

          <div className="rounded-full bg-green-50 px-4 py-2 text-sm font-semibold text-green-700">
            Enterprise
          </div>

        </div>

        {/* Stepper */}

        <div className="mb-8 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">

          <div className="grid grid-cols-6 gap-4">

            {[
              "Connect",
              "Test",
              "Preview",
              "Tables",
              "Index",
              "Ready",
            ].map(
              (
                label,
                index,
              ) => (
                <div
                  key={label}
                  className="flex flex-col items-center"
                >
                  <div
                    className={`flex h-10 w-10 items-center justify-center rounded-full ${
                      index <=
                      [
                        "connect",
                        "testing",
                        "preview",
                        "tables",
                        "indexing",
                        "dashboard",
                      ].indexOf(step)
                        ? "bg-violet-600 text-white"
                        : "bg-slate-200 text-slate-500"
                    }`}
                  >
                    <CheckCircle2
                      size={18}
                    />
                  </div>

                  <span className="mt-2 text-sm font-medium text-slate-600">
                    {label}
                  </span>
                </div>
              ),
            )}

          </div>

        </div>

        {/* Dynamic Content */}

        <div className="rounded-3xl border border-slate-200 bg-white p-8 shadow-sm">
          {renderContent()}
        </div>

      </div>
    </div>
  );
}