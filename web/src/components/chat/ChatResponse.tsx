import type {
  ChatMessage,
  ChatVisualization,
} from "@/types/chat.types";

import type {
  RepositoryDashboardResponse,
} from "@/api/repositoryApi";

import RepositoryAnalysisCard from "./RepositoryAnalysisCard";
import AIResponseBuilder from "./AIResponseBuilder";

interface ChatResponseProps {
  message: ChatMessage;

  onRepositoryPrompt?: (
    prompt: string,
  ) => void;

  onOpenRepositoryDashboard?: (
    dashboard: RepositoryDashboardResponse,
  ) => void;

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

export default function ChatResponse({
  message,
  onRepositoryPrompt,
  onOpenRepositoryDashboard,
  onSearchMore,
  onLike,
  onDislike,
  onOpenVisualization,
  onQuestionClick,
}: ChatResponseProps) {
  /* =========================================================
     Repository Progress Card
  ========================================================= */

  if (
    message.messageType === "repository" &&
    message.repository
  ) {
    return (
      <div className="mx-auto w-full max-w-4xl">
        <RepositoryAnalysisCard
          repositoryId={
            message.repository.repositoryId
          }
          repositoryName={
            message.repository.repositoryName
          }
          sourceType={
            message.repository.sourceType
          }
          status={
            message.repository.status
          }
          progress={
            message.repository.progress
          }
          message={
            message.repository.message
          }
          dashboard={
            message.repository.dashboard
          }
          onPromptClick={
            onRepositoryPrompt
          }
          onOpenDashboard={
            onOpenRepositoryDashboard
          }
        />
      </div>
    );
  }

  /* =========================================================
     AI Response
  ========================================================= */

  return (
    <AIResponseBuilder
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