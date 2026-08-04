import { useEffect } from "react";

import {
  Brain,
  CheckCircle2,
  Clock3,
  Database,
  Loader2,
  Sparkles,
  Table2,
} from "lucide-react";

import {
  useAppDispatch,
  useAppSelector,
} from "../../../redux/hooks";

import {
  loadIndexStatus,
  selectActiveConnection,
  selectDatabaseLoading,
  selectIndexProgress,
  selectIndexStatistics,
  selectIndexStatus,
} from "../../../redux/database";

interface Props {
  onCompleted: () => void;
}

const STEPS = [
  "Connecting to database",
  "Reading schema",
  "Analyzing relationships",
  "Generating metadata",
  "Creating embeddings",
  "Building vector index",
  "Optimizing search",
  "Finalizing",
];

export default function IndexProgress({
  onCompleted,
}: Props) {
  const dispatch = useAppDispatch();

  const loading =
    useAppSelector(
      selectDatabaseLoading,
    );

  const connection =
    useAppSelector(
      selectActiveConnection,
    );

  const progress =
    useAppSelector(
      selectIndexProgress,
    );

  const statistics =
    useAppSelector(
      selectIndexStatistics,
    );

  const status =
    useAppSelector(
      selectIndexStatus,
    );

  useEffect(() => {
    if (!connection?.id) return;

    const timer = setInterval(() => {
      dispatch(loadIndexStatus(connection.id) as any);
    }, 1500);

    return () =>
      clearInterval(timer);
  }, [
    dispatch,
    connection,
  ]);

  useEffect(() => {
    if (status === "completed") {
      onCompleted();
    }
  }, [
    status,
    onCompleted,
  ]);

  const currentStep = Math.min(
    Math.floor(
      (progress / 100) *
        STEPS.length,
    ),
    STEPS.length - 1,
  );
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

        {status === "completed" ? (

          <CheckCircle2
            size={54}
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

        <span className="font-semibold text-slate-700">
          Overall Progress
        </span>

        <span className="text-3xl font-bold text-violet-600">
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
            duration-500
          "
        />

      </div>

    </div>

    {/* Current Step */}

    <div className="rounded-3xl border border-slate-200 bg-white p-8 shadow-sm">

      <div className="mb-6 flex items-center justify-between">

        <h2 className="text-xl font-bold">
          AI Processing
        </h2>

        <span className="rounded-full bg-violet-100 px-4 py-2 text-sm font-semibold text-violet-700">

          Step {currentStep + 1} / {STEPS.length}

        </span>

      </div>

      <div className="space-y-5">

        {STEPS.map((item, index) => (

          <div
            key={item}
            className="flex items-center gap-4"
          >

            {index < currentStep ? (

              <CheckCircle2
                size={22}
                className="text-green-600"
              />

            ) : index === currentStep ? (

              <Loader2
                size={22}
                className="animate-spin text-violet-600"
              />

            ) : (

              <div className="h-5 w-5 rounded-full border border-slate-300" />

            )}

            <span
              className={
                index <= currentStep
                  ? "font-medium text-slate-900"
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

    <div className="grid gap-6 md:grid-cols-2 xl:grid-cols-4">

      <Stat
        icon={<Table2 />}
        title="Tables"
        value={`${statistics?.processedTables ?? 0} / ${statistics?.totalTables ?? 0}`}
      />

      <Stat
        icon={<Database />}
        title="Chunks"
        value={(statistics?.processedChunks ?? 0).toLocaleString()}
      />

      <Stat
        icon={<Brain />}
        title="Embeddings"
        value={(statistics?.embeddings ?? 0).toLocaleString()}
      />

      <Stat
        icon={<Clock3 />}
        title="ETA"
        value={
          status === "completed"
            ? "Done"
            : `${statistics?.etaSeconds ?? 0} sec`
        }
      />

    </div>

    {/* Status */}

    <div className="rounded-3xl border border-green-200 bg-green-50 p-6">

      <div className="flex items-center gap-4">

        <Sparkles
          className="text-green-600"
          size={26}
        />

        <div>

          <p className="font-semibold text-green-700">
            Database
          </p>

          <p className="text-green-600">
            {connection?.database}
          </p>

        </div>

      </div>

    </div>

  </div>
);
/* ------------------------------------------------------- */

interface StatProps {
  icon: React.ReactNode;
  title: string;
  value: string | number;
}

function Stat({
  icon,
  title,
  value,
}: StatProps) {
  return (
    <div
      className="
        group
        rounded-3xl
        border
        border-slate-200
        bg-white
        p-6
        shadow-sm
        transition-all
        duration-300
        hover:-translate-y-1
        hover:border-violet-300
        hover:shadow-xl
      "
    >
      <div className="flex items-center justify-between">

        <div
          className="
            flex
            h-12
            w-12
            items-center
            justify-center
            rounded-2xl
            bg-violet-100
            text-violet-600
            transition-all
            duration-300
            group-hover:scale-110
            group-hover:bg-violet-600
            group-hover:text-white
          "
        >
          {icon}
        </div>

        <span
          className="
            rounded-full
            bg-green-100
            px-3
            py-1
            text-xs
            font-semibold
            text-green-700
          "
        >
          Live
        </span>

      </div>

      <p className="mt-6 text-sm font-medium text-slate-500">
        {title}
      </p>

      <p className="mt-2 text-3xl font-bold text-slate-900">
        {value}
      </p>

    </div>
  );
}
}