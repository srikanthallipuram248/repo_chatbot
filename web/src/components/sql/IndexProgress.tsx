import { useEffect, useState } from "react";

import {
  CheckCircle2,
  Brain,
  Database,
  Loader2,
  Sparkles,
} from "lucide-react";

interface Props {
  connection: any;
  onCompleted: () => void;
}

const STEPS = [
  "Connecting to database...",
  "Reading database schema...",
  "Discovering relationships...",
  "Extracting table metadata...",
  "Generating AI embeddings...",
  "Building semantic index...",
  "Optimizing search...",
  "Finalizing...",
];

export default function IndexProgress({
  connection,
  onCompleted,
}: Props) {
  const [progress, setProgress] =
    useState(0);

  const [stepIndex, setStepIndex] =
    useState(0);

  useEffect(() => {
    const timer = setInterval(() => {
      setProgress((prev) => {
        const next = prev + 2;

        if (
          next %
            Math.floor(
              100 / STEPS.length,
            ) ===
          0
        ) {
          setStepIndex((current) =>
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
    <div className="mx-auto max-w-5xl">

      <div className="rounded-3xl border border-slate-200 bg-white p-10 shadow-sm">

        <div className="text-center">

          <div className="mx-auto mb-6 flex h-24 w-24 items-center justify-center rounded-full bg-violet-100">

            {progress === 100 ? (
              <CheckCircle2
                size={48}
                className="text-green-600"
              />
            ) : (
              <Loader2
                size={42}
                className="animate-spin text-violet-600"
              />
            )}

          </div>

          <h2 className="text-3xl font-bold text-slate-900">
            {progress === 100
              ? "Database Indexed"
              : "AI Indexing Database"}
          </h2>

          <p className="mt-3 text-slate-500">
            {progress === 100
              ? "Your SQL database is now ready for AI search."
              : "Please wait while we prepare your database for semantic search."}
          </p>

        </div>

        {/* Progress */}

        <div className="mt-10">

          <div className="mb-3 flex justify-between">

            <span className="font-medium text-slate-700">
              Progress
            </span>

            <span className="font-bold text-violet-600">
              {progress}%
            </span>

          </div>

          <div className="h-4 overflow-hidden rounded-full bg-slate-200">

            <div
              style={{
                width: `${progress}%`,
              }}
              className="
                h-full
                rounded-full
                bg-gradient-to-r
                from-violet-600
                to-indigo-600
                transition-all
                duration-300
              "
            />

          </div>

        </div>

        {/* Current Step */}

        <div className="mt-8 rounded-2xl bg-slate-50 p-6">

          <div className="flex items-center gap-3">

            <Brain className="text-violet-600" />

            <div>

              <p className="text-sm text-slate-500">
                Current Step
              </p>

              <p className="font-semibold">
                {STEPS[stepIndex]}
              </p>

            </div>

          </div>

        </div>

        {/* Statistics */}

        <div className="mt-8 grid gap-5 md:grid-cols-3">

          <div className="rounded-2xl border border-slate-200 p-5">

            <div className="mb-3 flex items-center gap-2">

              <Database
                className="text-violet-600"
                size={18}
              />

              <span className="font-medium">
                Database
              </span>

            </div>

            <p className="text-xl font-bold">
              {connection?.database ??
                "chatbot"}
            </p>

          </div>

          <div className="rounded-2xl border border-slate-200 p-5">

            <div className="mb-3 flex items-center gap-2">

              <Sparkles
                className="text-green-600"
                size={18}
              />

              <span className="font-medium">
                AI Status
              </span>

            </div>

            <p className="text-xl font-bold text-green-600">
              {progress === 100
                ? "Ready"
                : "Processing"}
            </p>

          </div>

          <div className="rounded-2xl border border-slate-200 p-5">

            <div className="mb-3 flex items-center gap-2">

              <Brain
                className="text-indigo-600"
                size={18}
              />

              <span className="font-medium">
                Embeddings
              </span>

            </div>

            <p className="text-xl font-bold">
              {Math.floor(
                progress * 124,
              ).toLocaleString()}
            </p>

          </div>

        </div>

      </div>

    </div>
  );
}