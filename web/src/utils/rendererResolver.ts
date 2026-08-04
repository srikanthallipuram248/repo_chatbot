import type {
  ChatMessage,
} from "@/types/chat.types";

export type RendererType =
  | "default"
  | "repository"
  | "sql"
  | "document"
  | "image"
  | "dashboard";

export function resolveRenderer(
  message: ChatMessage,
): RendererType {

  if (
    message.messageType === "repository"
  ) {
    return "repository";
  }

  switch (message.response_type) {

    case "repository":
      return "repository";

    case "sql":
      return "sql";

    case "document":
      return "document";

    case "image":
      return "image";

    case "dashboard":
      return "dashboard";

    default:
      return "default";
  }
}