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
  const isRepositoryMessage =
    message.messageType === "repository" &&
    Boolean(message.repository);

  /* =========================================================
     Repository Response

     IMPORTANT:

     Repository messages contain TWO parts:

     1. AI-generated repository explanation
     2. Repository processing / dashboard card

     We render both.

     Dashboard is NOT opened automatically.
     It opens only from RepositoryAnalysisCard's
     "View Dashboard" button.
  ========================================================= */

  if (isRepositoryMessage && message.repository) {
    return (
      <div className="mx-auto w-full max-w-5xl space-y-4">
        {/* =====================================================
            1. AI GENERATED REPOSITORY ANALYSIS
        ===================================================== */}

        {message.content?.trim() && (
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
        )}

        {/* =====================================================
            2. REPOSITORY STATUS / DASHBOARD CARD
        ===================================================== */}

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
     NORMAL AI RESPONSE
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