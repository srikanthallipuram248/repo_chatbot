import {
  Bot,
  FileText,
  Globe,
} from "lucide-react";

import type { ChatMessage } from "@/types/chat.types";

interface ResponseHeaderProps {
  message: ChatMessage;
}

export default function ResponseHeader({
  message,
}: ResponseHeaderProps) {
  const responseType =
    message.response_type ?? "general";

  const documentCount =
    message.sources?.length ?? 0;

  const usingDocuments =
    documentCount > 0;

  return (
    <div className="flex items-center justify-between">
      {/* Left */}

      <div className="flex items-center gap-3">
        <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-violet-100 text-violet-600">
          <Bot size={18} />
        </div>

        <div>
          <h2 className="text-sm font-semibold text-slate-900">
            AI Assistant
          </h2>

          <p className="text-xs text-slate-500">
            {formatResponseType(responseType)}
          </p>
        </div>
      </div>

      {/* Right */}

      <div className="flex items-center gap-2 rounded-full border border-slate-200 bg-slate-50 px-3 py-1 text-xs text-slate-600">
        {usingDocuments ? (
          <>
            <FileText size={14} />
            {documentCount} Document
            {documentCount > 1 ? "s" : ""}
          </>
        ) : (
          <>
            <Globe size={14} />
            General Knowledge
          </>
        )}
      </div>
    </div>
  );
}

function formatResponseType(value: string) {
  switch (value) {
    case "document":
      return "Document Answer";

    case "web":
      return "Web Search";

    case "hybrid":
      return "Hybrid Search";

    case "general":
      return "General AI";

    default:
      return "AI Response";
  }
}