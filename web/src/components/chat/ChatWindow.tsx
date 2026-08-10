import {
  AlertCircle,
  Bot,
  FileText,
  Image as ImageIcon,
  LoaderCircle,
  StopCircle,
  User,
  X,
} from "lucide-react";

import {
  useEffect,
  useState,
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
} from "../../types/chat.types";

import type {
  ChatAttachment,
} from "../../types/chatAttachment.types";

import ChatResponse from "./ChatResponse";

import type {
  RepositoryDashboardResponse,
} from "@/api/repositoryApi";

import RepositoryDashboardDialog from "./RepositoryDashboardDialog";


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
  selectedRepositoryDashboard,
  onOpenRepositoryDashboard,
  onCloseRepositoryDashboard,
  webSearchEnabled,
  onWebSearchChange,
  onSend,
  onUploadAttachment,
  onRemoveAttachment,
  onStop,
}: ChatWindowProps) {
  const [imageUrls, setImageUrls] = useState<
    Record<string, string>
  >({});

  const aiSettings =
    useAppSelector(selectAISettings);


  /* =======================================================
     CREATE PREVIEW URLS FOR CURRENT ATTACHMENTS
  ======================================================= */

  useEffect(() => {
    const urls: Record<string, string> = {};

    for (const attachment of attachments) {
      if (
        attachment.status !== "ready" &&
        attachment.status !== "uploading" &&
        attachment.status !== "pending"
      ) {
        continue;
      }

      if (
        attachment.file &&
        attachment.file.type.startsWith("image/")
      ) {
        urls[attachment.localId] =
          URL.createObjectURL(
            attachment.file
          );
      }
    }

    setImageUrls(urls);

    return () => {
      Object.values(urls).forEach((url) => {
        URL.revokeObjectURL(url);
      });
    };
  }, [attachments]);


  /* =======================================================
     AUTO SCROLL
  ======================================================= */

  useEffect(() => {
    const timer = window.setTimeout(() => {
      const element =
        document.getElementById(
          "chat-window-bottom"
        );

      element?.scrollIntoView({
        behavior: "smooth",
        block: "end",
      });
    }, 20);

    return () => {
      window.clearTimeout(timer);
    };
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

      <div className="flex-1 overflow-y-auto px-6 py-8 lg:px-10">

        {isLoadingMessages ? (

          <ConversationLoading />

        ) : messages.length === 0 ? (

          <EmptyChat
            aiEnabled={
              aiSettings?.enabled ?? false
            }
          />

        ) : (

          <div className="mx-auto max-w-4xl space-y-12">

            {messages.map((message) => (

              <ChatMessageItem
                key={message.id}
                message={message}
                imageUrls={imageUrls}
                onRepositoryPrompt={(prompt) => {
                  void onSend(prompt);
                }}
                onOpenRepositoryDashboard={
                  onOpenRepositoryDashboard
                }
              />

            ))}


            {/* =================================================
                STREAM STATUS
            ================================================= */}

            {streamStatus && (
              <StreamStatus
                status={streamStatus}
              />
            )}


            {/* =================================================
                API ERROR
            ================================================= */}

            {error && (
              <ChatError
                message={error}
              />
            )}


            <div
              id="chat-window-bottom"
              className="h-1"
            />

          </div>

        )}

      </div>


      {/* ===================================================
          INPUT AREA
      =================================================== */}

      <div className="border-t border-slate-100 bg-white">

        {/* =================================================
            STOP GENERATION
        ================================================= */}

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

              <StopCircle
                size={17}
              />

              Stop generating

            </button>

          </div>

        )}


        {/* =================================================
            CHAT INPUT
        ================================================= */}

        <ChatInput
          webSearchEnabled={
            webSearchEnabled
          }

          onWebSearchChange={
            onWebSearchChange
          }

          onSend={onSend}

          attachments={
            attachments
          }

          onUploadAttachment={
            onUploadAttachment
          }

          onRemoveAttachment={
            onRemoveAttachment
          }

          disabled={
            isSending
          }

          aiEnabled={
            aiSettings?.enabled ?? false
          }
        />

      </div>


      {/* ===================================================
          REPOSITORY DASHBOARD
      =================================================== */}

      <RepositoryDashboardDialog
        open={
          selectedRepositoryDashboard !== null
        }

        dashboard={
          selectedRepositoryDashboard
        }

        onClose={
          onCloseRepositoryDashboard
        }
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

      <div className="max-w-lg px-6 text-center">

        {/* Icon */}

        <div
          className="
            mx-auto
            flex
            h-20
            w-20
            items-center
            justify-center
            rounded-full
            bg-violet-100
          "
        >
          <Bot
            size={34}
            className="text-violet-600"
          />
        </div>


        {/* Title */}

        <h2
          className="
            mt-6
            text-3xl
            font-bold
            text-slate-900
          "
        >
          {aiEnabled
            ? "How can I help you today?"
            : "AI Mode is Disabled"}
        </h2>


        {/* Description */}

        <p
          className="
            mt-3
            text-slate-500
          "
        >
          {aiEnabled
            ? "Ask questions about your uploaded documents, reports, repositories, analytics, or enterprise data."
            : "Enable AI Mode from the header to start chatting with your knowledge base."}
        </p>


        {/* Suggestions */}

        {aiEnabled && (

          <div className="mt-8 grid gap-3 text-left">

            <div
              className="
                rounded-xl
                border
                border-slate-200
                bg-white
                p-4
                text-sm
                text-slate-600
              "
            >
              <div className="flex items-center gap-3">

                <FileText
                  size={18}
                  className="text-violet-600"
                />

                <span>
                  Summarize an uploaded document
                </span>

              </div>
            </div>


            <div
              className="
                rounded-xl
                border
                border-slate-200
                bg-white
                p-4
                text-sm
                text-slate-600
              "
            >
              <div className="flex items-center gap-3">

                <ImageIcon
                  size={18}
                  className="text-violet-600"
                />

                <span>
                  Analyze an uploaded image
                </span>

              </div>
            </div>


            <div
              className="
                rounded-xl
                border
                border-slate-200
                bg-white
                p-4
                text-sm
                text-slate-600
              "
            >
              <div className="flex items-center gap-3">

                <Bot
                  size={18}
                  className="text-violet-600"
                />

                <span>
                  Ask a question about your repository
                </span>

              </div>
            </div>

          </div>

        )}

      </div>

    </div>
  );
}


/* =========================================================
   CONVERSATION LOADING
========================================================= */

function ConversationLoading() {
  return (
    <div
      className="
        flex
        h-full
        items-center
        justify-center
      "
    >

      <div className="text-center">

        <LoaderCircle
          size={30}
          className="
            mx-auto
            animate-spin
            text-violet-600
          "
        />

        <p
          className="
            mt-4
            text-sm
            text-slate-500
          "
        >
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

  imageUrls: Record<
    string,
    string
  >;

  onRepositoryPrompt: (
    prompt: string
  ) => void;

  onOpenRepositoryDashboard: (
    dashboard: RepositoryDashboardResponse
  ) => void;
}


/* =========================================================
   MESSAGE ITEM
========================================================= */

function ChatMessageItem({
  message,
  imageUrls,
  onRepositoryPrompt,
  onOpenRepositoryDashboard,
}: ChatMessageItemProps) {
  const isUser =
    message.role === "user";

  const isAssistant =
    message.role === "assistant";


  return (
    <div
      className={`
        flex
        items-start
        gap-4
        ${
          isUser
            ? "justify-end"
            : "justify-start"
        }
      `}
    >

      {/* =================================================
          ASSISTANT AVATAR
      ================================================= */}

      {!isUser && (

        <div
          className="
            flex
            h-10
            w-10
            shrink-0
            items-center
            justify-center
            rounded-full
            bg-gradient-to-br
            from-violet-600
            to-purple-500
            text-white
            shadow-md
          "
        >
          <Bot size={20} />
        </div>

      )}


      {/* =================================================
          MESSAGE CONTENT
      ================================================= */}

      <div
        className="
          min-w-0
          max-w-3xl
          flex-1
        "
      >

        {/* =================================================
            USER MESSAGE
        ================================================= */}

        {isUser ? (

          <div className="flex flex-col items-end gap-3">

            {/* Uploaded files */}

            {message.attachments &&
              message.attachments.length > 0 && (

                <div
                  className="
                    flex
                    max-w-full
                    flex-wrap
                    justify-end
                    gap-3
                  "
                >

                  {message.attachments.map(
                    (attachment) => (

                      <MessageAttachment
                        key={
                          attachment.localId
                        }
                        attachment={
                          attachment
                        }
                        imageUrl={
                          imageUrls[
                            attachment.localId
                          ]
                        }
                      />

                    )
                  )}

                </div>

              )}


            {/* Question text */}

            {message.content.trim() && (

              <MessageBubble
                role="user"
                message={
                  message.content
                }
              />

            )}

          </div>

        ) : message.messageType === "repository" ? (

          /* =================================================
             REPOSITORY MESSAGE
          ================================================= */

          <ChatResponse
            message={message}
            onRepositoryPrompt={
              onRepositoryPrompt
            }
            onOpenRepositoryDashboard={
              onOpenRepositoryDashboard
            }
          />

        ) : isAssistant &&
          message.status === "processing" &&
          !message.content ? (

          /* =================================================
             THINKING
          ================================================= */

          <AssistantThinking />

        ) : message.content ? (

          /* =================================================
             NORMAL ASSISTANT RESPONSE
          ================================================= */

          <ChatResponse
            message={message}
            onRepositoryPrompt={
              onRepositoryPrompt
            }
            onOpenRepositoryDashboard={
              onOpenRepositoryDashboard
            }
          />

        ) : null}


        {/* =================================================
            FAILED MESSAGE
        ================================================= */}

        {message.status === "failed" && (

          <div
            className="
              mt-3
              flex
              items-center
              gap-2
              text-sm
              text-red-600
            "
          >

            <AlertCircle
              size={16}
            />

            Response failed

          </div>

        )}

      </div>


      {/* =================================================
          USER AVATAR
      ================================================= */}

      {isUser && (

        <div
          className="
            flex
            h-10
            w-10
            shrink-0
            items-center
            justify-center
            rounded-full
            bg-gradient-to-br
            from-violet-600
            to-purple-500
            text-white
            shadow-md
          "
        >

          <User size={20} />

        </div>

      )}

    </div>
  );
}


/* =========================================================
   MESSAGE ATTACHMENT
========================================================= */

interface MessageAttachmentProps {
  attachment: ChatAttachment;

  imageUrl?: string;
}


/* =========================================================
   ATTACHMENT CARD
========================================================= */

function MessageAttachment({
  attachment,
  imageUrl,
}: MessageAttachmentProps) {
  const isImage =
    attachment.file.type.startsWith(
      "image/"
    );


  /* =======================================================
     IMAGE
  ======================================================= */

  if (isImage) {

    return (
      <div
        className="
          group
          w-fit
          max-w-[540px]
          overflow-hidden
          rounded-2xl
          border
          border-slate-200
          bg-white
          shadow-sm
        "
      >

        {/* Image preview */}

        <div
          className="
            relative
            overflow-hidden
            bg-slate-100
          "
        >

          {imageUrl ? (

            <img
              src={imageUrl}
              alt={
                attachment.fileName
              }
              className="
                block
                max-h-[420px]
                max-w-[520px]
                w-auto
                h-auto
                object-contain
              "
            />

          ) : (

            <div
              className="
                flex
                h-32
                w-48
                items-center
                justify-center
              "
            >

              <ImageIcon
                size={30}
                className="
                  text-slate-400
                "
              />

            </div>

          )}

        </div>


        {/* Image information */}

        <div
          className="
            border-t
            border-slate-100
            px-3
            py-2.5
          "
        >

          <p
            className="
              max-w-[300px]
              truncate
              text-xs
              font-semibold
              text-slate-700
            "
            title={
              attachment.fileName
            }
          >
            {attachment.fileName}
          </p>

          <p
            className="
              mt-0.5
              text-[11px]
              text-slate-400
            "
          >
            {formatAttachmentSize(
              attachment.fileSize
            )}
          </p>

        </div>

      </div>
    );
  }


  /* =======================================================
     DOCUMENT / OTHER FILE
  ======================================================= */

  return (
    <div
      className="
        flex
        min-w-[260px]
        max-w-[340px]
        items-center
        gap-3
        rounded-2xl
        border
        border-slate-200
        bg-white
        px-4
        py-3
        shadow-sm
      "
    >

      {/* File icon */}

      <div
        className="
          flex
          h-11
          w-11
          shrink-0
          items-center
          justify-center
          rounded-xl
          bg-violet-50
          text-violet-600
        "
      >

        <FileText
          size={21}
        />

      </div>


      {/* File information */}

      <div
        className="
          min-w-0
          flex-1
        "
      >

        <p
          className="
            truncate
            text-sm
            font-semibold
            text-slate-800
          "
          title={
            attachment.fileName
          }
        >
          {attachment.fileName}
        </p>


        <div
          className="
            mt-1
            flex
            items-center
            gap-2
            text-[11px]
            text-slate-400
          "
        >

          <span>
            {attachment.fileType
              ? attachment.fileType.toUpperCase()
              : "FILE"}
          </span>

          <span>•</span>

          <span>
            {formatAttachmentSize(
              attachment.fileSize
            )}
          </span>

        </div>


        {/* Upload state */}

        {attachment.status ===
          "uploading" && (

          <div
            className="
              mt-1.5
              flex
              items-center
              gap-1.5
              text-[11px]
              text-violet-600
            "
          >

            <LoaderCircle
              size={12}
              className="animate-spin"
            />

            Uploading...

          </div>

        )}


        {attachment.status ===
          "ready" && (

          <div
            className="
              mt-1.5
              text-[11px]
              font-medium
              text-emerald-600
            "
          >
            Uploaded
          </div>

        )}


        {attachment.status ===
          "error" && (

          <div
            className="
              mt-1.5
              text-[11px]
              font-medium
              text-red-600
            "
          >
            Upload failed
          </div>

        )}

      </div>

    </div>
  );
}


/* =========================================================
   FORMAT FILE SIZE
========================================================= */

function formatAttachmentSize(
  bytes: number
): string {
  if (
    !Number.isFinite(bytes) ||
    bytes <= 0
  ) {
    return "0 B";
  }

  const units = [
    "B",
    "KB",
    "MB",
    "GB",
  ];

  const index = Math.min(
    Math.floor(
      Math.log(bytes) /
        Math.log(1024)
    ),
    units.length - 1
  );

  const value =
    bytes /
    Math.pow(
      1024,
      index
    );

  const formatted =
    index === 0
      ? Math.round(value).toString()
      : value >= 10
        ? Math.round(value).toString()
        : value.toFixed(1);

  return `${formatted} ${units[index]}`;
}


/* =========================================================
   ASSISTANT THINKING
========================================================= */

function AssistantThinking() {
  return (
    <div
      className="
        rounded-2xl
        border
        border-slate-200
        bg-white
        px-5
        py-4
        shadow-sm
      "
    >

      <div
        className="
          flex
          items-center
          gap-3
        "
      >

        <LoaderCircle
          size={18}
          className="
            animate-spin
            text-violet-600
          "
        />

        <div>

          <p
            className="
              text-sm
              font-semibold
              text-slate-800
            "
          >
            AI Assistant
          </p>

          <p
            className="
              text-sm
              text-slate-500
            "
          >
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
    <div
      className="
        flex
        items-center
        gap-3
        pl-14
        text-sm
        text-slate-500
      "
    >

      <LoaderCircle
        size={16}
        className="
          animate-spin
          text-violet-600
        "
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
    <div
      className="
        flex
        items-start
        gap-3
        rounded-2xl
        border
        border-red-200
        bg-red-50
        p-4
      "
    >

      <AlertCircle
        size={19}
        className="
          mt-0.5
          shrink-0
          text-red-600
        "
      />

      <div>

        <p
          className="
            text-sm
            font-semibold
            text-red-800
          "
        >
          Chat request failed
        </p>

        <p
          className="
            mt-1
            text-sm
            text-red-600
          "
        >
          {message}
        </p>

      </div>

    </div>
  );
}