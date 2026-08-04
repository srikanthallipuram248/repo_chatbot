import type {
  ChatMessage,
  ChatVisualization,
} from "@/types/chat.types";

import DefaultRenderer from "./DefaultRenderer";

interface Props {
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

  onOpenVisualization?: (
    visualization: ChatVisualization,
  ) => void;

  onQuestionClick?: (
    question: string,
  ) => void;
}

export default function RepositoryRenderer({
  message,
  onSearchMore,
  onLike,
  onDislike,
  onOpenVisualization,
  onQuestionClick,
}: Props) {
  return (
    <DefaultRenderer
      message={message}
      onSearchMore={onSearchMore}
      onLike={onLike}
      onDislike={onDislike}
      onOpenVisualization={
        onOpenVisualization
      }
      onQuestionClick={
        onQuestionClick
      }
    />
  );
}