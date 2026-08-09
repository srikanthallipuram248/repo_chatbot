import apiClient, { getAccessToken } from "./apiClient";

import type {
  ChatRequest,
  ChatResponse,
  Conversation,
  ConversationMessage,
  CreateConversationRequest,
  RenameConversationRequest,
  ChatStreamCallbacks,
  ChatStreamEventMap,
} from "../types/chat.types";

import {
  mapChatResponse,
  normalizeSources,
} from "@/utils/chatResponseMapper";

/* =========================================================
   API CONFIGURATION
========================================================= */

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ??
  "http://localhost:8000/api/v1";

/* =========================================================
   API ERROR
========================================================= */

export class ChatApiError extends Error {
  status?: number;

  constructor(
    message: string,
    status?: number,
  ) {
    super(message);

    this.name = "ChatApiError";
    this.status = status;
  }
}

/* =========================================================
   CONVERSATIONS
========================================================= */

export const createConversation = async (
  payload: CreateConversationRequest = {},
): Promise<Conversation> => {
  const response =
    await apiClient.post<Conversation>(
      "/conversations",
      payload,
    );

  return response.data;
};

export const getConversations =
  async (): Promise<Conversation[]> => {
    const response =
      await apiClient.get<Conversation[]>(
        "/conversations",
      );

    return response.data;
  };

export const getConversation = async (
  conversationId: string,
): Promise<Conversation> => {
  const response =
    await apiClient.get<Conversation>(
      `/conversations/${conversationId}`,
    );

  return response.data;
};

export const renameConversation = async (
  conversationId: string,
  payload: RenameConversationRequest,
): Promise<Conversation> => {
  const response =
    await apiClient.patch<Conversation>(
      `/conversations/${conversationId}`,
      payload,
    );

  return response.data;
};

export const deleteConversation = async (
  conversationId: string,
): Promise<void> => {
  await apiClient.delete(
    `/conversations/${conversationId}`,
  );
};

/* =========================================================
   MESSAGES
========================================================= */

export const getConversationMessages =
  async (
    conversationId: string,
  ): Promise<ConversationMessage[]> => {
    const response =
      await apiClient.get<
        ConversationMessage[]
      >(
        `/conversations/${conversationId}/messages`,
      );

    return response.data;
  };

/* =========================================================
   NORMAL CHAT
========================================================= */

export const sendMessage = async (
  payload: ChatRequest,
): Promise<ChatResponse> => {
  const response =
    await apiClient.post<ChatResponse>(
      "/chat",
      payload,
    );

  return {
    ...response.data,
    ...mapChatResponse(
      response.data,
    ),
  };
};

/* =========================================================
   STREAM CHAT HEADERS
========================================================= */

function getStreamHeaders(): HeadersInit {
  const token = getAccessToken();

  const headers: HeadersInit = {
    "Content-Type": "application/json",
    Accept: "text/event-stream",
  };

  if (token) {
    headers["Authorization"] =
      `Bearer ${token}`;
  }

  return headers;
}

/* =========================================================
   SAFE JSON PARSER
========================================================= */

function safeParse<T>(
  data: string,
): T | null {
  try {
    return JSON.parse(data) as T;
  } catch (error) {
    if (import.meta.env.DEV) {
      console.error(
        "Failed to parse stream event:",
        error,
        data,
      );
    }

    return null;
  }
}

/* =========================================================
   STREAM SOURCE NORMALIZATION
========================================================= */

/**
 * Normalizes sources from the streaming endpoint
 * using the SAME normalization logic as normal /chat.
 *
 * This guarantees:
 *
 * /chat
 *     ↓
 * mapChatResponse()
 *     ↓
 * normalizeSources()
 *
 * /chat/stream
 *     ↓
 * sources event
 *     ↓
 * normalizeSources()
 *
 * Both paths produce the same source structure.
 */
function normalizeStreamSources(
  sources: unknown,
): ChatStreamEventMap["sources"]["sources"] {
  const normalized =
    normalizeSources(sources);

  return normalized as ChatStreamEventMap["sources"]["sources"];
}

/* =========================================================
   SSE EVENT PROCESSOR
========================================================= */

function processEvent(
  rawEvent: string,
  callbacks: ChatStreamCallbacks,
): boolean {
  const lines =
    rawEvent.split("\n");

  let eventType = "message";

  let data = "";

  for (const line of lines) {
    if (line.startsWith("event:")) {
      eventType =
        line.substring(6).trim();

      continue;
    }

    if (line.startsWith("data:")) {
      data +=
        line.substring(5) +
        "\n";
    }
  }

  data = data.trim();

  if (!eventType) {
    eventType = "message";
  }

  switch (eventType) {
    /* =====================================================
       STATUS
    ===================================================== */

    case "status": {
      const parsed =
        safeParse<
          ChatStreamEventMap["status"]
        >(data);

      if (parsed) {
        callbacks.onStatus?.(
          parsed,
        );
      }

      return false;
    }

    /* =====================================================
       MESSAGE
    ===================================================== */

    case "message": {
      callbacks.onMessage?.(
        data,
      );

      return false;
    }

    /* =====================================================
       TOKEN / DELTA
    ===================================================== */

    case "token": {
      callbacks.onDelta?.(
        data,
      );

      return false;
    }

    /* =====================================================
       SOURCES
    ===================================================== */

    case "sources": {
      const parsed =
        safeParse<
          ChatStreamEventMap["sources"]
        >(data);

      if (!parsed) {
        return false;
      }

      const normalizedSources =
        normalizeStreamSources(
          parsed.sources,
        );

      callbacks.onSources?.(
        normalizedSources,
      );

      return false;
    }

    /* =====================================================
       METADATA
    ===================================================== */

    case "metadata": {
      const parsed =
        safeParse<
          ChatStreamEventMap["metadata"]
        >(data);

      if (parsed) {
        callbacks.onMetadata?.(
          parsed,
        );
      }

      return false;
    }

    /* =====================================================
       UI
    ===================================================== */

    case "ui": {
      const parsed =
        safeParse<
          ChatStreamEventMap["ui"]
        >(data);

      if (parsed) {
        callbacks.onUI?.(
          parsed,
        );
      }

      return false;
    }

    /* =====================================================
       DONE
    ===================================================== */

    case "done": {
      callbacks.onDone?.({
        status: "completed",
      });

      return true;
    }

    /* =====================================================
       ERROR
    ===================================================== */

    case "error": {
      let message =
        data ||
        "Streaming error.";

      /*
       * Some backend implementations may
       * send JSON inside the error event.
       */

      const parsed =
        safeParse<{
          message?: string;
          detail?: string;
          error?: string;
        }>(data);

      if (parsed) {
        message =
          parsed.message ??
          parsed.detail ??
          parsed.error ??
          message;
      }

      const streamError =
        new ChatApiError(
          message,
        );

      callbacks.onError?.(
        streamError,
      );

      throw streamError;
    }

    /* =====================================================
       UNKNOWN EVENT
    ===================================================== */

    default: {
      if (import.meta.env.DEV) {
        console.debug(
          "Unknown SSE event:",
          eventType,
          data,
        );
      }

      return false;
    }
  }
}

/* =========================================================
   STREAM CHAT
========================================================= */

export const streamMessage = async (
  payload: ChatRequest,
  callbacks: ChatStreamCallbacks,
  signal?: AbortSignal,
): Promise<void> => {
  const response =
    await fetch(
      `${API_BASE_URL}/chat/stream`,
      {
        method: "POST",
        headers:
          getStreamHeaders(),
        body: JSON.stringify(
          payload,
        ),
        signal,
      },
    );

  /* =======================================================
     HTTP ERROR
  ======================================================= */

  if (!response.ok) {
    let errorMessage =
      "Unable to start chat stream.";

    try {
      const errorData =
        await response.json();

      errorMessage =
        errorData?.message ??
        errorData?.detail ??
        errorMessage;
    } catch {
      // Ignore JSON parsing failure.
    }

    const error =
      new ChatApiError(
        errorMessage,
        response.status,
      );

    callbacks.onError?.(
      error,
    );

    throw error;
  }

  /* =======================================================
     STREAM CHECK
  ======================================================= */

  if (!response.body) {
    const error =
      new ChatApiError(
        "Stream not available.",
      );

    callbacks.onError?.(
      error,
    );

    throw error;
  }

  /* =======================================================
     STREAM READER
  ======================================================= */

  const reader =
    response.body.getReader();

  const decoder =
    new TextDecoder();

  let buffer = "";

  let completed = false;

  try {
    while (true) {
      const result =
        await reader.read();

      const {
        done,
        value,
      } = result;

      /* ===================================================
         STREAM FINISHED
      =================================================== */

      if (done) {
        break;
      }

      /* ===================================================
         DECODE CHUNK
      =================================================== */

      buffer +=
        decoder.decode(
          value,
          {
            stream: true,
          },
        );

      /* ===================================================
         SSE EVENT SPLIT
      =================================================== */

      const events =
        buffer.split(
          "\n\n",
        );

      /*
       * Keep the incomplete event
       * for the next network chunk.
       */

      buffer =
        events.pop() ?? "";

      /* ===================================================
         PROCESS EVENTS
      =================================================== */

      for (
        const event of events
      ) {
        if (!event.trim()) {
          continue;
        }

        const isDone =
          processEvent(
            event,
            callbacks,
          );

        if (isDone) {
          completed = true;

          return;
        }
      }
    }

    /* =====================================================
       FLUSH DECODER
    ===================================================== */

    buffer +=
      decoder.decode();

    /* =====================================================
       PROCESS REMAINING EVENT
    ===================================================== */

    if (buffer.trim()) {
      const events =
        buffer.split(
          "\n\n",
        );

      for (
        const event of events
      ) {
        if (!event.trim()) {
          continue;
        }

        const isDone =
          processEvent(
            event,
            callbacks,
          );

        if (isDone) {
          completed = true;

          return;
        }
      }
    }

    /*
     * If backend closed the connection
     * without sending `done`, don't
     * manufacture a completed event.
     */
  } catch (error) {
    /* =====================================================
       ABORT
    ===================================================== */

    if (
      error instanceof
        DOMException &&
      error.name ===
        "AbortError"
    ) {
      throw error;
    }

    /* =====================================================
       COMPLETED STREAM TERMINATION
    ===================================================== */

    if (completed) {
      if (import.meta.env.DEV) {
        console.warn(
          "Ignoring browser stream termination:",
          error,
        );
      }

      return;
    }

    /* =====================================================
       STREAM FAILURE
    ===================================================== */

    if (import.meta.env.DEV) {
      console.error(
        "Streaming failed:",
        error,
      );
    }

    if (
      error instanceof
      ChatApiError
    ) {
      /*
       * processEvent("error")
       * already called onError().
       */
      throw error;
    }

    const streamError =
      error instanceof Error
        ? error
        : new Error(
            "Unknown streaming error.",
          );

    callbacks.onError?.(
      streamError,
    );

    throw streamError;
  } finally {
    /* =====================================================
       RELEASE READER
    ===================================================== */

    try {
      reader.releaseLock();
    } catch {
      // Ignore reader cleanup errors.
    }
  }
};

/* =========================================================
   EXPORT
========================================================= */

export const chatApi = {
  createConversation,
  getConversations,
  getConversation,
  renameConversation,
  deleteConversation,
  getConversationMessages,
  sendMessage,
  streamMessage,
};

export default chatApi;