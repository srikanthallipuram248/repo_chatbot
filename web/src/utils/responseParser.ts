import type {
  ChatMessage,
  ChatResponse,
  ChatMetric,
  ChatVisualization,
  ChatAction,
} from "@/types/chat.types";

/* =========================================================
   Build Metrics
========================================================= */

function buildMetrics(
  response: ChatResponse,
): ChatMetric[] {
  return response.metrics ?? [];
}

/* =========================================================
   Build Visualization
========================================================= */

function buildVisualization(
  response: ChatResponse,
): ChatVisualization | undefined {
  return response.visualization;
}

/* =========================================================
   Build Actions
========================================================= */

function buildActions(
  response: ChatResponse,
): ChatAction[] {
  return response.uiActions ?? [];
}

/* =========================================================
   Build Summary
========================================================= */

function buildSummary(
  response: ChatResponse,
): string | undefined {
  return response.summary;
}

/* =========================================================
   Parse Chat Response
========================================================= */

export function parseChatResponse(
  response: ChatResponse,
): Partial<ChatMessage> {

  return {

    content: response.answer,

    response_type:
      response.response_type,

    sources:
      response.sources ?? [],

    documents_found:
      response.documents_found,

    actions:
      response.actions ?? [],

    message_metadata:
      response.message_metadata,

    summary:
      buildSummary(response),

    metrics:
      buildMetrics(response),

    insights:
      response.insights ?? [],

    visualization:
      buildVisualization(response),

    suggestedQuestions:
      response.suggestedQuestions ?? [],

    uiActions:
      buildActions(response),

  };
}