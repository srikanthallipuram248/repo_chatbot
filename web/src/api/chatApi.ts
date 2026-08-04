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
  ChatStreamStatus,
} from "../types/chat.types";
import { mapChatResponse } from "@/utils/chatResponseMapper";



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
  const response = await apiClient.post<Conversation>(
    "/conversations",
    payload,
  );

  return response.data;
};

export const getConversations = async (): Promise<
  Conversation[]
> => {
  const response = await apiClient.get<
    Conversation[]
  >("/conversations");

  return response.data;
};

export const getConversation = async (
  conversationId: string,
): Promise<Conversation> => {
  const response = await apiClient.get<Conversation>(
    `/conversations/${conversationId}`,
  );

  return response.data;
};

export const renameConversation = async (
  conversationId: string,
  payload: RenameConversationRequest,
): Promise<Conversation> => {
  const response = await apiClient.patch<Conversation>(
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

export const getConversationMessages = async (
  conversationId: string,
): Promise<ConversationMessage[]> => {
  const response =
    await apiClient.get<ConversationMessage[]>(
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
   STREAM CHAT
========================================================= */

function getStreamHeaders(): HeadersInit {
  const token = getAccessToken();

  const headers: HeadersInit = {
    "Content-Type": "application/json",
    Accept: "text/event-stream",
  };

  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }

  return headers;
}

function safeParse<T>(
  data: string,
): T | null {
  try {
    return JSON.parse(data) as T;
  } catch (error) {
    if (
      import.meta.env.DEV
    ) {
      console.error(
        "Failed to parse stream event:",
        error,
      );
    }

    return null;
  }
}

function processEvent(
  rawEvent: string,
  callbacks: ChatStreamCallbacks,
): boolean {
  const lines = rawEvent.split("\n");

  let eventType = "message";
  let data = "";

  for (const line of lines) {
      if (line.startsWith("event:")) {
          eventType = line.substring(6).trim();
      } else if (line.startsWith("data:")) {
          data += line.substring(5) + "\n";
      }
  }

  data = data.trim();

  switch (eventType) {
    case "status": {
      const parsed =
        safeParse<ChatStreamStatus>(
          data,
        );

      if (parsed) {
        callbacks.onStatus?.(parsed);
      }

      return false;
    }

    case "message": {
      callbacks.onMessage?.(data);
      return false;
    }

    case "token": {
      callbacks.onDelta?.(data);
      return false;
    }

    case "sources": {
      const parsed =
        safeParse<
          ChatStreamEventMap["sources"]
        >(data);

      if (parsed) {
        callbacks.onSources?.(
          parsed.sources,
        );
      }

      return false;
    }

    case "metadata": {
      const parsed =
        safeParse<ChatStreamEventMap["metadata"]>(
          data,
        );

      if (parsed) {
        callbacks.onMetadata?.(parsed);
      }

      return false;
    }

    case "ui": {
      const parsed =
        safeParse<ChatStreamEventMap["ui"]>(
          data,
        );

      if (parsed) {
        callbacks.onUI?.(parsed);
      }

      return false;
    }

    case "done":
      callbacks.onDone?.({
        status: "completed",
      });

      return true;

    case "error": {
      const streamError = new ChatApiError(
        data || "Streaming error.",
      );

      callbacks.onError?.(streamError);

      throw streamError;
    }

    default:
      return false;
  }
}

export const streamMessage = async (
  payload: ChatRequest,
  callbacks: ChatStreamCallbacks,
  signal?: AbortSignal,
): Promise<void> => {
  const response = await fetch(
    `${API_BASE_URL}/chat/stream`,
    {
      method: "POST",
      headers: getStreamHeaders(),
      body: JSON.stringify(payload),
      signal,
    },
  );

  if (!response.ok) {
    throw new ChatApiError(
      "Unable to start chat stream.",
      response.status,
    );
  }

  if (!response.body) {
    throw new ChatApiError(
      "Stream not available.",
    );
  }

  const reader = response.body.getReader();

  const decoder = new TextDecoder();

  let buffer = "";
  let completed = false;

  try {
    while (true) {

      const result = await reader.read();

      const { done, value } = result;

      if (done) {
          break;
      }

      buffer += decoder.decode(value, { stream: true });

      const events = buffer.split("\n\n");
      buffer = events.pop() ?? "";

      for (const event of events) {
          const isDone = processEvent(event, callbacks);

          if (isDone) {
              completed = true;
              return;
          }
      }
  }

    buffer += decoder.decode();

    if (buffer.trim()) {
      const events = buffer.split("\n\n");

      for (const event of events) {
        if (!event.trim()) {
          continue;
        }

        const isDone = processEvent(
            event,
            callbacks,
        );

        if (isDone) {
            completed = true;
            return;
        }
      }
    }
  } catch (error) {
      if (
          error instanceof DOMException &&
          error.name === "AbortError"
      ) {
          throw error;
      }

      // Ignore browser chunked encoding errors
      // if the stream already completed.
      if (completed) {
          console.warn(
              "Ignoring browser stream termination:",
              error,
          );

          return;
      }

      console.error(
          "Streaming failed:",
          error,
      );

      if (!(error instanceof ChatApiError)) {
          callbacks.onError?.(
              error instanceof Error
                  ? error
                  : new Error(
                        "Unknown streaming error.",
                    ),
          );
      }

      throw error;
  } finally {
      try {
          reader.releaseLock();
      } catch {
          // Ignore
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