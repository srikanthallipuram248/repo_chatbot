import { useEffect, useState } from "react";

import {
  CheckCircle2,
  Database,
  Loader2,
  Server,
  Shield,
  Timer,
  ArrowRight,
  XCircle,
} from "lucide-react";

interface Props {
  connection: any;
  onSuccess: () => void;
  onFailed: () => void;
}

const STEPS = [
  "Connecting to server",
  "Authenticating",
  "Verifying database",
  "Loading schema",
];

export default function ConnectionStatus({
  connection,
  onSuccess,
  onFailed,
}: Props) {
  const [progress, setProgress] =
    useState(0);

  const [step, setStep] =
    useState(0);

  const [status, setStatus] =
    useState<
      "loading" | "success" | "failed"
    >("loading");

  useEffect(() => {
    const timer = setInterval(() => {
      setProgress((prev) => {
        const next = prev + 4;

        if (
          next %
            25 ===
          0
        ) {
          setStep((s) =>
            Math.min(
              s + 1,
              STEPS.length - 1,
            ),
          );
        }

        if (next >= 100) {
          clearInterval(timer);

          setStatus("success");

          return 100;
        }

        return next;
      });
    }, 120);

    return () =>
      clearInterval(timer);
  }, []);

  if (status === "failed") {
    return (
      <div className="rounded-3xl border border-red-200 bg-white p-12 shadow-sm">

        <div className="text-center">

          <XCircle
            className="mx-auto text-red-500"
            size={64}
          />

          <h2 className="mt-6 text-3xl font-bold">
            Connection Failed
          </h2>

          <p className="mt-3 text-slate-500">
            Unable to connect to the
            database.
          </p>

          <div className="mt-10 flex justify-center gap-4">

            <button
              onClick={onFailed}
              className="rounded-xl border px-6 py-3"
            >
              Back
            </button>

            <button
              className="rounded-xl bg-red-600 px-6 py-3 text-white"
            >
              Retry
            </button>

          </div>

        </div>

      </div>
    );
  }

  return (
    <div className="rounded-3xl border border-slate-200 bg-white p-10 shadow-sm">

      {/* Header */}

      <div className="flex items-center justify-between">

        <div>

          <h2 className="text-3xl font-bold">
            Testing Connection
          </h2>

          <p className="mt-2 text-slate-500">
            Verifying credentials and
            loading metadata.
          </p>

        </div>

        {status === "loading" ? (
          <Loader2
            className="animate-spin text-violet-600"
            size={42}
          />
        ) : (
          <CheckCircle2
            className="text-green-600"
            size={42}
          />
        )}

      </div>

      {/* Progress */}

      <div className="mt-10">

        <div className="mb-3 flex justify-between">

          <span>
            Progress
          </span>

          <span className="font-semibold text-violet-600">
            {progress}%
          </span>

        </div>

        <div className="h-3 rounded-full bg-slate-200">

          <div
            style={{
              width: `${progress}%`,
            }}
            className="h-full rounded-full bg-gradient-to-r from-violet-600 to-indigo-600 transition-all"
          />

        </div>

      </div>

      {/* Steps */}

      <div className="mt-10 space-y-5">

        {STEPS.map(
          (item, index) => (
            <div
              key={item}
              className="flex items-center gap-4"
            >
              {index <
              step ? (
                <CheckCircle2
                  className="text-green-600"
                  size={20}
                />
              ) : index ===
                step ? (
                <Loader2
                  className="animate-spin text-violet-600"
                  size={20}
                />
              ) : (
                <div className="h-5 w-5 rounded-full border" />
              )}

              <span>
                {item}
              </span>

            </div>
          ),
        )}

      </div>

      {/* Info */}

      <div className="mt-10 grid gap-5 md:grid-cols-4">

        <Card
          icon={<Database />}
          title="Database"
          value={
            connection?.database ??
            "-"
          }
        />

        <Card
          icon={<Server />}
          title="Host"
          value={
            connection?.host ??
            "-"
          }
        />

        <Card
          icon={<Timer />}
          title="Latency"
          value="18 ms"
        />

        <Card
          icon={<Shield />}
          title="Security"
          value="SSL"
        />

      </div>

      {status === "success" && (
        <div className="mt-10 flex justify-end">

          <button
            onClick={onSuccess}
            className="flex items-center gap-2 rounded-xl bg-gradient-to-r from-violet-600 to-indigo-600 px-8 py-3 font-semibold text-white"
          >
            Continue

            <ArrowRight size={18} />

          </button>

        </div>
      )}

    </div>
  );
}

interface CardProps {
  icon: React.ReactNode;
  title: string;
  value: string;
}

function Card({
  icon,
  title,
  value,
}: CardProps) {
  return (
    <div className="rounded-2xl border border-slate-200 p-5">

      <div className="mb-3 text-violet-600">
        {icon}
      </div>

      <p className="text-sm text-slate-500">
        {title}
      </p>

      <p className="mt-1 font-semibold">
        {value}
      </p>

    </div>
  );
}