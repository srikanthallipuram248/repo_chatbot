import { useEffect, useState } from "react";

import {
  CheckCircle2,
  Database,
  Loader2,
  Server,
  XCircle,
} from "lucide-react";

interface Props {
  connection: any;
  onSuccess: () => void;
  onFailed: () => void;
}

export default function ConnectionStatus({
  connection,
  onSuccess,
  onFailed,
}: Props) {
  const [status, setStatus] = useState<
    "loading" | "success" | "failed"
  >("loading");

  useEffect(() => {
    const timer = setTimeout(() => {
      // TODO:
      // Replace with actual API response later

      const success = true;

      if (success) {
        setStatus("success");
      } else {
        setStatus("failed");
      }
    }, 2500);

    return () => clearTimeout(timer);
  }, []);

  return (
    <div className="mx-auto max-w-3xl">

      <div className="rounded-3xl border border-slate-200 bg-white p-10 shadow-sm">

        {status === "loading" && (
          <div className="text-center">

            <div className="mx-auto mb-6 flex h-24 w-24 items-center justify-center rounded-full bg-violet-100">
              <Loader2
                size={42}
                className="animate-spin text-violet-600"
              />
            </div>

            <h2 className="text-3xl font-bold">
              Testing Connection
            </h2>

            <p className="mt-3 text-slate-500">
              Verifying your database credentials...
            </p>

            <div className="mt-10 h-3 overflow-hidden rounded-full bg-slate-200">

              <div
                className="
                  h-full
                  w-2/3
                  animate-pulse
                  rounded-full
                  bg-gradient-to-r
                  from-violet-600
                  to-indigo-600
                "
              />

            </div>

          </div>
        )}

        {status === "success" && (
          <div>

            <div className="text-center">

              <div className="mx-auto mb-6 flex h-24 w-24 items-center justify-center rounded-full bg-green-100">

                <CheckCircle2
                  size={50}
                  className="text-green-600"
                />

              </div>

              <h2 className="text-3xl font-bold text-slate-900">
                Connection Successful
              </h2>

              <p className="mt-2 text-slate-500">
                Database connection established successfully.
              </p>

            </div>

            <div className="mt-10 grid gap-5 md:grid-cols-2">

              <div className="rounded-2xl border border-slate-200 p-5">

                <div className="mb-2 flex items-center gap-2">

                  <Database
                    size={18}
                    className="text-violet-600"
                  />

                  <span className="font-semibold">
                    Database
                  </span>

                </div>

                <p className="text-slate-600">
                  {connection?.database ||
                    "-"}
                </p>

              </div>

              <div className="rounded-2xl border border-slate-200 p-5">

                <div className="mb-2 flex items-center gap-2">

                  <Server
                    size={18}
                    className="text-violet-600"
                  />

                  <span className="font-semibold">
                    Host
                  </span>

                </div>

                <p className="text-slate-600">
                  {connection?.host ||
                    "-"}
                </p>

              </div>

            </div>

            <div className="mt-10 flex justify-end">

              <button
                onClick={onSuccess}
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
                  transition
                  hover:scale-105
                "
              >
                Continue →
              </button>

            </div>

          </div>
        )}

        {status === "failed" && (
          <div className="text-center">

            <div className="mx-auto mb-6 flex h-24 w-24 items-center justify-center rounded-full bg-red-100">

              <XCircle
                size={50}
                className="text-red-600"
              />

            </div>

            <h2 className="text-3xl font-bold">
              Connection Failed
            </h2>

            <p className="mt-3 text-slate-500">
              Unable to connect to your
              database. Please verify the
              credentials and try again.
            </p>

            <div className="mt-10 flex justify-center gap-4">

              <button
                onClick={onFailed}
                className="
                  rounded-xl
                  border
                  border-slate-300
                  px-6
                  py-3
                  font-semibold
                "
              >
                Back
              </button>

              <button
                onClick={() =>
                  window.location.reload()
                }
                className="
                  rounded-xl
                  bg-red-600
                  px-6
                  py-3
                  font-semibold
                  text-white
                "
              >
                Retry
              </button>

            </div>

          </div>
        )}

      </div>

    </div>
  );
}