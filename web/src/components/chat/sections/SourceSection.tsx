import type { ChatSource } from "@/types/chat.types";

import SourceCard from "../SourceCard";

interface Props {
  sources: ChatSource[];
}

export default function SourceSection({
  sources,
}: Props) {
  if (!sources.length) {
    return null;
  }

  return (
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
          />
        ))}
      </div>
    </div>
  );
}