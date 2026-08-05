import {
  ExternalLink,
  Eye,
  FileText,
} from "lucide-react";

import type { ChatSource } from "@/types/chat.types";

interface SourceCardProps {
  source: ChatSource;

  onPreview?: (
    source: ChatSource,
  ) => void;
}

export default function SourceCard({
  source,
  onPreview,
}: SourceCardProps) {
  const page =
    source.page ?? source.page_number;

  const title =
    source.filename ??
    source.title ??
    "Unknown Source";

  const score =
    source.score !== undefined
      ? Math.round(source.score * 100)
      : null;

  const canPreview =
    !!source.document_id;

  return (
    <div
      className="
        group
        rounded-xl
        border
        border-slate-200
        bg-white
        transition-all
        duration-200
        hover:border-blue-300
        hover:shadow-md
      "
    >
      <div className="flex items-center justify-between gap-4 p-4">

        {/* Left */}

        <div className="flex min-w-0 flex-1 items-center gap-4">

          <div
            className="
              flex
              h-10
              w-10
              shrink-0
              items-center
              justify-center
              rounded-lg
              bg-blue-50
              text-blue-600
            "
          >
            <FileText size={18} />
          </div>

          <div className="min-w-0 flex-1">

            <h3 className="truncate text-sm font-medium text-slate-900">
              {title}
            </h3>

            <div className="mt-1 flex flex-wrap items-center gap-2 text-xs text-slate-500">

              {page !== undefined && (
                <span>
                  Page {page}
                </span>
              )}

              {page !== undefined &&
                source.type && (
                  <span>•</span>
                )}

              {source.type && (
                <span className="capitalize">
                  {source.type}
                </span>
              )}

            </div>

          </div>

        </div>

        {/* Right */}

        <div className="flex items-center gap-2">

          <button
            type="button"
            title={
              canPreview
                ? "Preview document"
                : "Preview unavailable"
            }
            disabled={!canPreview}
            onClick={() => {
              if (canPreview) {
                onPreview?.(source);
              }
            }}
            className={`
              flex
              items-center
              gap-1.5
              rounded-lg
              border
              px-3
              py-1.5
              text-xs
              font-medium
              transition-all
              ${
                canPreview
                  ? "border-violet-200 bg-white text-violet-600 hover:border-violet-300 hover:bg-violet-50"
                  : "cursor-not-allowed border-slate-200 bg-slate-100 text-slate-400"
              }
            `}
          >
            <Eye size={15} />
            Preview
          </button>

          {score !== null && (
            <span
              className="
                rounded-full
                bg-emerald-50
                px-2.5
                py-1
                text-xs
                font-semibold
                text-emerald-700
              "
            >
              {score}% Match
            </span>
          )}

          {source.url && (
            <a
              href={source.url}
              target="_blank"
              rel="noopener noreferrer"
              title="Open source"
              className="
                rounded-lg
                p-2
                text-slate-500
                transition-colors
                hover:bg-slate-100
                hover:text-blue-600
              "
            >
              <ExternalLink size={16} />
            </a>
          )}

        </div>

      </div>
    </div>
  );
}