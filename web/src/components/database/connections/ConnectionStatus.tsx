import { useEffect } from "react";

import {
  ArrowRight,
  CheckCircle2,
  Database,
  Loader2,
  Server,
  Shield,
  Timer,
  XCircle,
} from "lucide-react";

import {
  useAppDispatch,
  useAppSelector,
} from "../../../redux/hooks";

import {
  loadSchema,
  selectActiveConnection,
  selectDatabaseError,
  selectDatabaseLoading,
} from "../../../redux/database";

interface Props {
  onSuccess: () => void;
  onFailed: () => void;
}

export default function ConnectionStatus({
  onSuccess,
  onFailed,
}: Props) {
  const dispatch = useAppDispatch();

  const loading =
    useAppSelector(
      selectDatabaseLoading,
    );

  const error =
    useAppSelector(
      selectDatabaseError,
    );

  const connection =
    useAppSelector(
      selectActiveConnection,
    );

  useEffect(() => {
    if (!connection?.id) return;

    dispatch(
      loadSchema(
        connection.id,
      ) as any,
    );
  }, [
    dispatch,
    connection,
  ]);

  const status =
    loading
      ? "loading"
      : error
      ? "failed"
      : "success";

        if (status === "failed") {
    return (
      <div className="rounded-3xl border border-red-200 bg-white p-12 shadow-sm">

        <div className="mx-auto max-w-lg text-center">

          <XCircle
            size={70}
            className="mx-auto text-red-500"
          />

          <h2 className="mt-6 text-3xl font-bold text-slate-900">
            Connection Failed
          </h2>

          <p className="mt-3 text-slate-500">
            {error ??
              "Unable to establish a connection with the selected database."}
          </p>

          <div className="mt-10 flex justify-center gap-4">

            <button
              onClick={onFailed}
              className="rounded-xl border border-slate-300 px-6 py-3 font-medium hover:bg-slate-100"
            >
              Back
            </button>

            <button
              onClick={() =>
                window.location.reload()
              }
              className="rounded-xl bg-red-600 px-6 py-3 font-medium text-white hover:bg-red-700"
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

      <div className="flex items-start justify-between">

        <div>

          <h2 className="text-3xl font-bold text-slate-900">

            {loading
              ? "Testing Database Connection"
              : "Connection Successful"}

          </h2>

          <p className="mt-2 text-slate-500">

            {loading
              ? "Please wait while we verify your database credentials."
              : "Your database is connected successfully and ready for AI indexing."}

          </p>

        </div>

        <div>

          {loading ? (

            <Loader2
              size={42}
              className="animate-spin text-violet-600"
            />

          ) : (

            <CheckCircle2
              size={46}
              className="text-green-600"
            />

          )}

        </div>

      </div>

      {/* Progress */}

      <div className="mt-10">

        <div className="mb-3 flex justify-between">

          <span className="font-medium text-slate-600">
            Status
          </span>

          <span
            className={`font-bold ${
              loading
                ? "text-violet-600"
                : "text-green-600"
            }`}
          >
            {loading
              ? "Connecting..."
              : "Completed"}
          </span>

        </div>

        <div className="h-3 overflow-hidden rounded-full bg-slate-200">

          <div
            className={`h-full rounded-full transition-all duration-700 ${
              loading
                ? "w-2/3 animate-pulse bg-gradient-to-r from-violet-600 to-indigo-600"
                : "w-full bg-gradient-to-r from-green-500 to-emerald-500"
            }`}
          />

        </div>

      </div>

      {/* Connection Summary */}

      <div className="mt-10 grid gap-5 md:grid-cols-2 xl:grid-cols-4">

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
          value={
            connection?.latency ??
            "18 ms"
          }
        />

        <Card
          icon={<Shield />}
          title="Security"
          value={
            connection?.ssl
              ? "SSL Enabled"
              : "Standard"
          }
        />

      </div>

      {/* Success Banner */}

      {!loading && (

        <div className="mt-10 rounded-2xl border border-green-200 bg-green-50 p-5">

          <div className="flex items-center gap-3">

            <CheckCircle2
              className="text-green-600"
              size={24}
            />

            <div>

              <p className="font-semibold text-green-700">
                Database Connected Successfully
              </p>

              <p className="text-sm text-green-600">
                Schema discovery will begin in the next step.
              </p>

            </div>

          </div>

        </div>

      )}

      {/* Footer */}

      {!loading && (

        <div className="mt-10 flex justify-end">

          <button
            onClick={onSuccess}
            className="flex items-center gap-2 rounded-xl bg-gradient-to-r from-violet-600 to-indigo-600 px-8 py-3 font-semibold text-white shadow-lg transition hover:scale-105"
          >
            Continue

            <ArrowRight size={18} />

          </button>

        </div>

      )}

    </div>
  );
  /* ------------------------------------------------------------ */

interface CardProps {
  icon: React.ReactNode;
  title: string;
  value: string;
  color?: string;
}

function Card({
  icon,
  title,
  value,
  color = "text-violet-600",
}: CardProps) {
  return (
    <div
      className="
        group
        rounded-2xl
        border
        border-slate-200
        bg-white
        p-5
        transition-all
        duration-300
        hover:-translate-y-1
        hover:border-violet-300
        hover:shadow-lg
      "
    >
      <div
        className={`
          mb-4
          flex
          h-12
          w-12
          items-center
          justify-center
          rounded-xl
          bg-violet-50
          ${color}
        `}
      >
        {icon}
      </div>

      <p className="text-sm font-medium text-slate-500">
        {title}
      </p>

      <p
        className="
          mt-2
          break-all
          text-lg
          font-semibold
          text-slate-900
        "
      >
        {value || "-"}
      </p>
    </div>
  );
}
};