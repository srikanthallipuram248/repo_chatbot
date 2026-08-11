import type {
  ChatMessage,
  ChatVisualization,
} from "@/types/chat.types";

import DefaultRenderer from "./DefaultRenderer";
import RepositoryAnalysisCard from "../RepositoryAnalysisCard";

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
  /*
   * Repository data is supplied dynamically by the backend.
   *
   * Do NOT depend on message.messageType here.
   * AIResponseBuilder already selected this renderer because
   * message.response_type === "repository".
   */

  if (message.repository) {
    const repository =
      message.repository;

    return (
      <RepositoryAnalysisCard
        repositoryId={
          repository.repositoryId
        }
        repositoryName={
          repository.repositoryName
        }
        sourceType={
          repository.sourceType
        }
        status={
          repository.status
        }
        progress={
          repository.progress
        }
        message={
          repository.message
        }
        dashboard={
          repository.dashboard
        }
        onPromptClick={(
          question,
        ) => {
          onQuestionClick?.(
            question,
          );

          onSearchMore?.(
            question,
          );
        }}
      />
    );
  }

  /*
   * Safety fallback.
   *
   * If the backend says this is a repository response but
   * repository metadata has not arrived yet, don't break the
   * chat UI.
   */

  return (
    <DefaultRenderer
      message={message}
      onSearchMore={
        onSearchMore
      }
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