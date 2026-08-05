import { useState } from "react";

import type { ChatSource } from "@/types/chat.types";

import SourceCard from "../SourceCard";
import DocumentPreviewModal from "../DocumentPreviewModal";

interface Props {
  sources: ChatSource[];
}

export default function SourceSection({
  sources,
}: Props) {
  const [selectedSource, setSelectedSource] =
    useState<ChatSource | null>(null);

  if (sources.length === 0) {
    return null;
  }

  return (
    <>
      <div>
        <div className="mb-6">
          <h3 className="flex items-center gap-2 text-lg font-semibold text-slate-900">
            <span>📚</span>
            Supporting Sources
          </h3>

          <p className="mt-1 text-sm text-slate-500">
            {sources.length} reference
            {sources.length > 1 ? "s" : ""} used to generate this response
          </p>
        </div>

        <div className="space-y-3">
          {sources.map((source, index) => (
            <SourceCard
              key={
                source.document_id ??
                source.chunk_id ??
                source.url ??
                source.title ??
                `${source.type}-${index}`
              }
              source={source}
              onPreview={
                source.document_id
                  ? setSelectedSource
                  : undefined
              }
            />
          ))}
        </div>
      </div>

      <DocumentPreviewModal
        open={selectedSource !== null}
        source={selectedSource}
        onClose={() => setSelectedSource(null)}
      />
    </>
  );
}