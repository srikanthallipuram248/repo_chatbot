import {
  ArrowUp,
  FileText,
  Image,
  LoaderCircle,
  Mic,
  Paperclip,
  RotateCcw,
  Globe,
  X,
} from "lucide-react";

import {
  useCallback,
  useEffect,
  useRef,
  useState,
} from "react";
import { useSpeechRecognition } from "@/hooks/useSpeechRecognition";

import type {
  ChatAttachment,
} from "../../types/chatAttachment.types";


/* =========================================================
   CONFIGURATION
========================================================= */

const MIN_TEXTAREA_HEIGHT = 72;

const MAX_TEXTAREA_HEIGHT = 180;

const ACCEPTED_FILE_TYPES = [
  ".zip",

  ".pdf",
  ".doc",
  ".docx",
  ".txt",
  ".csv",
  ".xls",
  ".xlsx",
  ".ppt",
  ".pptx",

  ".jpg",
  ".jpeg",
  ".png",
  ".webp",
  ".bmp",
].join(",");


/* =========================================================
   HELPERS
========================================================= */

const formatFileSize = (
  bytes: number
): string => {
  if (bytes < 1024) {
    return `${bytes} B`;
  }

  if (bytes < 1024 * 1024) {
    return `${(bytes / 1024).toFixed(1)} KB`;
  }

  return `${(
    bytes /
    (1024 * 1024)
  ).toFixed(1)} MB`;
};


/* =========================================================
   PROPS
========================================================= */

interface ChatInputProps {

  webSearchEnabled: boolean;

  onWebSearchChange: (
    enabled: boolean
  ) => void;

  onSend: (
    message: string
  ) => Promise<void>;

  attachments?: ChatAttachment[];

  onUploadAttachment?: (
    file: File
  ) => Promise<void>;

  onRemoveAttachment?: (
    localId: string
  ) => void;

  disabled?: boolean;

  aiEnabled?: boolean;
}


/* =========================================================
   CHAT INPUT
========================================================= */

export default function ChatInput({
  webSearchEnabled,
  onWebSearchChange,
  onSend,
  attachments = [],
  onUploadAttachment,
  onRemoveAttachment,
  disabled = false,
  aiEnabled = true,
}: ChatInputProps) {
  const [
    message,
    setMessage,
  ] = useState("");

  const {
    supported,
    listening,
    fullTranscript,
    startListening,
    stopListening,
    resetTranscript,
  } = useSpeechRecognition({
    lang: "en-US",
    continuous: true,
    interimResults: true,
  });

  const [
    isSubmitting,
    setIsSubmitting,
  ] = useState(false);

  const textareaRef =
    useRef<HTMLTextAreaElement>(null);

  const documentInputRef =
    useRef<HTMLInputElement>(null);

  const isComposingRef =
    useRef(false);


  /* =======================================================
     INPUT STATE
  ======================================================= */

  const normalizedMessage =
    message.trim();

  const hasUploadingAttachment =
    attachments.some(
      (attachment) =>
        attachment.status === "pending" ||
        attachment.status === "uploading"
    );

  const canSend =
    normalizedMessage.length > 0 &&
    !disabled &&
    !isSubmitting &&
    !hasUploadingAttachment;


  /* =======================================================
     RESIZE TEXTAREA
  ======================================================= */

  const resizeTextarea = useCallback(() => {
    const textarea = textareaRef.current;

    if (!textarea) {
      return;
    }

    textarea.style.height = "auto";

    const nextHeight = Math.min(
      Math.max(
        textarea.scrollHeight,
        MIN_TEXTAREA_HEIGHT
      ),
      MAX_TEXTAREA_HEIGHT
    );

    textarea.style.height =
      `${nextHeight}px`;

    textarea.style.overflowY =
      textarea.scrollHeight >
      MAX_TEXTAREA_HEIGHT
        ? "auto"
        : "hidden";
  }, []);


  /* =======================================================
     RESIZE WHEN MESSAGE CHANGES
  ======================================================= */

  useEffect(() => {
    resizeTextarea();
  }, [
    message,
    resizeTextarea,
  ]);

  useEffect(() => {
    if (!listening) {
      return;
    }

    setMessage(fullTranscript);
  }, [
    listening,
    fullTranscript,
  ]);

  /* =======================================================
     DOCUMENT PICKER
  ======================================================= */

  const openDocumentPicker = useCallback(() => {
    if (
        disabled ||
        isSubmitting ||
        !onUploadAttachment
    ) {
        return;
    }

    documentInputRef.current?.click();
}, [
    disabled,
    isSubmitting,
    onUploadAttachment,
]);


  /* =======================================================
     DOCUMENT SELECT
  ======================================================= */

  const handleDocumentChange = useCallback(
    async (
      event: React.ChangeEvent<HTMLInputElement>
    ): Promise<void> => {
      const input = event.currentTarget;

      const files = Array.from(
        input.files ?? []
      );

      /*
       * Reset immediately so selecting the same file again
       * still triggers the change event.
       */

      input.value = "";

      if (
        files.length === 0 ||
        !onUploadAttachment
      ) {
        return;
      }

      for (const file of files) {
        await onUploadAttachment(file);
      }

      window.requestAnimationFrame(() => {
        textareaRef.current?.focus();
      });
    },
    [onUploadAttachment]
  );


  /* =======================================================
     SEND MESSAGE
  ======================================================= */

  const handleVoiceInput = useCallback(() => {
    if (!supported) {
      alert("Speech Recognition is not supported in this browser.");
      return;
    }

    if (listening) {
      stopListening();
      return;
    }

    resetTranscript();

    startListening();
  }, [
    supported,
    listening,
    startListening,
    stopListening,
    resetTranscript,
  ]);

  const handleSend = useCallback(
    async (): Promise<void> => {
      const text = message.trim();

      if (
          !text ||
          disabled ||
          isSubmitting ||
          hasUploadingAttachment
      ) {
          return;
      }

      /*
       * Keep a copy so the message can be restored
       * if the synchronous send call fails.
       */

      const pendingMessage = text;

      setIsSubmitting(true);

      setMessage("");

      stopListening();

      resetTranscript();

      try {
        await onSend(pendingMessage);
      } catch {
        /*
         * Restore the user's message if the send action
         * unexpectedly throws to the UI layer.
         */

        setMessage((currentMessage) =>
          currentMessage.trim()
            ? currentMessage
            : pendingMessage
        );
      } finally {
        setIsSubmitting(false);

        window.requestAnimationFrame(() => {
          textareaRef.current?.focus();
        });
      }
    },
    [
        disabled,
        hasUploadingAttachment,
        isSubmitting,
        message,
        onSend,
        stopListening,
        resetTranscript,
    ]
  );


  /* =======================================================
     KEYBOARD
  ======================================================= */

  const handleKeyDown = (
    event: React.KeyboardEvent<HTMLTextAreaElement>
  ): void => {
    /*
     * Ignore Enter while an IME composition session
     * is active.
     */

    if (
      isComposingRef.current ||
      event.nativeEvent.isComposing
    ) {
      return;
    }

    if (
      event.key === "Enter" &&
      !event.shiftKey
    ) {
      event.preventDefault();

      if (canSend) {
        void handleSend();
      }
    }
  };


  /* =======================================================
     RENDER
  ======================================================= */

  return (
    <div className="bg-white p-6">

      <input
          ref={documentInputRef}
          type="file"
          multiple
          accept={ACCEPTED_FILE_TYPES}
          className="hidden"
          onChange={(event) => {
              void handleDocumentChange(event);
          }}
      />

      {/* =================================================
          AI MODE DISABLED
      ================================================= */}

      {!aiEnabled && (
          <div
              className="
                  mb-3
                  rounded-xl
                  border
                  border-amber-200
                  bg-amber-50
                  px-4
                  py-3
                  text-sm
                  text-amber-700
              "
          >
              AI Mode is OFF.

              Your questions will search uploaded documents only.
              Enable AI Mode to receive AI-generated answers.
          </div>
      )}

      <div
          className={`
              overflow-hidden
              rounded-[28px]
              border
              bg-white
              shadow-sm
              transition

              ${
                  disabled
                      ? "border-slate-200 opacity-80"
                      : "border-slate-200 focus-within:border-violet-400 focus-within:ring-4 focus-within:ring-violet-100"
              }
          `}
      >

        {/* =================================================
            ATTACHMENTS
        ================================================= */}

        {attachments.length > 0 && (
          <div className="border-b border-slate-100 px-5 py-4">

            <div className="flex flex-wrap gap-3">

              {attachments.map((attachment) => (
                <AttachmentCard
                  key={attachment.localId}
                  attachment={attachment}
                  disabled={
                      !aiEnabled ||
                      disabled ||
                      isSubmitting
                  }
                  onRemove={
                    onRemoveAttachment
                  }
                />
              ))}

            </div>

          </div>
        )}


        {/* =================================================
            MESSAGE INPUT
        ================================================= */}
        <textarea
          ref={textareaRef}
          rows={1}
          value={message}
          disabled={
              disabled ||
              isSubmitting
          }
          onChange={(event) =>
            setMessage(event.target.value)
          }
          onKeyDown={handleKeyDown}
          onCompositionStart={() => {
            isComposingRef.current = true;
          }}
          onCompositionEnd={() => {
            isComposingRef.current = false;
          }}
          placeholder={
            listening
              ? "Listening..."
              : webSearchEnabled
                ? "Ask anything, paste a GitHub/GitLab repository, or search the web..."
                : aiEnabled
                  ? "Ask questions or paste a GitHub / GitLab / Azure / Bitbucket repository..."
                  : "Search your uploaded documents..."
          }
          className="
            block
            min-h-[72px]
            w-full
            resize-none
            bg-transparent
            px-6
            pb-4
            pt-5
            text-[15px]
            leading-6
            text-slate-900
            outline-none
            placeholder:text-slate-400
            disabled:cursor-not-allowed
          "
        />


        {/* =================================================
            INPUT TOOLBAR
        ================================================= */}

        <div className="flex items-center justify-between border-t border-slate-100 bg-slate-50 px-5 py-3">

          {/* Tools */}

          <div className="flex items-center gap-1">

            <InputToolButton
              label="Attach document"
              disabled={
                  disabled ||
                  isSubmitting ||
                  !onUploadAttachment
              }
              onClick={openDocumentPicker}
            >
              <Paperclip size={20} />
            </InputToolButton>


            <InputToolButton
                label="Attach image"
                disabled={
                    disabled ||
                    isSubmitting ||
                    !onUploadAttachment
                }
                onClick={openDocumentPicker}
            >
                <Image size={20} />
            </InputToolButton>


            <InputToolButton
              label={
                listening
                  ? "Stop voice input"
                  : "Voice input"
              }
              disabled={
                disabled ||
                isSubmitting ||
                !supported
              }
              onClick={handleVoiceInput}
            >
              <Mic
                size={20}
                className={
                  listening
                    ? "text-red-600"
                    : ""
                }
              />
            </InputToolButton>

            <div className="mx-2 h-6 w-px bg-slate-200" />

              <button
                type="button"
                onClick={() => onWebSearchChange(!webSearchEnabled)}
                className={`
                  flex items-center gap-2 rounded-full border px-4 py-2
                  text-sm font-medium transition-all

                  ${
                    webSearchEnabled
                      ? "border-violet-300 bg-violet-100 text-violet-700"
                      : "border-slate-200 bg-white text-slate-500 hover:bg-slate-50"
                  }
                `}
              >
                <Globe size={16} />

                <span>Web Search</span>

                <span
                  className={`
                    rounded-full px-2 py-0.5 text-[10px] font-semibold

                    ${
                      webSearchEnabled
                        ? "bg-violet-600 text-white"
                        : "bg-slate-200 text-slate-600"
                    }
                  `}
                >
                  {webSearchEnabled ? "ON" : "OFF"}
                </span>
              </button>

          </div>


          {/* Send */}

          <button
            type="button"
            aria-label={
              isSubmitting
                ? "Sending message"
                : hasUploadingAttachment
                  ? "Document is uploading"
                  : "Send message"
            }
            title={
              hasUploadingAttachment
                ? "Wait for document upload to finish"
                : canSend
                  ? "Send message"
                  : "Enter a message"
            }
            disabled={!canSend}
            onClick={() =>
              void handleSend()
            }
            className="
              flex
              h-12
              w-12
              items-center
              justify-center
              rounded-full
              bg-violet-600
              text-white
              shadow-md
              transition-all
              duration-200
              hover:scale-105
              hover:bg-violet-700
              active:scale-95
              disabled:cursor-not-allowed
              disabled:bg-slate-200
              disabled:text-slate-400
              "
          >

            {isSubmitting ||
            hasUploadingAttachment ? (
              <LoaderCircle
                size={19}
                className="animate-spin"
              />
            ) : (
              <ArrowUp size={19} />
            )}

          </button>

        </div>

      </div>


      {/* ===================================================
          INPUT HELP
      =================================================== */}

      <p className="mt-3 text-center text-xs text-slate-400">

        {hasUploadingAttachment ? (
          "Please wait while your document is processed and indexed."
        ) : (
          <>
            Press{" "}

            <kbd className="rounded border border-slate-200 bg-slate-50 px-1.5 py-0.5 font-sans text-[11px] text-slate-500">
              Enter
            </kbd>

            {" "}to send ·{" "}

            <kbd className="rounded border border-slate-200 bg-slate-50 px-1.5 py-0.5 font-sans text-[11px] text-slate-500">
              Shift
            </kbd>

            {" + "}

            <kbd className="rounded border border-slate-200 bg-slate-50 px-1.5 py-0.5 font-sans text-[11px] text-slate-500">
              Enter
            </kbd>

            {" "}for a new line
          </>
        )}

      </p>

    </div>
  );
}


/* =========================================================
   ATTACHMENT CARD PROPS
========================================================= */

interface AttachmentCardProps {
  attachment: ChatAttachment;

  disabled: boolean;

  onRemove?: (
    localId: string
  ) => void;
}


/* =========================================================
   ATTACHMENT CARD
========================================================= */

function AttachmentCard({
  attachment,
  disabled,
  onRemove,
}: AttachmentCardProps) {
  const isUploading =
    attachment.status === "pending" ||
    attachment.status === "uploading";

  const isReady =
    attachment.status === "ready";

  const hasError =
    attachment.status === "error";

  return (
    <div
      className={`
        flex
        min-w-0
        max-w-[320px]
        items-center
        gap-3
        rounded-2xl
        border
        px-3
        py-3

        ${
          hasError
            ? "border-red-200 bg-red-50"
            : isReady
              ? "border-emerald-200 bg-emerald-50"
              : "border-slate-200 bg-slate-50"
        }
      `}
    >

      <div
        className={`
          flex
          h-10
          w-10
          shrink-0
          items-center
          justify-center
          rounded-xl

          ${
            hasError
              ? "bg-red-100 text-red-600"
              : isReady
                ? "bg-emerald-100 text-emerald-600"
                : "bg-violet-100 text-violet-600"
          }
        `}
      >
        {isUploading ? (
            <LoaderCircle
              size={19}
              className="animate-spin"
            />
          ) : attachment.file.type.startsWith("image/") ? (
            <img
              src={URL.createObjectURL(attachment.file)}
              alt={attachment.file.name}
              className="h-10 w-10 rounded-lg object-cover"
            />
          ) : (
            <FileText size={19} />
          )}
      </div>


      <div className="min-w-0 flex-1">

        <p
          className="
            truncate
            text-sm
            font-semibold
            text-slate-800
          "
          title={attachment.file.name}
        >
          {attachment.file.name}
        </p>

        <p
          className={`
            mt-0.5
            truncate
            text-xs

            ${
              hasError
                ? "text-red-600"
                : isReady
                  ? "text-emerald-700"
                  : "text-slate-500"
            }
          `}
        >
          {hasError
            ? attachment.error ?? "Upload failed"
            : isReady
              ? `${attachment.file.type
                  .split("/")
                  .pop()
                  ?.toUpperCase()} • ${formatFileSize(
                    attachment.file.size
                  )} • Ready`
              : `Uploading • ${formatFileSize(
                  attachment.file.size
                )}`}
        </p>

      </div>


      {onRemove && (
        <button
          type="button"
          aria-label={
            hasError
              ? `Remove failed upload ${attachment.file.name}`
              : `Remove ${attachment.file.name}`
          }
          title={
            hasError
              ? "Remove failed upload"
              : "Remove document"
          }
          disabled={
            disabled ||
            isUploading
          }
          onClick={() =>
            onRemove(attachment.localId)
          }
          className="
            flex
            h-8
            w-8
            shrink-0
            items-center
            justify-center
            rounded-lg
            text-slate-400
            transition
            hover:bg-white
            hover:text-slate-700
            disabled:cursor-not-allowed
            disabled:opacity-40
          "
        >
          {hasError ? (
            <RotateCcw size={16} />
          ) : (
            <X size={16} />
          )}
        </button>
      )}

    </div>
  );
}


/* =========================================================
   INPUT TOOL BUTTON PROPS
========================================================= */

interface InputToolButtonProps {
  label: string;

  disabled: boolean;

  comingSoon?: boolean;

  onClick?: () => void;

  children: React.ReactNode;
}


/* =========================================================
   INPUT TOOL BUTTON
========================================================= */

function InputToolButton({
  label,
  disabled,
  comingSoon = false,
  onClick,
  children,
}: InputToolButtonProps) {
  return (
    <button
      type="button"
      aria-label={label}
      title={
        comingSoon
          ? `${label} — coming next`
          : label
      }
      disabled={disabled}
      onClick={onClick}
      className="
        rounded-xl
        p-3
        text-slate-500
        transition
        hover:bg-slate-100
        hover:text-slate-800
        disabled:cursor-not-allowed
        disabled:opacity-40
      "
    >
      {children}
    </button>
  );
}
