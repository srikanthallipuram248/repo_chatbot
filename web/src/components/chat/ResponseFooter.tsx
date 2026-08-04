import {
  Check,
  Copy,
  Globe,
  MoreVertical,
  FileText,
  Download,
  Volume2,
  RotateCcw,
  Bookmark,
  Share2,
  BarChart3,
  ThumbsDown,
  ThumbsUp,
} from "lucide-react";
import { useState } from "react";

import { useSpeech } from "@/hooks/useSpeech";

import type { ChatMessage } from "@/types/chat.types";

interface ResponseFooterProps {
  message: ChatMessage;

  onSearchMore?: (
    question: string,
  ) => void;

  onLike?: (
    message: ChatMessage,
  ) => void;

  onDislike?: (
    message: ChatMessage,
  ) => void;
}

export default function ResponseFooter({
  message,
  onSearchMore,
  onLike,
  onDislike,
}: ResponseFooterProps) {

  const {
    speak,
    stop,
    isSpeaking,
  } = useSpeech();

  const [copied, setCopied] =
    useState(false);

  const [menuOpen, setMenuOpen] =
    useState(false);

  const handleCopy = async () => {
    if (!message.content) {
      return;
    }

    try {
      await navigator.clipboard.writeText(
        message.content,
      );

      setCopied(true);

      window.setTimeout(() => {
        setCopied(false);
      }, 1800);
    } catch {
      // ignore
    }
  };

  return (
    <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">

      {/* Left */}

      <div className="flex flex-wrap items-center gap-2">

        <ActionButton
          title={
            copied ? "Copied" : "Copy"
          }
          active={copied}
          onClick={() => {
            void handleCopy();
          }}
        >
          {copied ? (
            <Check size={16} />
          ) : (
            <Copy size={16} />
          )}

          {copied
            ? "Copied"
            : "Copy"}
        </ActionButton>

        <ActionButton
          title="Helpful"
          onClick={() =>
            onLike?.(message)
          }
        >
          <ThumbsUp size={16} />
          Helpful
        </ActionButton>

        <ActionButton
          title="Not Helpful"
          onClick={() =>
            onDislike?.(message)
          }
        >
          <ThumbsDown size={16} />
          Not Helpful
        </ActionButton>

      </div>

      {/* Right */}

      <div className="relative flex items-center gap-2">

        {message.actions?.includes(
          "search_web",
        ) &&
          message.originalQuestion &&
          onSearchMore && (
            <button
              type="button"
              onClick={() =>
                onSearchMore(
                  message.originalQuestion!,
                )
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
                hover:bg-blue-700
              "
            >
              <Globe size={16} />
              Search Web
            </button>
          )}

        <button
          type="button"
          onClick={() =>
            setMenuOpen(
              !menuOpen,
            )
          }
          className="
            rounded-lg
            border
            border-slate-200
            bg-white
            p-2
            transition
            hover:bg-slate-100
          "
        >
          <MoreVertical size={18} />
        </button>

        {menuOpen && (
          <>
            <div
              className="fixed inset-0 z-40"
              onClick={() =>
                setMenuOpen(false)
              }
            />

            <div
              className="
                absolute
                bottom-12
                right-0
                z-50
                w-64
                rounded-2xl
                border
                border-slate-200
                bg-white
                py-2
                shadow-2xl
              "
            >
              <MenuItem
                icon={<Copy size={16} />}
                label="Copy"
                onClick={() => {
                  setMenuOpen(false);
                  void handleCopy();
                }}
              />

              <MenuItem
                icon={
                  <FileText size={16} />
                }
                label="Export PDF"
              />

              <MenuItem
                icon={
                  <Download size={16} />
                }
                label="Export Word"
              />

              <MenuItem
                icon={
                  <BarChart3 size={16} />
                }
                label="View Visualization"
              />

              <MenuItem
                icon={<Volume2 size={16} />}
                label={
                  isSpeaking
                    ? "Stop Reading"
                    : "Read Aloud"
                }
                onClick={() => {
                  setMenuOpen(false);

                  if (isSpeaking) {
                    stop();
                    return;
                  }

                  void speak(message.content);
                }}
              />

              <MenuItem
                icon={
                  <RotateCcw size={16} />
                }
                label="Regenerate"
              />

              <MenuItem
                icon={
                  <Bookmark size={16} />
                }
                label="Save"
              />

              <MenuItem
                icon={
                  <Share2 size={16} />
                }
                label="Share"
              />
            </div>
          </>
        )}

      </div>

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
        "transition-all",
        active
          ? "border-emerald-200 bg-emerald-50 text-emerald-700"
          : "border-slate-200 bg-white text-slate-600 hover:border-slate-300 hover:bg-slate-50 hover:text-slate-900",
      ].join(" ")}
    >
      {children}
    </button>
  );
}

/* ====================================================== */

interface MenuItemProps {
  icon: React.ReactNode;

  label: string;

  onClick?: () => void;
}

function MenuItem({
  icon,
  label,
  onClick,
}: MenuItemProps) {
  return (
    <button
      type="button"
      onClick={onClick}
      className="
        flex
        w-full
        items-center
        gap-3
        px-4
        py-3
        text-sm
        text-slate-700
        transition-colors
        hover:bg-violet-50
        hover:text-violet-700
      "
    >
      <span className="text-slate-500">
        {icon}
      </span>

      <span>{label}</span>
    </button>
  );
}