// src/types/chatMode.types.ts

export const ChatMode = {
  AUTO: "auto",
  AI: "ai",
  WEB: "web",
} as const;

export type ChatMode =
  (typeof ChatMode)[keyof typeof ChatMode];

export const CHAT_MODE_LABELS: Record<ChatMode, string> = {
  [ChatMode.AUTO]: "Document Search",
  [ChatMode.AI]: "AI Mode",
  [ChatMode.WEB]: "Web Search",
};

export const CHAT_MODE_DESCRIPTIONS: Record<ChatMode, string> = {
  [ChatMode.AUTO]:
    "Search uploaded documents only.",

  [ChatMode.AI]:
    "Search uploaded documents first. If no answer is found, use AI.",

  [ChatMode.WEB]:
    "Search uploaded documents first. If no answer is found, search the web.",
};