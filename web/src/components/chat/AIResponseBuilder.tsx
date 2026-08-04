import type {
  ChatMessage,
  ChatVisualization,
} from "@/types/chat.types";

import DefaultRenderer from "./renderers/DefaultRenderer";
import RepositoryRenderer from "./renderers/RepositoryRenderer";
import SqlRenderer from "./renderers/SqlRenderer";
import DocumentRenderer from "./renderers/DocumentRenderer";
import ImageRenderer from "./renderers/ImageRenderer";
import DashboardRenderer from "./renderers/DashboardRenderer";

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

export default function AIResponseBuilder({
  message,
  onSearchMore,
  onLike,
  onDislike,
  onOpenVisualization,
  onQuestionClick,
}: Props) {
  const commonProps = {
    message,
    onSearchMore,
    onLike,
    onDislike,
    onOpenVisualization,
    onQuestionClick,
  };

  switch (message.response_type) {
    case "repository":
      return (
        <RepositoryRenderer
          {...commonProps}
        />
      );

    case "sql":
      return (
        <SqlRenderer
          {...commonProps}
        />
      );

    case "document":
      return (
        <DocumentRenderer
          {...commonProps}
        />
      );

    case "image":
      return (
        <ImageRenderer
          {...commonProps}
        />
      );

    case "dashboard":
      return (
        <DashboardRenderer
          {...commonProps}
        />
      );

    default:
      return (
        <DefaultRenderer
          {...commonProps}
        />
      );
  }
}