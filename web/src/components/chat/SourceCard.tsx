import {
  Code2,
  Database,
  ExternalLink,
  FileText,
  Globe2,
  HardDrive,
  Image as ImageIcon,
} from "lucide-react";

import type { ChatSource } from "@/types/chat.types";

interface SourceCardProps {
  source: ChatSource;
  onPreview?: (source: ChatSource) => void;
}

function getSourceIcon(type: ChatSource["type"]) {
  switch (type) {
    case "web":
      return <Globe2 size={21} />;

    case "repository":
      return <Code2 size={21} />;

    case "drive":
      return <HardDrive size={21} />;

    case "image":
      return <ImageIcon size={21} />;

    case "sql":
      return <Database size={21} />;

    default:
      return <FileText size={21} />;
  }
}

function getIconClass(type: ChatSource["type"]) {
  switch (type) {
    case "web":
      return "bg-blue-50 text-blue-600";

    case "repository":
      return "bg-slate-100 text-slate-700";

    case "drive":
      return "bg-amber-50 text-amber-600";

    case "image":
      return "bg-pink-50 text-pink-600";

    case "sql":
      return "bg-emerald-50 text-emerald-600";

    default:
      return "bg-violet-50 text-violet-600";
  }
}

function getSourceLabel(type: ChatSource["type"]) {
  switch (type) {
    case "web":
      return "Web";

    case "repository":
      return "Repository";

    case "drive":
      return "Google Drive";

    case "image":
      return "Image";

    case "sql":
      return "Database";

    default:
      return "Document";
  }
}

export default function SourceCard({
  source,
  onPreview,
}: SourceCardProps) {
  const isWeb = source.type === "web";

  const hasUrl =
    typeof source.url === "string" &&
    source.url.trim().length > 0;

  const hasDocument = Boolean(source.document_id);

  const title =
    source.title ||
    source.filename ||
    "Untitled source";

  const page =
    source.page_number ??
    source.page;

  const match =
    typeof source.score === "number"
      ? Math.round(source.score * 100)
      : null;

  const sourceLabel =
    getSourceLabel(source.type);

  const handlePreview = () => {
    if (hasDocument) {
      onPreview?.(source);
    }
  };

  // ==========================================================
  // WEB SOURCE
  // ==========================================================

  if (isWeb) {
    return (
      <div
        className="
          group
          flex
          w-full
          items-center
          gap-5
          rounded-2xl
          border
          border-slate-200
          bg-white
          px-5
          py-4
          transition-all
          duration-200
          hover:border-blue-200
          hover:shadow-sm
        "
      >
        {/* ICON */}

        <div
          className={`
            flex
            h-14
            w-14
            shrink-0
            items-center
            justify-center
            rounded-2xl
            ${getIconClass(source.type)}
          `}
        >
          {getSourceIcon(source.type)}
        </div>

        {/* INFORMATION */}

        <div className="min-w-0 flex-1">
          <div className="flex min-w-0 items-center gap-2">
            <h3
              title={title}
              className="
                truncate
                text-[16px]
                font-semibold
                leading-6
                text-slate-900
              "
            >
              {title}
            </h3>

            <Globe2
              size={14}
              className="shrink-0 text-blue-500"
            />
          </div>

          <div
            className="
              mt-1
              flex
              items-center
              gap-2
              text-sm
              text-slate-500
            "
          >
            {page !== undefined &&
              page !== null && (
                <>
                  <span>
                    Page {page}
                  </span>

                  <span className="text-slate-300">
                    •
                  </span>
                </>
              )}

            <span>
              {sourceLabel}
            </span>
          </div>
        </div>

        {/* MATCH */}

        {match !== null && (
          <div
            className="
              shrink-0
              rounded-full
              bg-emerald-50
              px-3
              py-1.5
              text-sm
              font-medium
              text-emerald-600
            "
          >
            {match}% Match
          </div>
        )}

        {/* ==================================================
            OPEN / REDIRECT BUTTON
        ================================================== */}

        {hasUrl && (
          <a
            href={source.url}
            target="_blank"
            rel="noopener noreferrer"
            className="
              flex
              shrink-0
              items-center
              gap-2
              rounded-lg
              border
              border-blue-200
              bg-blue-50
              px-3.5
              py-2
              text-sm
              font-semibold
              text-blue-600
              transition-all
              hover:border-blue-300
              hover:bg-blue-100
              hover:text-blue-700
              focus:outline-none
              focus:ring-2
              focus:ring-blue-200
            "
            title="Open source"
          >
            <ExternalLink size={16} />

            <span>
              Open
            </span>
          </a>
        )}
      </div>
    );
  }

  // ==========================================================
  // DOCUMENT / INTERNAL SOURCE
  // ==========================================================

  return (
    <div
      className="
        group
        flex
        w-full
        items-center
        gap-5
        rounded-2xl
        border
        border-slate-200
        bg-white
        px-5
        py-4
        transition-all
        duration-200
        hover:border-violet-200
        hover:shadow-sm
      "
    >
      {/* ICON */}

      <div
        className={`
          flex
          h-14
          w-14
          shrink-0
          items-center
          justify-center
          rounded-2xl
          ${getIconClass(source.type)}
        `}
      >
        {getSourceIcon(source.type)}
      </div>

      {/* INFORMATION */}

      <div className="min-w-0 flex-1">
        <h3
          title={title}
          className="
            truncate
            text-[16px]
            font-semibold
            leading-6
            text-slate-900
          "
        >
          {title}
        </h3>

        <div
          className="
            mt-1
            flex
            items-center
            gap-2
            text-sm
            text-slate-500
          "
        >
          {page !== undefined &&
            page !== null && (
              <>
                <span>
                  Page {page}
                </span>

                <span className="text-slate-300">
                  •
                </span>
              </>
            )}

          <span>
            {sourceLabel}
          </span>
        </div>
      </div>

      {/* MATCH */}

      {match !== null && (
        <div
          className="
            shrink-0
            rounded-full
            bg-emerald-50
            px-3
            py-1.5
            text-sm
            font-medium
            text-emerald-600
          "
        >
          {match}% Match
        </div>
      )}

      {/* DOCUMENT PREVIEW */}

      {hasDocument && (
        <button
          type="button"
          onClick={handlePreview}
          className="
            flex
            shrink-0
            items-center
            gap-2
            rounded-lg
            border
            border-violet-200
            bg-violet-50
            px-3.5
            py-2
            text-sm
            font-semibold
            text-violet-600
            transition-all
            hover:border-violet-300
            hover:bg-violet-100
            hover:text-violet-700
          "
        >
          <FileText size={16} />

          <span>
            Preview
          </span>
        </button>
      )}
    </div>
  );
}