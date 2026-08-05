import { useState } from "react";

import type {
  ChatMessage,
  ChatVisualization,
  ChatSource,
} from "@/types/chat.types";

import ResponseHeader from "../ResponseHeader";
import ResponseFooter from "../ResponseFooter";
import SectionRenderer from "../SectionRenderer";

import SummaryCard from "../sections/SummaryCard";
import MetricsGrid from "../sections/MetricsGrid";
import InsightList from "../sections/InsightList";
import VisualizationCard from "../sections/VisualizationCard";
import SuggestedQuestions from "../sections/SuggestedQuestions";
import SourceSection from "../sections/SourceSection";

import DocumentPreviewModal from "../DocumentPreviewModal";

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

export default function DefaultRenderer({
  message,
  onSearchMore,
  onLike,
  onDislike,
  onOpenVisualization,
  onQuestionClick,
}: Props) {
  const [previewSource, setPreviewSource] =
    useState<ChatSource | null>(null);

  return (
    <>
      <div className="mx-auto w-full max-w-5xl">
        <div
          className="
            overflow-hidden
            rounded-[28px]
            border
            border-slate-200
            bg-white
            shadow-lg
          "
        >
          {/* =====================================================
              Header
          ===================================================== */}

          <div className="border-b border-slate-100 px-8 py-6">
            <ResponseHeader
              message={message}
            />
          </div>

          {/* =====================================================
              Summary
          ===================================================== */}

          {message.summary && (
            <div className="px-8 pt-8">
              <SummaryCard
                summary={message.summary}
              />
            </div>
          )}

          {/* =====================================================
              Metrics
          ===================================================== */}

          {message.metrics &&
            message.metrics.length > 0 && (
              <div className="px-8 pt-2">
                <MetricsGrid
                  metrics={message.metrics}
                />
              </div>
            )}

          {/* =====================================================
              Main AI Response
          ===================================================== */}

          <div className="px-8 py-8">
            <SectionRenderer
              message={message}
            />
          </div>

          {/* =====================================================
              Insights
          ===================================================== */}

          {message.insights &&
            message.insights.length > 0 && (
              <div className="border-t border-slate-100 px-8 py-8">
                <InsightList
                  insights={
                    message.insights
                  }
                />
              </div>
            )}

          {/* =====================================================
              Visualization
          ===================================================== */}

          {message.visualization && (
            <div className="border-t border-slate-100 px-8 py-8">
              <VisualizationCard
                chartType={
                  message.visualization.type
                }
                title={
                  message.visualization
                    .title ??
                  "Visualization"
                }
                description={
                  message.visualization
                    .subtitle ??
                  "Interactive visualization generated from AI analysis."
                }
                onOpen={() =>
                  onOpenVisualization?.(
                    message.visualization!,
                  )
                }
              />
            </div>
          )}

          {/* =====================================================
              Suggested Questions
          ===================================================== */}

          {message.suggestedQuestions &&
            message.suggestedQuestions.length >
              0 && (
              <div className="border-t border-slate-100 px-8 py-8">
                <SuggestedQuestions
                  questions={
                    message.suggestedQuestions
                  }
                  onQuestionClick={(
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
              </div>
            )}

          {/* =====================================================
              Supporting Sources
          ===================================================== */}

          {message.sources &&
            message.sources.length > 0 && (
              <div className="border-t border-slate-100 px-8 py-8">
                <SourceSection
                  sources={message.sources}
                  onPreview={
                    setPreviewSource
                  }
                />
              </div>
            )}

          {/* =====================================================
              Footer
          ===================================================== */}

          <div className="border-t border-slate-100 px-8 py-5">
            <ResponseFooter
              message={message}
              onSearchMore={
                onSearchMore
              }
              onLike={onLike}
              onDislike={onDislike}
            />
          </div>
        </div>
      </div>

      {/* =====================================================
          Document Preview Modal
      ===================================================== */}

      <DocumentPreviewModal
        source={previewSource}
        open={previewSource !== null}
        onClose={() =>
          setPreviewSource(null)
        }
      />
    </>
  );
}