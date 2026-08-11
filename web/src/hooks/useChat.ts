import { useCallback, useEffect, useRef, useState } from "react";

import { useAppDispatch } from "@/redux/hooks";
import { loadAIUsage } from "@/redux/ai_mode";

import { ChatApiError, chatApi } from "../api/chatApi";
import repositoryApi from "../api/repositoryApi";

import documentApi, { DocumentApiError } from "../api/documentApi";

import { detectRepository } from "./repositoryDetector";
import { useSpeech } from "@/hooks/useSpeech";

import type { RepositoryDashboardResponse } from "@/api/repositoryApi";

import type {
  ChatMessage,
  ChatMessageStatus,
  Conversation,
  ChatSource,
  ChatStreamStatus,
} from "../types/chat.types";

import {
  createChatAttachment,
  getReadyDocumentIds,
  hasUploadingAttachments,
} from "../types/chatAttachment.types";

import type { ChatAttachment } from "../types/chatAttachment.types";

/* =========================================================
   HELPERS
========================================================= */

const createLocalMessageId = (): string => {
  if (
    typeof crypto !== "undefined" &&
    typeof crypto.randomUUID === "function"
  ) {
    return crypto.randomUUID();
  }

  return ["message", Date.now(), Math.random().toString(36).slice(2)].join("-");
};

const createMessage = (
  role: ChatMessage["role"],
  content: string,
  status: ChatMessage["status"],
  attachments?: ChatAttachment[],
): ChatMessage => ({
  id: createLocalMessageId(),

  role,

  content,

  status,

  createdAt: new Date().toISOString(),

  sources: [],

  attachments:
    attachments && attachments.length > 0
      ? attachments.map((attachment) => ({
          ...attachment,
        }))
      : undefined,
});

const createRepositoryMessage = (repository: {
  repositoryId: string;

  repositoryName: string;

  repositoryUrl: string;

  sourceType: "github" | "gitlab" | "bitbucket" | "azure";

  status:
    | "queued"
    | "cloning"
    | "indexing"
    | "embedding"
    | "completed"
    | "failed";

  progress: number;

  message?: string;

  dashboard?: RepositoryDashboardResponse;
}): ChatMessage => ({
  id: createLocalMessageId(),

  role: "assistant",

  content: "",

  status: "completed" as ChatMessageStatus,

  createdAt: new Date().toISOString(),

  sources: [],

  messageType: "repository",

  repository,
});

const getErrorMessage = (error: unknown): string => {
  if (error instanceof ChatApiError || error instanceof DocumentApiError) {
    return error.message;
  }

  if (error instanceof Error && error.message) {
    return error.message;
  }

  return "Something went wrong while processing your request.";
};

const extractDocumentIdsFromMessages = (messages: ChatMessage[]): number[] => {
  const ids = new Set<number>();

  for (const message of messages) {
    const metadata = message.message_metadata as
      | Record<string, unknown>
      | undefined;

    const candidates: unknown[] = [metadata?.document_ids, metadata?.documents];

    for (const candidate of candidates) {
      if (Array.isArray(candidate)) {
        for (const value of candidate) {
          const id =
            typeof value === "number"
              ? value
              : typeof value === "string" && /^\d+$/.test(value)
                ? Number(value)
                : typeof value === "object" &&
                    value !== null &&
                    "document_id" in value
                  ? Number((value as { document_id?: unknown }).document_id)
                  : NaN;

          if (Number.isInteger(id) && id > 0) {
            ids.add(id);
          }
        }
      }
    }

    for (const source of message.sources ?? []) {
      const value = source.document_id;
      const id =
        typeof value === "number"
          ? value
          : typeof value === "string" && /^\d+$/.test(value)
            ? Number(value)
            : NaN;

      if (Number.isInteger(id) && id > 0) {
        ids.add(id);
      }
    }
  }

  return Array.from(ids);
};

const createOptimisticSessionTitle = (question: string): string => {
  const stopWords = new Set([
    "a",
    "an",
    "the",
    "please",
    "can",
    "could",
    "would",
    "you",
    "me",
    "my",
    "i",
    "want",
    "need",
    "give",
    "tell",
    "show",
    "explain",
    "what",
    "why",
    "when",
    "where",
    "who",
    "how",
    "is",
    "are",
    "was",
    "were",
    "do",
    "does",
    "did",
    "about",
    "to",
  ]);

  const words = question.trim().replace(/\s+/g, " ").split(" ");

  const meaningfulWords = words.filter(
    (word) =>
      !stopWords.has(word.toLowerCase().replace(/[.,!?;:'"()[\]{}]/g, "")),
  );

  const titleWords = (
    meaningfulWords.length > 0 ? meaningfulWords : words
  ).slice(0, 6);

  const title = titleWords
    .join(" ")
    .replace(/^[ .,!?:;-]+|[ .,!?:;-]+$/g, "")
    .replace(/\b\w/g, (char) => char.toUpperCase());

  if (!title) {
    return "New Chat";
  }

  if (title.length > 60) {
    return `${title.slice(0, 57)}...`;
  }

  return title;
};

/* =========================================================
   useChat Hook
========================================================= */

export const useChat = () => {
  /* =======================================================
   STATE
======================================================= */

  const [sessions, setSessions] = useState<Conversation[]>([]);

  const [activeSessionId, setActiveSessionId] = useState<string | null>(null);

  const [messages, setMessages] = useState<ChatMessage[]>([]);

  const [selectedRepositoryDashboard, setSelectedRepositoryDashboard] =
    useState<RepositoryDashboardResponse | null>(null);

  /*
   * Repository currently selected for follow-up chat questions.
   *
   * IMPORTANT:
   * Do not derive this only from previous chat messages. A repository
   * selected from the repository dashboard must remain the source of
   * truth for the next question.
   */
  const [selectedRepositoryId, setSelectedRepositoryId] = useState<
    string | null
  >(null);

  const selectedRepositoryIdRef = useRef<string | null>(null);

  const [attachments, setAttachments] = useState<ChatAttachment[]>([]);

  /*
   * Active document scope for the current conversation.
   *
   * Attachments are UI state and are cleared after a successful send.
   * Document scope must survive that cleanup so follow-up questions such
   * as "What are the key findings?" continue to use the same document.
   */
  const [activeDocumentIds, setActiveDocumentIds] = useState<number[]>([]);
  const activeDocumentIdsRef = useRef<number[]>([]);

  const [streamStatus, setStreamStatus] = useState<ChatStreamStatus | null>(
    null,
  );

  const [isLoadingSessions, setIsLoadingSessions] = useState(false);

  const [isLoadingMessages, setIsLoadingMessages] = useState(false);

  const [isSending, setIsSending] = useState(false);

  const [error, setError] = useState<string | null>(null);

  const [webSearchEnabled, setWebSearchEnabled] = useState(false);

  const dispatch = useAppDispatch();

  const { speak, stop } = useSpeech();

  /* =======================================================
   REFS
======================================================= */

  const abortControllerRef = useRef<AbortController | null>(null);

  const activeSessionIdRef = useRef<string | null>(null);

  const repositoryPollingRef = useRef<
    Map<string, ReturnType<typeof setInterval>>
  >(new Map());

  /* =======================================================
   DASHBOARD
======================================================= */

  const openRepositoryDashboard = useCallback(
    (dashboard: RepositoryDashboardResponse) => {
      setSelectedRepositoryDashboard(dashboard);

      const repositoryId = dashboard.repository?.id;

      if (!repositoryId) {
        if (import.meta.env.DEV) {
          console.warn(
            "Repository dashboard does not contain repository.id",
            dashboard,
          );
        }

        return;
      }

      selectedRepositoryIdRef.current = repositoryId;
      setSelectedRepositoryId(repositoryId);

      if (import.meta.env.DEV) {
        console.log("========== REPOSITORY SELECTED ==========");
        console.log("Repository ID:", repositoryId);
        console.log("Repository:", dashboard.repository.name);
        console.log("==========================================");
      }
    },
    [],
  );

  const closeRepositoryDashboard = useCallback(() => {
    setSelectedRepositoryDashboard(null);
  }, []);

  /* =======================================================
   UPDATE ASSISTANT MESSAGE
======================================================= */

  const updateAssistantMessage = useCallback(
    (messageId: string, updater: (message: ChatMessage) => ChatMessage) => {
      setMessages((current) =>
        current.map((message) =>
          message.id === messageId ? updater(message) : message,
        ),
      );
    },
    [],
  );

  /* =======================================================
   REPOSITORY POLLING
======================================================= */

  const startRepositoryPolling = useCallback(
    (repositoryId: string, messageId: string) => {
      const interval = setInterval(async () => {
        try {
          const status = await repositoryApi.getRepositoryStatus(repositoryId);

          const repositoryStatus = status.status.toLowerCase();

          updateAssistantMessage(messageId, (message) => ({
            ...message,

            repository: message.repository
              ? {
                  ...message.repository,

                  status:
                    repositoryStatus === "completed"
                      ? "completed"
                      : repositoryStatus === "failed"
                        ? "failed"
                        : repositoryStatus === "queued"
                          ? "queued"
                          : repositoryStatus === "indexing"
                            ? "indexing"
                            : repositoryStatus === "embedding"
                              ? "embedding"
                              : "cloning",

                  progress: status.progress,

                  message: status.currentStep,
                }
              : undefined,
          }));

          if (repositoryStatus === "completed") {
            const dashboard =
              await repositoryApi.getRepositoryDashboard(repositoryId);

            /*
             * The analyzed repository becomes the active repository for
             * follow-up questions in this chat.
             */
            // Keep repository selected for follow-up questions, but do NOT
            // open the dashboard automatically. It opens only when the
            // user explicitly clicks "View Dashboard".
            selectedRepositoryIdRef.current = repositoryId;
            setSelectedRepositoryId(repositoryId);

            updateAssistantMessage(messageId, (message) => ({
              ...message,

              repository: message.repository
                ? {
                    ...message.repository,

                    status: "completed",

                    progress: 100,

                    message: "Repository analyzed successfully.",

                    dashboard,
                  }
                : undefined,
            }));

            // setSelectedRepositoryDashboard(
            //   dashboard,
            // );

            clearInterval(interval);

            repositoryPollingRef.current.delete(repositoryId);

            // Refresh conversation history so the
            // repository card comes from the backend
            if (activeSessionIdRef.current) {
              loadSessions().catch(console.error);
            }

            return;
          }

          if (repositoryStatus === "failed") {
            clearInterval(interval);

            repositoryPollingRef.current.delete(repositoryId);
          }
        } catch (error) {
          console.error("Repository polling failed", error);

          clearInterval(interval);

          repositoryPollingRef.current.delete(repositoryId);
        }
      }, 2000);

      repositoryPollingRef.current.set(repositoryId, interval);
    },
    [updateAssistantMessage],
  );

  /* =======================================================
   KEEP ACTIVE SESSION REF UPDATED
======================================================= */

  useEffect(() => {
    activeSessionIdRef.current = activeSessionId;
  }, [activeSessionId]);

  useEffect(() => {
    selectedRepositoryIdRef.current = selectedRepositoryId;
  }, [selectedRepositoryId]);

  /* =======================================================
   LOAD SESSIONS
======================================================= */

  const loadSessions = useCallback(async (): Promise<void> => {
    setIsLoadingSessions(true);

    setError(null);

    try {
      const data = await chatApi.getConversations();

      setSessions(data);
    } catch (requestError) {
      setError(getErrorMessage(requestError));
    } finally {
      setIsLoadingSessions(false);
    }
  }, []);

  /* =======================================================
   INITIAL LOAD
======================================================= */

  useEffect(() => {
    void loadSessions();
  }, [loadSessions]);

  /* =======================================================
   NEW CHAT
======================================================= */

  const startNewChat = useCallback(() => {
    stop();

    abortControllerRef.current?.abort();

    abortControllerRef.current = null;

    activeSessionIdRef.current = null;

    setActiveSessionId(null);

    setMessages([]);

    setSelectedRepositoryDashboard(null);

    selectedRepositoryIdRef.current = null;
    setSelectedRepositoryId(null);

    setAttachments([]);

    activeDocumentIdsRef.current = [];
    setActiveDocumentIds([]);

    setStreamStatus(null);

    setIsSending(false);

    setError(null);
  }, [stop]);

  /* =======================================================
   SELECT SESSION
======================================================= */

  const selectSession = useCallback(
    async (sessionId: string): Promise<void> => {
      stop();

      if (isSending && activeSessionIdRef.current !== sessionId) {
        abortControllerRef.current?.abort();
      }

      activeSessionIdRef.current = sessionId;

      setActiveSessionId(sessionId);

      setMessages([]);

      setAttachments([]);

      setStreamStatus(null);

      setError(null);

      setIsLoadingMessages(true);

      try {
        const history = await chatApi.getConversationMessages(sessionId);

        console.log("==========");
        console.log("Session:", sessionId);
        console.log("History:", history);
        console.log("History length:", history.length);
        console.log("==========");

        const mappedMessages: ChatMessage[] = await Promise.all(
          history.map(async (message): Promise<ChatMessage> => {
            let repository: ChatMessage["repository"];

            const metadata = message.message_metadata;

            if (metadata?.repository_used && metadata.repository) {
              let dashboard: RepositoryDashboardResponse | undefined;

              try {
                dashboard = await repositoryApi.getRepositoryDashboard(
                  metadata.repository.id,
                );
              } catch {
                dashboard = undefined;
              }

              repository = {
                repositoryId: metadata.repository.id,

                repositoryName: metadata.repository.name,

                repositoryUrl: metadata.repository.url,

                sourceType: (metadata.repository.source_type ?? "github") as
                  | "github"
                  | "gitlab"
                  | "bitbucket"
                  | "azure",

                status:
                  metadata.repository.status === "completed"
                    ? "completed"
                    : metadata.repository.status === "failed"
                      ? "failed"
                      : metadata.repository.status === "indexing"
                        ? "indexing"
                        : metadata.repository.status === "embedding"
                          ? "embedding"
                          : metadata.repository.status === "queued"
                            ? "queued"
                            : "cloning",

                progress: metadata.repository.status === "completed" ? 100 : 0,

                message:
                  metadata.repository.status === "completed"
                    ? "Repository analyzed successfully."
                    : metadata.repository.status,

                dashboard,
              };
            }

            return {
              id: String(message.id),

              role: message.role,

              content: message.content,

              status: "completed",

              createdAt: message.created_at ?? new Date().toISOString(),

              sources: message.sources ?? [],

              response_type: message.response_type,

              messageType: repository ? "repository" : "text",

              repository,

              message_metadata: metadata,

              summary: message.summary,

              metrics: message.metrics,

              insights: message.insights,

              suggestedQuestions: message.suggestedQuestions,

              visualization: message.visualization,

              uiActions: message.uiActions,
            };
          }),
        );

        if (activeSessionIdRef.current !== sessionId) {
          return;
        }

        setMessages(mappedMessages);

        /*
         * Restore document scope from persisted message metadata/sources.
         * This makes document follow-up questions work after reopening a chat.
         */
        const restoredDocumentIds =
          extractDocumentIdsFromMessages(mappedMessages);

        activeDocumentIdsRef.current = restoredDocumentIds;
        setActiveDocumentIds(restoredDocumentIds);

        /* -----------------------------------------
          Restore selected repository for follow-up chat
        ----------------------------------------- */

        const latestRepositoryMessage = [...mappedMessages]
          .reverse()
          .find((message) => message.repository);

        const restoredRepositoryId =
          latestRepositoryMessage?.repository?.repositoryId ?? null;

        selectedRepositoryIdRef.current = restoredRepositoryId;
        setSelectedRepositoryId(restoredRepositoryId);

        if (import.meta.env.DEV) {
          console.log("Restored repository for chat:", restoredRepositoryId);
        }

        /* -----------------------------------------
          Restore Repository Dashboard
        ----------------------------------------- */

        // Do not automatically open the dashboard when a conversation
        // is restored. The user must click "View Dashboard".
        setSelectedRepositoryDashboard(null);

        /* -----------------------------------------
          Resume Repository Polling
        ----------------------------------------- */

        mappedMessages.forEach((message) => {
          if (
            message.repository &&
            message.repository.status !== "completed" &&
            message.repository.status !== "failed"
          ) {
            if (
              !repositoryPollingRef.current.has(message.repository.repositoryId)
            ) {
              startRepositoryPolling(
                message.repository.repositoryId,
                message.id,
              );
            }
          }
        });

        console.log("Messages after mapping:", mappedMessages);
      } catch (requestError) {
        if (activeSessionIdRef.current === sessionId) {
          setError(getErrorMessage(requestError));
        }
      } finally {
        if (activeSessionIdRef.current === sessionId) {
          setIsLoadingMessages(false);
        }
      }
    },
    [isSending, stop, startRepositoryPolling],
  );

  /* ======================================================
   ENSURE SESSION
======================================================= */

  const ensureSession = useCallback(async (): Promise<string> => {
    if (activeSessionIdRef.current) {
      return activeSessionIdRef.current;
    }

    const conversation = await chatApi.createConversation({
      title: "New Chat",
    });

    const sessionId = conversation.id;

    activeSessionIdRef.current = sessionId;

    setActiveSessionId(sessionId);

    setSessions((currentSessions) => [
      conversation,
      ...currentSessions.filter((item) => item.id !== sessionId),
    ]);

    return sessionId;
  }, []);

  /* =======================================================
    HANDLE REPOSITORY ANALYSIS
  ======================================================= */

  const handleRepositoryAnalysis = useCallback(
    async (repository: ReturnType<typeof detectRepository>): Promise<void> => {
      try {
        setError(null);
        setIsSending(true);

        const sessionId = await ensureSession();

        const response = await repositoryApi.createRepository({
          repositoryUrl: repository.repositoryUrl!,
          conversationId: sessionId,
          sourceType: repository.sourceType,
        });

        // Persist repository message
        await chatApi.sendMessage({
          conversation_id: sessionId,
          message: repository.repositoryUrl!,
          repository_id: response.repositoryId,
        });

        const assistantMessage = createRepositoryMessage({
          repositoryId: response.repositoryId,
          repositoryName: response.name,
          repositoryUrl: repository.repositoryUrl!,
          sourceType: repository.sourceType!,
          status: "queued",
          progress: 0,
          message: "Repository analysis started...",
        });

        setMessages((current) => {
          const exists = current.some(
            (m) => m.repository?.repositoryId === response.repositoryId,
          );

          if (exists) {
            return current;
          }

          return [...current, assistantMessage];
        });

        startRepositoryPolling(response.repositoryId, assistantMessage.id);

        await loadSessions();
      } catch (error) {
        setError(getErrorMessage(error));
      } finally {
        setIsSending(false);
      }
    },
    [ensureSession, loadSessions, startRepositoryPolling],
  );

  /* =======================================================
   UPLOAD ATTACHMENT
  ======================================================= */

  const uploadAttachment = useCallback(async (file: File): Promise<void> => {
    const attachment = createChatAttachment(file);

    setError(null);

    setAttachments((currentAttachments) => [
      ...currentAttachments,
      {
        ...attachment,
        status: "uploading",
        error: undefined,
      },
    ]);

    try {
      const response = await documentApi.upload(file);

      const uploadedDocumentId = Number(response.id);

      if (!Number.isInteger(uploadedDocumentId) || uploadedDocumentId <= 0) {
        throw new Error(
          "Document upload succeeded but returned an invalid document ID.",
        );
      }

      const nextDocumentIds = Array.from(
        new Set([
          ...activeDocumentIdsRef.current,
          uploadedDocumentId,
        ]),
      );

      activeDocumentIdsRef.current = nextDocumentIds;
      setActiveDocumentIds(nextDocumentIds);

      if (import.meta.env.DEV) {
        console.log("Document scope activated:", nextDocumentIds);
        console.log("========== DOCUMENT UPLOAD ==========");
        console.log("Upload response:", response);
        console.log("Document ID:", response.id);
        console.log("====================================");
      }

      setAttachments((currentAttachments) =>
        currentAttachments.map((item) =>
          item.localId === attachment.localId
            ? {
                ...item,
                documentId: response.id,
                status: "ready",
                message: response.message,
              }
            : item,
        ),
      );
    } catch (requestError) {
      if (
        requestError instanceof DocumentApiError &&
        requestError.status === 409
      ) {
        setAttachments((currentAttachments) =>
          currentAttachments.filter(
            (item) => item.localId !== attachment.localId,
          ),
        );

        setError("Document already exists in the knowledge base.");

        return;
      }

      const message = getErrorMessage(requestError);

      setAttachments((currentAttachments) =>
        currentAttachments.map((item) =>
          item.localId === attachment.localId
            ? {
                ...item,
                documentId: null,
                status: "error",
                error: message,
              }
            : item,
        ),
      );

      setError(message);
    }
  }, []);

  /* =======================================================
   REMOVE ATTACHMENT
======================================================= */

  const removeAttachment = useCallback((localId: string): void => {
    setAttachments((currentAttachments) =>
      currentAttachments.filter((attachment) => attachment.localId !== localId),
    );
  }, []);

  /* =======================================================
   CLEAR ATTACHMENTS
======================================================= */

  const clearAttachments = useCallback(() => {
    setAttachments([]);
  }, []);

  /* =======================================================
   SEND MESSAGE
======================================================= */

  const sendMessage = useCallback(
    async (
      rawQuestion: string,
      options?: {
        webSearch?: boolean;
      },
    ): Promise<void> => {
      const question = rawQuestion.trim();

      if (!question || isSending) {
        return;
      }

      /* -----------------------------------------------
       Repository Detection
    ------------------------------------------------ */

      const repository = detectRepository(question);

      if (repository.isRepository) {
        await handleRepositoryAnalysis(repository);

        return;
      }

      /* -----------------------------------------------
       Attachment Validation
    ------------------------------------------------ */

      if (hasUploadingAttachments(attachments)) {
        setError("Please wait until all documents finish uploading.");

        return;
      }

      const failedAttachments = attachments.filter(
        (attachment) => attachment.status === "error",
      );

      if (failedAttachments.length > 0) {
        setError("Remove failed documents before sending your question.");

        return;
      }

      const readyDocumentIds = getReadyDocumentIds(attachments);

      if (readyDocumentIds.length > 0) {
        const uniqueDocumentIds = Array.from(new Set(readyDocumentIds));

        activeDocumentIdsRef.current = uniqueDocumentIds;
        setActiveDocumentIds(uniqueDocumentIds);
      }

      const documentIds = Array.from(
        new Set([...activeDocumentIdsRef.current, ...readyDocumentIds]),
      );

      if (import.meta.env.DEV) {
        console.log("CHAT DOCUMENT SCOPE:", documentIds);
      }

      setError(null);

      setStreamStatus(null);

      setIsSending(true);

      stop();

      let sessionId: string | null = null;

      const userMessage = createMessage(
        "user",
        question,
        "completed",
        attachments.filter(
          (attachment) =>
            attachment.status === "ready" &&
            typeof attachment.documentId === "number",
        ),
      );

      const assistantMessage: ChatMessage = {
        ...createMessage("assistant", "", "processing"),

        originalQuestion: question,
      };

      setMessages((currentMessages) => [
        ...currentMessages,
        userMessage,
        assistantMessage,
      ]);

      try {
        const wasNewChat = activeSessionIdRef.current === null;

        sessionId = await ensureSession();

        /*
         * IMPORTANT:
         * Use the explicitly selected repository first.
         *
         * The old implementation searched the React `messages` array.
         * That is unreliable because state updates are asynchronous and
         * because the repository can be selected from the dashboard rather
         * than from the latest chat message.
         */
        const repositoryIdForChat =
          selectedRepositoryIdRef.current ??
          [...messages].reverse().find((m) => m.repository)?.repository
            ?.repositoryId;

        if (import.meta.env.DEV) {
          console.log("========== CHAT REPOSITORY ==========");
          console.log("Repository ID:", repositoryIdForChat);
          console.log("Question:", question);
          console.log("Document IDs:", documentIds);
          console.log("=====================================");
        }

        if (wasNewChat) {
          const optimisticTitle = createOptimisticSessionTitle(question);

          setSessions((currentSessions) =>
            currentSessions.map((session) =>
              session.id === sessionId
                ? {
                    ...session,
                    title: optimisticTitle,
                  }
                : session,
            ),
          );
        }

        const abortController = new AbortController();

        abortControllerRef.current = abortController;

        await chatApi.streamMessage(
          {
            conversation_id: sessionId,

            repository_id: repositoryIdForChat,

            message: question,

            document_ids: documentIds.length > 0 ? documentIds : undefined,

            web_search: options?.webSearch ?? webSearchEnabled,
          },

          {
            onStatus: (status: ChatStreamStatus) => {
              setStreamStatus(status);

              updateAssistantMessage(assistantMessage.id, (message) => ({
                ...message,
                status: "processing" as ChatMessageStatus,
              }));
            },

            onMessage: (content: string) => {
              updateAssistantMessage(assistantMessage.id, (message) => ({
                ...message,
                content,
                status: "streaming" as ChatMessageStatus,
              }));
            },

            onDelta: (content: string) => {
              updateAssistantMessage(assistantMessage.id, (message) => ({
                ...message,
                content: message.content + content,
                status: "streaming" as ChatMessageStatus,
              }));
            },

            onSources: (sources: ChatSource[]) => {
              const normalizedSources = Array.isArray(sources)
                ? sources.filter(Boolean).map((source) => ({
                    ...source,

                    document_id:
                      source.document_id !== undefined &&
                      source.document_id !== null
                        ? String(source.document_id)
                        : undefined,

                    chunk_id:
                      source.chunk_id !== undefined &&
                      source.chunk_id !== null
                        ? String(source.chunk_id)
                        : undefined,

                    page:
                      source.page !== undefined &&
                      source.page !== null
                        ? Number(source.page)
                        : undefined,

                    page_number:
                      source.page_number !== undefined &&
                      source.page_number !== null
                        ? Number(source.page_number)
                        : undefined,

                    score:
                      source.score !== undefined &&
                      source.score !== null
                        ? Number(source.score)
                        : undefined,
                  }))
                : [];

              /*
              * IMPORTANT:
              * Keep document scope alive after the current
              * message finishes streaming.
              *
              * This allows follow-up questions such as:
              * "what are the key findings?"
              * to continue using the same document.
              */
              const sourceDocumentIds = normalizedSources
                .map((source) => Number(source.document_id))
                .filter(
                  (id): id is number =>
                    Number.isInteger(id) && id > 0,
                );

              if (sourceDocumentIds.length > 0) {
                const nextDocumentIds = Array.from(
                  new Set([
                    ...activeDocumentIdsRef.current,
                    ...sourceDocumentIds,
                  ]),
                );

                activeDocumentIdsRef.current = nextDocumentIds;
                setActiveDocumentIds(nextDocumentIds);

                if (import.meta.env.DEV) {
                  console.log(
                    "DOCUMENT SCOPE UPDATED FROM SOURCES:",
                    nextDocumentIds,
                  );
                }
              }

              if (import.meta.env.DEV) {
                console.log("========== LIVE SOURCES ==========");
                console.log(
                  "Assistant message:",
                  assistantMessage.id,
                );
                console.log(
                  "Sources received:",
                  normalizedSources,
                );
                console.log(
                  "Source count:",
                  normalizedSources.length,
                );
                console.log(
                  "===================================");
              }

              updateAssistantMessage(
                assistantMessage.id,
                (message) => ({
                  ...message,
                  sources: normalizedSources,
                }),
              );
            },


            onMetadata: async (metadata) => {
              let dashboard: RepositoryDashboardResponse | undefined;

              if (metadata.repository_used && metadata.repository) {
                try {
                  dashboard = await repositoryApi.getRepositoryDashboard(
                    metadata.repository.id,
                  );
                } catch {
                  dashboard = undefined;
                }
              }

              if (metadata.repository_used && metadata.repository) {
                const metadataRepositoryId = String(metadata.repository.id);

                selectedRepositoryIdRef.current = metadataRepositoryId;
                setSelectedRepositoryId(metadataRepositoryId);
              }

              updateAssistantMessage(assistantMessage.id, (message) => ({
                ...message,

                documents_found: metadata.documents_found,

                response_type: metadata.response_type,

                actions: metadata.actions,

                message_metadata: metadata,

                messageType: metadata.repository_used ? "repository" : "text",

                repository:
                  metadata.repository_used && metadata.repository
                    ? {
                        repositoryId: metadata.repository.id,

                        repositoryName: metadata.repository.name,

                        repositoryUrl: metadata.repository.url,

                        sourceType: (metadata.repository.source_type ??
                          "github") as
                          | "github"
                          | "gitlab"
                          | "bitbucket"
                          | "azure",

                        status:
                          metadata.repository.status === "completed"
                            ? "completed"
                            : metadata.repository.status === "failed"
                              ? "failed"
                              : metadata.repository.status === "indexing"
                                ? "indexing"
                                : metadata.repository.status === "embedding"
                                  ? "embedding"
                                  : metadata.repository.status === "queued"
                                    ? "queued"
                                    : "cloning",

                        progress:
                          metadata.repository.status === "completed" ? 100 : 0,

                        message:
                          metadata.repository.status === "completed"
                            ? "Repository analyzed successfully."
                            : metadata.repository.status,

                        dashboard,
                      }
                    : message.repository,
              }));
            },

            onUI: (ui) => {
              updateAssistantMessage(assistantMessage.id, (message) => ({
                ...message,

                summary: ui.summary ?? message.summary,

                metrics: ui.metrics ?? message.metrics,

                insights: ui.insights ?? message.insights,

                suggestedQuestions:
                  ui.suggestedQuestions ?? message.suggestedQuestions,

                visualization: ui.visualization ?? message.visualization,

                uiActions: ui.uiActions ?? message.uiActions,
              }));
            },

            onDone: () => {
              setStreamStatus(null);

              updateAssistantMessage(assistantMessage.id, (message) => {
                // if (message.content.trim()) {
                //   void speak(message.content);
                // }

                return {
                  ...message,
                  status: "completed",
                  response_type: message.response_type ?? "default",
                };
              });

              void dispatch(loadAIUsage()).catch(console.error);
            },

            onError: (streamError: Error) => {
              setStreamStatus(null);

              setError(streamError.message);

              updateAssistantMessage(assistantMessage.id, (message) => ({
                ...message,
                status: "failed" as ChatMessageStatus,
              }));
            },
          },
          abortController.signal,
        );

        setAttachments([]);

        try {
          await loadSessions();
        } catch (error) {
          console.error("Failed to refresh conversations", error);
        }
      } catch (requestError) {
        if (
          requestError instanceof DOMException &&
          requestError.name === "AbortError"
        ) {
          return;
        }

        const message = getErrorMessage(requestError);

        setError(message);

        updateAssistantMessage(assistantMessage.id, (currentMessage) => ({
          ...currentMessage,
          content: currentMessage.content || message,
          status: "failed" as ChatMessageStatus,
        }));
      } finally {
        abortControllerRef.current = null;

        setStreamStatus(null);

        setIsSending(false);
      }
    },
    [
      attachments,
      webSearchEnabled,
      dispatch,
      ensureSession,
      isSending,
      loadSessions,
      updateAssistantMessage,
      speak,
      stop,
      handleRepositoryAnalysis,
    ],
  );

  /* =======================================================
   DELETE SESSION
======================================================= */

  const deleteSession = useCallback(
    async (sessionId: string): Promise<void> => {
      setError(null);

      try {
        await chatApi.deleteConversation(sessionId);

        setSessions((currentSessions) =>
          currentSessions.filter((session) => session.id !== sessionId),
        );

        if (activeSessionIdRef.current === sessionId) {
          startNewChat();
        }
      } catch (requestError) {
        setError(getErrorMessage(requestError));
      }
    },
    [startNewChat],
  );

  /* =======================================================
   RENAME SESSION
======================================================= */

  const renameSession = useCallback(
    async (sessionId: string, title: string): Promise<void> => {
      const normalizedTitle = title.trim();

      if (!normalizedTitle) {
        return;
      }

      setError(null);

      try {
        const updatedSession = await chatApi.renameConversation(sessionId, {
          title: normalizedTitle,
        });

        setSessions((currentSessions) =>
          currentSessions.map((session) =>
            session.id === sessionId ? updatedSession : session,
          ),
        );
      } catch (requestError) {
        setError(getErrorMessage(requestError));
      }
    },
    [],
  );

  /* =======================================================
   STOP STREAMING
======================================================= */

  const stopStreaming = useCallback(() => {
    stop();

    abortControllerRef.current?.abort();

    abortControllerRef.current = null;

    setStreamStatus(null);

    setIsSending(false);

    setMessages((currentMessages) =>
      currentMessages.map((message) =>
        message.status === "processing" || message.status === "streaming"
          ? {
              ...message,
              status: "failed" as ChatMessageStatus,
            }
          : message,
      ),
    );
  }, [stop]);

  /* =======================================================
   CLEANUP
======================================================= */

  useEffect(() => {
    return () => {
      abortControllerRef.current?.abort();

      repositoryPollingRef.current.forEach((interval) =>
        clearInterval(interval),
      );

      repositoryPollingRef.current.clear();
    };
  }, []);

  /* =======================================================
   RETURN
======================================================= */

  return {
    /* Sessions */

    sessions,

    activeSessionId,

    /* Messages */

    messages,

    /* Attachments */

    attachments,

    activeDocumentIds,

    /* Repository */

    selectedRepositoryDashboard,

    selectedRepositoryId,

    /* Loading */

    isLoadingSessions,

    isLoadingMessages,

    isSending,

    /* Status */

    streamStatus,

    error,

    webSearchEnabled,

    /* Session actions */

    loadSessions,

    startNewChat,

    selectSession,

    deleteSession,

    renameSession,

    /* Attachment actions */

    uploadAttachment,

    removeAttachment,

    clearAttachments,

    /* Repository actions */

    openRepositoryDashboard,

    closeRepositoryDashboard,

    /* Chat actions */

    sendMessage,

    stopStreaming,

    setWebSearchEnabled,
  };
};

export default useChat;