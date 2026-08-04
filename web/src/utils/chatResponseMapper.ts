import type {
  ChatMessage,
  ChatResponse,
} from "@/types/chat.types";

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
      response.response_type ?? "default",

    documents_found:
      response.documents_found ?? false,

    actions:
      response.actions ?? [],

    /* =====================================================
       Sources
    ===================================================== */

    sources:
      response.sources ?? [],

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
      response.suggestedQuestions ?? [],

    /* =====================================================
       Action Buttons
    ===================================================== */

    uiActions:
      response.uiActions ?? [],
  };
}