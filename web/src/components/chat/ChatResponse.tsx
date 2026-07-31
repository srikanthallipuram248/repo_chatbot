import type { ChatMessage } from "@/types/chat.types";

import RepositoryAnalysisCard from "./RepositoryAnalysisCard";
import ResponseFooter from "./ResponseFooter";
import ResponseHeader from "./ResponseHeader";
import SectionRenderer from "./SectionRenderer";
import SourceCard from "./SourceCard";

interface ChatResponseProps {
  message: ChatMessage;

  onSearchMore?: (
    question: string
  ) => void;

  onLike?: (
    message: ChatMessage
  ) => void;

  onDislike?: (
    message: ChatMessage
  ) => void;
}

export default function ChatResponse({
  message,
  onSearchMore,
  onLike,
  onDislike,
}: ChatResponseProps) {
  /* =========================================================
     REPOSITORY ANALYSIS MESSAGE
  ========================================================= */

  if (
    message.messageType === "repository" &&
    message.repository
  ) {
    return (
      <div className="mx-auto w-full max-w-4xl">
        <RepositoryAnalysisCard
          repositoryName={message.repository.repositoryName}
          sourceType={message.repository.sourceType}
          status={message.repository.status}
          progress={message.repository.progress}
          message={message.repository.message}
        />
      </div>
    );
  }

  /* =========================================================
     NORMAL CHAT RESPONSE
  ========================================================= */

  const sourceCount = message.sources.length;

  return (
    <div className="mx-auto w-full max-w-4xl">
      <div
        className="
          overflow-hidden
          rounded-[28px]
          border
          border-slate-200
          bg-white
          shadow-lg
          shadow-slate-200/40
          transition-all
        "
      >
        {/* =====================================================
            HEADER
        ===================================================== */}

        <div className="border-b border-slate-100 px-8 py-6">
          <ResponseHeader message={message} />
        </div>

        {/* =====================================================
            RESPONSE
        ===================================================== */}

        <div className="px-8 py-8">
          <SectionRenderer message={message} />
        </div>

        {/* =====================================================
            SOURCES
        ===================================================== */}

        {sourceCount > 0 && (
          <>
            <div className="mx-8 border-t border-slate-200" />

            <div className="px-8 py-7">
              <div className="mb-6 flex items-start justify-between">
                <div>
                  <h3 className="flex items-center gap-2 text-lg font-semibold text-slate-900">
                    <span className="text-xl">📚</span>
                    Supporting Documents
                  </h3>

                  <p className="mt-1 text-sm text-slate-500">
                    {sourceCount} reference
                    {sourceCount > 1 ? "s" : ""} used to generate this response
                  </p>
                </div>
              </div>

              <div className="space-y-3">
                {message.sources.map((source, index) => (
                  <SourceCard
                    key={
                      source.document_id ??
                      source.chunk_id ??
                      source.url ??
                      source.title ??
                      `${source.type}-${index}`
                    }
                    source={source}
                  />
                ))}
              </div>
            </div>
          </>
        )}

        {/* =====================================================
            FOOTER
        ===================================================== */}

        <div className="border-t border-slate-100 px-8 py-5">
          <ResponseFooter
            message={message}
            onSearchMore={onSearchMore}
            onLike={onLike}
            onDislike={onDislike}
          />
        </div>
      </div>
    </div>
  );
}