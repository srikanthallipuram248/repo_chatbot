import React from "react";

export interface RepositoryAnalysisCardProps {
  repositoryName: string;
  sourceType: string;
  status: string;
  progress?: number;
  message?: string;
}

const RepositoryAnalysisCard: React.FC<
  RepositoryAnalysisCardProps
> = ({
  repositoryName,
  sourceType,
  status,
  progress = 0,
  message,
}) => {
  const normalizedStatus = status.toLowerCase();

  const getStatusIcon = () => {
    switch (normalizedStatus) {
      case "queued":
        return "⏳";

      case "cloning":
        return "📥";

      case "indexing":
        return "📚";

      case "embedding":
        return "🧠";

      case "completed":
        return "✅";

      case "failed":
        return "❌";

      default:
        return "🔄";
    }
  };

  const getStatusColor = () => {
    switch (normalizedStatus) {
      case "completed":
        return "#16a34a";

      case "failed":
        return "#dc2626";

      default:
        return "#2563eb";
    }
  };

  return (
    <div
      style={{
        border: "1px solid #e5e7eb",
        borderRadius: 12,
        padding: 16,
        background: "#ffffff",
        maxWidth: 550,
      }}
    >
      <div
        style={{
          fontSize: 18,
          fontWeight: 600,
          marginBottom: 16,
        }}
      >
        📦 Repository Analysis
      </div>

      <div
        style={{
          display: "grid",
          rowGap: 10,
        }}
      >
        <div>
          <strong>Repository</strong>

          <div>{repositoryName}</div>
        </div>

        <div>
          <strong>Source</strong>

          <div>{sourceType}</div>
        </div>

        <div>
          <strong>Status</strong>

          <div
            style={{
              color: getStatusColor(),
              fontWeight: 600,
            }}
          >
            {getStatusIcon()} {status}
          </div>
        </div>

        <div>
          <strong>Progress</strong>

          <div
            style={{
              marginTop: 8,
              width: "100%",
              height: 8,
              background: "#e5e7eb",
              borderRadius: 999,
              overflow: "hidden",
            }}
          >
            <div
              style={{
                width: `${progress}%`,
                height: "100%",
                background: "#2563eb",
                transition: "width 0.3s ease",
              }}
            />
          </div>

          <div
            style={{
              marginTop: 4,
              fontSize: 12,
              color: "#6b7280",
            }}
          >
            {progress}%
          </div>
        </div>

        {message && (
          <div
            style={{
              marginTop: 12,
              color: "#4b5563",
              fontSize: 14,
            }}
          >
            {message}
          </div>
        )}
      </div>
    </div>
  );
};

export default RepositoryAnalysisCard;