import { useState } from "react";

import type { ChatSource } from "@/types/chat.types";

import SourceCard from "../SourceCard";
import DocumentPreviewModal from "../DocumentPreviewModal";

interface Props {
  sources: ChatSource[];

  onPreview?: (source: ChatSource) => void;
}

export default function SourceSection({
  sources,
  onPreview,
}: Props) {
  const [selectedSource, setSelectedSource] =
    useState<ChatSource | null>(null);

  if (!sources || sources.length === 0) {
    return null;
  }

  const handlePreview = (source: ChatSource) => {
    setSelectedSource(source);
    onPreview?.(source);
  };

  const getSourceKey = (
    source: ChatSource,
    index: number,
  ): string => {
    /*
     * Chunk-level identity is preferred.
     *
     * A document can contain many chunks, so using only
     * document_id can produce duplicate React keys.
     */
    if (
      source.document_id !== undefined &&
      source.document_id !== null &&
      source.chunk_id !== undefined &&
      source.chunk_id !== null
    ) {
      return `document-${source.document_id}-chunk-${source.chunk_id}`;
    }

    if (
      source.repository_id !== undefined &&
      source.repository_id !== null &&
      source.chunk_id !== undefined &&
      source.chunk_id !== null
    ) {
      return `repository-${source.repository_id}-chunk-${source.chunk_id}`;
    }

    if (
      source.drive_file_id !== undefined &&
      source.drive_file_id !== null
    ) {
      return `drive-${source.drive_file_id}-${source.chunk_id ?? index}`;
    }

    if (source.url) {
      return `web-${source.url}`;
    }

    if (source.file_id !== undefined && source.file_id !== null) {
      return `file-${source.file_id}-${source.chunk_id ?? index}`;
    }

    if (source.document_id !== undefined && source.document_id !== null) {
      return `document-${source.document_id}-${index}`;
    }

    if (source.chunk_id !== undefined && source.chunk_id !== null) {
      return `chunk-${source.chunk_id}-${index}`;
    }

    return `source-${source.type ?? "unknown"}-${index}`;
  };

  return (
    <>
      <section className="mt-6">
        {/* -------------------------------------------------- */}
        {/* Header */}
        {/* -------------------------------------------------- */}

        <div className="mb-4 flex items-start gap-3">
          <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-slate-100 text-lg">
            📚
          </div>

          <div>
            <h3 className="text-sm font-semibold text-slate-800">
              Supporting Sources
            </h3>

            <p className="mt-1 text-sm text-slate-500">
              {sources.length} reference
              {sources.length > 1 ? "s" : ""} used to generate
              this response
            </p>
          </div>
        </div>

        {/* -------------------------------------------------- */}
        {/* Sources */}
        {/* -------------------------------------------------- */}

        <div className="space-y-3">
          {sources.map((source, index) => (
            <SourceCard
              key={getSourceKey(source, index)}
              source={source}
              onPreview={
                source.document_id ||
                source.drive_file_id ||
                source.file_id
                  ? handlePreview
                  : undefined
              }
            />
          ))}
        </div>
      </section>

      {/* ---------------------------------------------------- */}
      {/* Document / File Preview */}
      {/* ---------------------------------------------------- */}

      <DocumentPreviewModal
        open={selectedSource !== null}
        source={selectedSource}
        onClose={() => setSelectedSource(null)}
      />
    </>
  );
}