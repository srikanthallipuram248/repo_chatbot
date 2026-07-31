import {
  Check,
  Copy,
  Globe,
  ThumbsDown,
  ThumbsUp,
} from "lucide-react";
import { useState } from "react";

import type { ChatMessage } from "@/types/chat.types";

interface ResponseFooterProps {
  message: ChatMessage;

  onSearchMore?: (question: string) => void;

  onLike?: (message: ChatMessage) => void;

  onDislike?: (message: ChatMessage) => void;
}

export default function ResponseFooter({
  message,
  onSearchMore,
  onLike,
  onDislike,
}: ResponseFooterProps) {
  const [copied, setCopied] = useState(false);

  const handleCopy = async () => {
    if (!message.content) return;

    try {
      await navigator.clipboard.writeText(message.content);

      setCopied(true);

      window.setTimeout(() => {
        setCopied(false);
      }, 1800);
    } catch {
      // Clipboard unavailable
    }
  };

  return (
    <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">

      {/* Left */}

      <div className="flex flex-wrap items-center gap-2">

        <ActionButton
          title={copied ? "Copied" : "Copy"}
          onClick={() => void handleCopy()}
          active={copied}
        >
          {copied ? <Check size={16} /> : <Copy size={16} />}
          {copied ? "Copied" : "Copy"}
        </ActionButton>

        <ActionButton
          title="Helpful"
          onClick={() => onLike?.(message)}
        >
          <ThumbsUp size={16} />
          Helpful
        </ActionButton>

        <ActionButton
          title="Not Helpful"
          onClick={() => onDislike?.(message)}
        >
          <ThumbsDown size={16} />
          Not Helpful
        </ActionButton>

      </div>

      {/* Right */}

      {message.actions?.includes("search_web") &&
        message.originalQuestion &&
        onSearchMore && (
          <button
            type="button"
            onClick={() =>
              onSearchMore(message.originalQuestion!)
            }
            className="
              inline-flex
              items-center
              gap-2
              rounded-lg
              bg-blue-600
              px-4
              py-2
              text-sm
              font-medium
              text-white
              transition-colors
              hover:bg-blue-700
            "
          >
            <Globe size={16} />
            Search Web
          </button>
        )}
    </div>
  );
}

/* ====================================================== */

interface ActionButtonProps {
  children: React.ReactNode;

  title: string;

  onClick: () => void;

  active?: boolean;
}

function ActionButton({
  children,
  title,
  onClick,
  active = false,
}: ActionButtonProps) {
  return (
    <button
      type="button"
      title={title}
      onClick={onClick}
      className={[
        "inline-flex",
        "items-center",
        "gap-2",
        "rounded-lg",
        "border",
        "px-3",
        "py-2",
        "text-sm",
        "font-medium",
        "transition-colors",
        active
          ? "border-emerald-200 bg-emerald-50 text-emerald-700"
          : "border-slate-200 bg-white text-slate-600 hover:bg-slate-50 hover:border-slate-300 hover:text-slate-900",
      ].join(" ")}
    >
      {children}
    </button>
  );
}