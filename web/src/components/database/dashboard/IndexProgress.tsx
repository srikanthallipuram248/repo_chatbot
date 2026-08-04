import { useEffect, useState } from "react";

import {
  Brain,
  CheckCircle2,
  Clock3,
  Database,
  Loader2,
  Sparkles,
  Table2,
} from "lucide-react";

interface Props {
  connection: any;

  onCompleted: () => void;
}

const STEPS = [
  "Connecting to database",
  "Reading database schema",
  "Analyzing table relationships",
  "Generating SQL metadata",
  "Creating AI embeddings",
  "Building semantic search index",
  "Optimizing retrieval",
  "Finalizing",
];

export default function IndexProgress({
  connection,
  onCompleted,
}: Props) {
  const [progress, setProgress] =
    useState(0);

  const [step, setStep] =
    useState(0);

  useEffect(() => {
    const timer = setInterval(() => {

      setProgress((prev) => {

        const next = prev + 2;

        if (
          next %
            Math.ceil(
              100 / STEPS.length,
            ) ===
          0
        ) {
          setStep((current) =>
            Math.min(
              current + 1,
              STEPS.length - 1,
            ),
          );
        }

        if (next >= 100) {

          clearInterval(timer);

          setTimeout(() => {
            onCompleted();
          }, 800);

          return 100;
        }

        return next;

      });

    }, 120);

    return () =>
      clearInterval(timer);

  }, [onCompleted]);

  return (
    <div className="space-y-8">

      {/* Header */}

      <div className="rounded-3xl bg-gradient-to-r from-violet-600 via-indigo-600 to-blue-600 p-8 text-white shadow-xl">

        <div className="flex items-center justify-between">

          <div>

            <h1 className="text-4xl font-bold">
              AI Database Indexing
            </h1>

            <p className="mt-2 text-violet-100">
              Preparing your database for intelligent search.
            </p>

          </div>

          {progress === 100 ? (
            <CheckCircle2
              size={52}
              className="text-green-300"
            />
          ) : (
            <Loader2
              size={46}
              className="animate-spin"
            />
          )}

        </div>

      </div>

      {/* Progress */}

      <div className="rounded-3xl border border-slate-200 bg-white p-8 shadow-sm">

        <div className="mb-4 flex items-center justify-between">

          <span className="font-semibold">
            Overall Progress
          </span>

          <span className="text-2xl font-bold text-violet-600">
            {progress}%
          </span>

        </div>

        <div className="h-4 rounded-full bg-slate-200">

          <div
            style={{
              width: `${progress}%`,
            }}
            className="h-full rounded-full bg-gradient-to-r from-violet-600 to-indigo-600 transition-all duration-300"
          />

        </div>

      </div>

      {/* Steps */}

      <div className="rounded-3xl border border-slate-200 bg-white p-8 shadow-sm">

        <h2 className="mb-6 text-xl font-bold">
          AI Processing
        </h2>

        <div className="space-y-5">

          {STEPS.map((item, index) => (

            <div
              key={item}
              className="flex items-center gap-4"
            >

              {index < step ? (
                <CheckCircle2
                  className="text-green-600"
                  size={22}
                />
              ) : index === step ? (
                <Loader2
                  className="animate-spin text-violet-600"
                  size={22}
                />
              ) : (
                <div className="h-5 w-5 rounded-full border border-slate-300" />
              )}

              <span
                className={
                  index <= step
                    ? "font-medium"
                    : "text-slate-500"
                }
              >
                {item}
              </span>

            </div>

          ))}

        </div>

      </div>

      {/* Statistics */}

      <div className="grid gap-6 md:grid-cols-4">

        <Stat
          icon={<Table2 />}
          title="Tables"
          value={`${Math.floor(progress * 0.42)} / 42`}
        />

        <Stat
          icon={<Database />}
          title="Chunks"
          value={(
            progress * 184
          ).toLocaleString()}
        />

        <Stat
          icon={<Brain />}
          title="Embeddings"
          value={(
            progress * 184
          ).toLocaleString()}
        />

        <Stat
          icon={<Clock3 />}
          title="ETA"
          value={
            progress === 100
              ? "Done"
              : `${Math.max(
                  1,
                  Math.floor(
                    (100 - progress) / 6,
                  ),
                )} sec`
          }
        />

      </div>

      {/* Footer */}

      <div className="rounded-3xl border border-green-200 bg-green-50 p-6">

        <div className="flex items-center gap-3">

          <Sparkles className="text-green-600" />

          <div>

            <p className="font-semibold text-green-700">
              Database
            </p>

            <p className="text-green-600">
              {connection?.database ??
                "sales_db"}
            </p>

          </div>

        </div>

      </div>

    </div>
  );
}

interface StatProps {
  icon: React.ReactNode;

  title: string;

  value: string;
}

function Stat({
  icon,
  title,
  value,
}: StatProps) {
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