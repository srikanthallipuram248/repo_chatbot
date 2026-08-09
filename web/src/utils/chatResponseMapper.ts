import type {
  ChatMessage,
  ChatResponse,
  ChatSource,
} from "@/types/chat.types";

/* =========================================================
   SOURCE TYPE
========================================================= */

const SOURCE_TYPES = [
  "document",
  "repository",
  "sql",
  "drive",
  "image",
  "web",
] as const;

type SourceType = (typeof SOURCE_TYPES)[number];

/* =========================================================
   TYPE GUARD
========================================================= */

function isSourceType(
  value: unknown,
): value is SourceType {
  return (
    typeof value === "string" &&
    SOURCE_TYPES.includes(
      value as SourceType,
    )
  );
}

/* =========================================================
   SOURCE TYPE NORMALIZATION
========================================================= */

/**
 * Normalize the backend source type without
 * using source-name or URL-specific rules.
 *
 * Priority:
 *
 * 1. Explicit `type`
 * 2. `knowledge_type`
 * 3. document fallback
 *
 * No GitHub / Tavily / YouTube / domain checks.
 */
function normalizeSourceType(
  source: Record<string, unknown>,
): SourceType {
  const type = source.type;

  if (isSourceType(type)) {
    return type;
  }

  const knowledgeType =
    source.knowledge_type;

  if (isSourceType(knowledgeType)) {
    return knowledgeType;
  }

  return "document";
}

/* =========================================================
   SOURCE NORMALIZATION
========================================================= */

function normalizeSource(
  source: unknown,
): ChatSource | null {
  if (
    !source ||
    typeof source !== "object"
  ) {
    return null;
  }

  const item =
    source as Record<string, unknown>;

  const type =
    normalizeSourceType(item);

  const normalized: ChatSource = {
    ...item,

    type,

    title:
      typeof item.title === "string"
        ? item.title
        : undefined,

    filename:
      typeof item.filename === "string"
        ? item.filename
        : undefined,

    url:
      typeof item.url === "string" &&
      item.url.trim().length > 0
        ? item.url
        : undefined,

    score:
      typeof item.score === "number"
        ? item.score
        : undefined,

    page:
      typeof item.page === "number"
        ? item.page
        : typeof item.page_number ===
            "number"
          ? item.page_number
          : undefined,

    page_number:
      typeof item.page_number === "number"
        ? item.page_number
        : typeof item.page === "number"
          ? item.page
          : undefined,

    document_id:
      item.document_id !== undefined &&
      item.document_id !== null
        ? String(item.document_id)
        : undefined,

    chunk_id:
      item.chunk_id !== undefined &&
      item.chunk_id !== null
        ? String(item.chunk_id)
        : undefined,

    repository_id:
      item.repository_id !== undefined &&
      item.repository_id !== null
        ? String(item.repository_id)
        : undefined,
  };

  return normalized;
}

/* =========================================================
   SOURCES
========================================================= */

export function normalizeSources(
  sources: unknown,
): ChatSource[] {
  if (!Array.isArray(sources)) {
    return [];
  }

  return sources
    .map(normalizeSource)
    .filter(
      (
        source,
      ): source is ChatSource =>
        source !== null,
    );
}

/* =========================================================
   CHAT RESPONSE MAPPER
========================================================= */

export function mapChatResponse(
  response: ChatResponse,
): Partial<ChatMessage> {
  return {
    /* =====================================================
       Core Response
    ===================================================== */

    content:
      response.answer ?? "",

    response_type:
      response.response_type ??
      "default",

    documents_found:
      response.documents_found ??
      false,

    actions:
      response.actions ?? [],

    /* =====================================================
       Sources
    ===================================================== */

    sources:
      normalizeSources(
        response.sources,
      ),

    /* =====================================================
       Metadata
    ===================================================== */

    message_metadata:
      response.message_metadata,

    /* =====================================================
       AI Summary
    ===================================================== */

    summary:
      response.summary,

    /* =====================================================
       Metrics
    ===================================================== */

    metrics:
      response.metrics ?? [],

    /* =====================================================
       Insights
    ===================================================== */

    insights:
      response.insights ?? [],

    /* =====================================================
       Visualization
    ===================================================== */

    visualization:
      response.visualization,

    /* =====================================================
       Suggested Questions
    ===================================================== */

    suggestedQuestions:
      response.suggestedQuestions ??
      [],

    /* =====================================================
       Action Buttons
    ===================================================== */

    uiActions:
      response.uiActions ?? [],
  };
}