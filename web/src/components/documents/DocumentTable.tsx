import {
  Bot,
  Clock3,
  Eye,
  FileSpreadsheet,
  FileText,
  MoreVertical,
} from "lucide-react";

interface DocumentItem {
  id: string;
  name: string;
  type: "PDF" | "DOCX" | "XLSX" | "CSV";
  size: string;
  uploaded: string;
  status:
    | "Indexed"
    | "Processing"
    | "Failed"
    | "AI Ready";
}

interface Props {
  documents: DocumentItem[];
}

function getFileIcon(type: string) {
  switch (type) {
    case "XLSX":
    case "CSV":
      return (
        <FileSpreadsheet
          size={28}
          className="text-green-600"
        />
      );

    default:
      return (
        <FileText
          size={28}
          className="text-red-500"
        />
      );
  }
}

function getStatusColor(status: string) {
  switch (status) {
    case "Indexed":
      return "bg-green-100 text-green-700";

    case "AI Ready":
      return "bg-violet-100 text-violet-700";

    case "Processing":
      return "bg-amber-100 text-amber-700";

    default:
      return "bg-red-100 text-red-700";
  }
}

export default function DocumentTable({
  documents,
}: Props) {
  return (
    <div className="overflow-hidden rounded-3xl border border-slate-200 bg-white shadow-sm">

      {/* Header */}

      <div className="flex items-center justify-between border-b border-slate-200 px-6 py-5">

        <div>

          <h2 className="text-xl font-bold text-slate-900">
            Uploaded Documents
          </h2>

          <p className="mt-1 text-sm text-slate-500">
            Manage and explore your AI knowledge documents
          </p>

        </div>

        <div className="rounded-full bg-violet-100 px-4 py-2 text-sm font-semibold text-violet-700">
          {documents.length} Documents
        </div>

      </div>
            {/* Document List */}

      <div className="space-y-5 bg-slate-50 p-6">

        {documents.length > 0 &&

          documents.map((doc) => (

            <div
              key={doc.id}
              className="
                group
                flex
                items-center
                justify-between
                rounded-2xl
                border
                border-slate-200
                bg-white
                p-5
                shadow-sm
                transition-all
                duration-200
                hover:-translate-y-1
                hover:border-violet-300
                hover:shadow-lg
              "
            >

              {/* Left */}

              <div className="flex flex-1 items-center gap-5">

                {/* File Icon */}

                <div
                  className="
                    flex
                    h-16
                    w-16
                    items-center
                    justify-center
                    rounded-2xl
                    bg-slate-100
                    transition
                    group-hover:bg-violet-100
                  "
                >
                  {getFileIcon(doc.type)}
                </div>

                {/* Document Details */}

                <div className="min-w-0 flex-1">

                  <h3 className="truncate text-lg font-semibold text-slate-900">
                    {doc.name}
                  </h3>

                  <p className="mt-1 text-sm text-slate-500">
                    AI searchable document
                  </p>

                  <div className="mt-3 flex flex-wrap items-center gap-3">

                    <span className="rounded-full bg-slate-100 px-3 py-1 text-xs font-semibold text-slate-600">
                      {doc.type}
                    </span>

                    <span className="text-slate-300">
                      •
                    </span>

                    <span className="text-sm text-slate-500">
                      {doc.size}
                    </span>

                  </div>

                </div>

              </div>

              {/* Right */}

              <div className="ml-8 flex items-center gap-6">
                              {/* Status */}

                <div className="flex flex-col items-end gap-3">

                  <span
                    className={`rounded-full px-4 py-2 text-xs font-semibold ${getStatusColor(
                      doc.status,
                    )}`}
                  >
                    {doc.status}
                  </span>

                  <div className="flex items-center gap-2 text-sm text-slate-500">
                    <Clock3 size={15} />
                    {doc.uploaded}
                  </div>

                </div>

                {/* Actions */}

                <div className="flex items-center gap-2">

                  <button
                    className="
                      rounded-xl
                      bg-slate-100
                      p-3
                      transition
                      hover:bg-violet-100
                    "
                    title="Preview"
                  >
                    <Eye
                      size={18}
                      className="text-violet-600"
                    />
                  </button>

                  <button
                    className="
                      rounded-xl
                      bg-slate-100
                      p-3
                      transition
                      hover:bg-green-100
                    "
                    title="Ask AI"
                  >
                    <Bot
                      size={18}
                      className="text-green-600"
                    />
                  </button>

                  <button
                    className="
                      rounded-xl
                      bg-slate-100
                      p-3
                      transition
                      hover:bg-slate-200
                    "
                    title="More"
                  >
                    <MoreVertical
                      size={18}
                      className="text-slate-600"
                    />
                  </button>

                </div>

              </div>

            </div>

          ))}
                  {/* Empty State */}

        {documents.length === 0 && (
          <div className="flex flex-col items-center justify-center py-24">

            <div className="mb-6 flex h-20 w-20 items-center justify-center rounded-full bg-slate-100">

              <FileText
                size={38}
                className="text-slate-400"
              />

            </div>

            <h3 className="text-2xl font-bold text-slate-900">
              No Documents Found
            </h3>

            <p className="mt-3 max-w-md text-center text-slate-500">
              Upload PDF, DOCX, XLSX or CSV files to
              build your AI knowledge base and start
              chatting with your documents.
            </p>

            <button
              className="
                mt-8
                rounded-xl
                bg-gradient-to-r
                from-violet-600
                to-indigo-600
                px-6
                py-3
                font-semibold
                text-white
                shadow-lg
                transition-all
                hover:scale-105
              "
            >
              Upload First Document
            </button>

          </div>
        )}

      </div>

    </div>
  );
}