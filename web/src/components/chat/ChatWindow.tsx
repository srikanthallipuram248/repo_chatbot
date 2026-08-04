import {
    AlertCircle,
    Bot,
    LoaderCircle,
    StopCircle,
    User,
} from "lucide-react";

import {
  useEffect,
  useRef,
  useState
} from "react";

import {
    useAppSelector,
} from "@/redux/hooks";

import {
    selectAISettings,
} from "@/redux/ai_mode";


import ChatInput from "./ChatInput";
import MessageBubble from "./MessageBubble";

import type {
  ChatMessage,
  ChatStreamStatus,
  ChatVisualization
} from "../../types/chat.types";

import type {
  ChatAttachment,
} from "../../types/chatAttachment.types";

import ChatResponse from "./ChatResponse";
import type {
    RepositoryDashboardResponse,
} from "@/api/repositoryApi";

import RepositoryDashboardDialog from "./RepositoryDashboardDialog";

import VisualizationDialog from "./dialogs/VisualizationDialog";




/* =========================================================
   PROPS
========================================================= */

interface ChatWindowProps {
  messages: ChatMessage[];

  attachments: ChatAttachment[];

  streamStatus: ChatStreamStatus | null;

  isLoadingMessages: boolean;

  isSending: boolean;

  error: string | null;

  selectedRepositoryDashboard:
    RepositoryDashboardResponse | null;

  onOpenRepositoryDashboard: (
      dashboard: RepositoryDashboardResponse
  ) => void;

  onCloseRepositoryDashboard: () => void;

  webSearchEnabled: boolean;

  onWebSearchChange: (
    enabled: boolean
  ) => void;

  onSend: (
  message: string,
  options?: {
    webSearch?: boolean;
  }
) => Promise<void>;

  onUploadAttachment: (
    file: File
  ) => Promise<void>;

  onRemoveAttachment: (
    localId: string
  ) => void;

  onStop: () => void;
}


/* =========================================================
   CHAT WINDOW
========================================================= */

export default function ChatWindow({
  messages,
  attachments,
  streamStatus,
  isLoadingMessages,
  isSending,
  error,
  webSearchEnabled,
  onWebSearchChange,
  onSend,
  onUploadAttachment,
  onRemoveAttachment,

  selectedRepositoryDashboard,

  onOpenRepositoryDashboard,

  onCloseRepositoryDashboard,

  onStop,
}: ChatWindowProps) {
  const bottomRef =
    useRef<HTMLDivElement>(null);
  

  const [
    visualizationOpen,
    setVisualizationOpen,
  ] = useState(false);

  const [
    selectedVisualization,
    setSelectedVisualization,
  ] =
    useState<ChatVisualization | null>(
      null,
    );

  const aiSettings =
    useAppSelector(selectAISettings);

  /* =======================================================
     AUTO SCROLL
  ======================================================= */

  useEffect(() => {
    bottomRef.current?.scrollIntoView({
      behavior: "smooth",
    });
  }, [
    messages,
    streamStatus,
  ]);

  /* =======================================================
     RENDER
  ======================================================= */

  return (
    <div className="flex h-full min-w-0 flex-1 flex-col bg-white">

      {/* ===================================================
          MESSAGES
      =================================================== */}

      <div className="flex-1 overflow-y-auto px-6 lg:px-10 py-8">

        {isLoadingMessages ? (
          <ConversationLoading />
        ) : messages.length === 0 ? (
          <EmptyChat
              aiEnabled={aiSettings?.enabled ?? false}
          />
        ) : (
          <div className="mx-auto max-w-4xl space-y-12">

            {messages.map((message) => (
                <ChatMessageItem
                  key={message.id}
                  message={message}
                  onRepositoryPrompt={(prompt) => {
                    void onSend(prompt);
                  }}
                  onOpenRepositoryDashboard={
                    onOpenRepositoryDashboard
                  }
                  onOpenVisualization={(
                    visualization,
                  ) => {
                    setSelectedVisualization(
                      visualization,
                    );

                    setVisualizationOpen(true);
                  }}
                />
            ))}

            {/* Stream Status */}

            {streamStatus && (
              <StreamStatus
                status={streamStatus}
              />
            )}


            {/* API Error */}

            {error && (
              <ChatError
                message={error}
              />
            )}


            <div ref={bottomRef} />

          </div>
        )}

      </div>


      {/* ===================================================
          INPUT AREA
      =================================================== */}

      <div className="border-t border-slate-100">

        {/* Stop Generation */}

        {isSending && (
            <div className="flex justify-center pt-3">

              <button
                type="button"
                onClick={onStop}
                className="
                  flex
                  items-center
                  gap-2
                  rounded-xl
                  border
                  border-slate-200
                  bg-white
                  px-4
                  py-2
                  text-sm
                  font-medium
                  text-slate-700
                  shadow-sm
                  transition
                  hover:bg-slate-50
                "
              >
                <StopCircle size={17} />

                Stop generating
              </button>

            </div>
          )}

        <ChatInput
            webSearchEnabled={webSearchEnabled}
            onWebSearchChange={onWebSearchChange}

            onSend={onSend}
            attachments={attachments}
            onUploadAttachment={onUploadAttachment}
            onRemoveAttachment={onRemoveAttachment}
            disabled={isSending}
            aiEnabled={aiSettings?.enabled ?? false}
        />

      </div>

      <RepositoryDashboardDialog
          open={selectedRepositoryDashboard !== null}
          dashboard={selectedRepositoryDashboard}
          onClose={onCloseRepositoryDashboard}
      />

      <VisualizationDialog
        open={visualizationOpen}
        // visualization={selectedVisualization}
        onClose={() => {
          setVisualizationOpen(false);
          setSelectedVisualization(null);
        }}
      />

    </div>
  );
}


/* =========================================================
   EMPTY CHAT
========================================================= */

function EmptyChat({
    aiEnabled,
}: {
    aiEnabled: boolean;
}) {
  return (
    <div className="flex h-full items-center justify-center">

      <div className="max-w-lg text-center">

        <div className="mx-auto flex h-20 w-20 items-center justify-center rounded-full bg-violet-100">

          <Bot
            size={34}
            className="text-violet-600"
          />

        </div>

        <h2 className="mt-6 text-3xl font-bold text-slate-900">
            {aiEnabled
                ? "How can I help you today?"
                : "AI Mode is Disabled"}
        </h2>

        <p className="mt-3 text-slate-500">
            {aiEnabled
                ? "Ask questions about your uploaded documents, reports, analytics, or enterprise data."
                : "Enable AI Mode from the header to start chatting with your knowledge base."}
        </p>

        <div className="mt-8 grid gap-3 text-left">
          <button className="rounded-xl border border-slate-200 bg-white p-4 hover:bg-slate-50">
            📄 Summarize uploaded document
          </button>

          <button className="rounded-xl border border-slate-200 bg-white p-4 hover:bg-slate-50">
            🔍 Search company policies
          </button>

          <button className="rounded-xl border border-slate-200 bg-white p-4 hover:bg-slate-50">
            📊 Explain this report
          </button>
        </div>

      </div>

    </div>
  );
}


/* =========================================================
   CONVERSATION LOADING
========================================================= */

function ConversationLoading() {
  return (
    <div className="flex h-full items-center justify-center">

      <div className="text-center">

        <LoaderCircle
          size={30}
          className="mx-auto animate-spin text-violet-600"
        />

        <p className="mt-4 text-sm text-slate-500">
          Loading conversation...
        </p>

      </div>

    </div>
  );
}


/* =========================================================
   MESSAGE ITEM PROPS
========================================================= */

interface ChatMessageItemProps {
  message: ChatMessage;

  onRepositoryPrompt: (
    prompt: string,
  ) => void;

  onOpenRepositoryDashboard: (
    dashboard: RepositoryDashboardResponse,
  ) => void;

  onOpenVisualization: (
    visualization: ChatVisualization,
  ) => void;
}


/* =========================================================
   MESSAGE ITEM
========================================================= */

function ChatMessageItem({
  message,
  onRepositoryPrompt,
  onOpenRepositoryDashboard,
}: ChatMessageItemProps) {
    const isUser = message.role === "user";
    const isAssistant = message.role === "assistant";

    return (
      <div
        className={`flex items-start gap-4 ${
          isUser ? "justify-end" : "justify-start"
        }`}
      >
        {/* Assistant Avatar */}
        {!isUser && (
          <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-gradient-to-br bg-gradient-to-br to-purple-500 shadow-md text-white">
            <Bot size={20} />
          </div>
        )}

        <div className="min-w-0 flex-1 max-w-3xl">
          {isUser ? (
              <MessageBubble
                  role="user"
                  message={message.content}
              />
          ) : message.messageType === "repository" ? (
              <ChatResponse
                  message={message}
                  onRepositoryPrompt={onRepositoryPrompt}
                  onOpenRepositoryDashboard={
                      onOpenRepositoryDashboard
                  }
              />
          ) : isAssistant &&
            message.status === "processing" &&
            !message.content ? (
              <AssistantThinking />
          ) : message.content ? (
              <ChatResponse
                  message={message}
                  onRepositoryPrompt={onRepositoryPrompt}
                  onOpenRepositoryDashboard={
                      onOpenRepositoryDashboard
                  }
              />
          ) : null}

          {message.status === "failed" && (
            <div className="mt-3 flex items-center gap-2 text-sm text-red-600">
              <AlertCircle size={16} />
              Response failed
            </div>
          )}
        </div>

        {/* User Avatar */}
        {isUser && (
          <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-violet-600 bg-gradient-to-br from-violet-600 to-purple-500 shadow-md text-white">
            <User size={20} />
          </div>
        )}
      </div>
    );
}


/* =========================================================
   ASSISTANT THINKING
========================================================= */

function AssistantThinking() {
  return (
    <div className="rounded-2xl border border-slate-200 bg-white px-5 py-4 shadow-sm">
      <div className="flex items-center gap-3">
        <LoaderCircle
          size={18}
          className="animate-spin text-violet-600"
        />

        <div>
          <p className="text-sm font-semibold text-slate-800">
            AI Assistant
          </p>

          <p className="text-sm text-slate-500">
            Thinking...
          </p>
        </div>
      </div>
    </div>
  );
}


/* =========================================================
   STREAM STATUS
========================================================= */

interface StreamStatusProps {
  status: ChatStreamStatus;
}


function StreamStatus({
  status,
}: StreamStatusProps) {
  return (
    <div className="flex items-center gap-3 pl-14 text-sm text-slate-500">

      <LoaderCircle
        size={16}
        className="animate-spin text-violet-600"
      />

      <span>
        {status.message}
      </span>

    </div>
  );
}

/* =========================================================
   CHAT ERROR
========================================================= */

interface ChatErrorProps {
  message: string;
}


function ChatError({
  message,
}: ChatErrorProps) {
  return (
    <div className="flex items-start gap-3 rounded-2xl border border-red-200 bg-red-50 p-4">

      <AlertCircle
        size={19}
        className="mt-0.5 shrink-0 text-red-600"
      />


      <div>

        <p className="text-sm font-semibold text-red-800">
          Chat request failed
        </p>

        <p className="mt-1 text-sm text-red-600">
          {message}
        </p>

      </div>

    </div>
  );
}