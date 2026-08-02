import {
  Box,
  Button,
  Chip,
  LinearProgress,
  Paper,
  Stack,
  Typography,
} from "@mui/material";

import { useNavigate } from "react-router-dom";

import GitHubIcon from "@mui/icons-material/GitHub";
import CloudUploadOutlinedIcon from "@mui/icons-material/CloudUploadOutlined";
import CheckCircleOutlinedIcon from "@mui/icons-material/CheckCircleOutlined";
import ErrorOutlinedIcon from "@mui/icons-material/ErrorOutlined";
import AutorenewIcon from "@mui/icons-material/Autorenew";
import VisibilityOutlinedIcon from "@mui/icons-material/VisibilityOutlined";

import type {
  RepositoryDashboardResponse,
} from "@/api/repositoryApi";

export interface RepositoryAnalysisCardProps {

  repositoryId: string;

  repositoryName: string;

  sourceType: string;

  status: string;

  progress?: number;

  message?: string;

  onPromptClick?: (
      prompt: string
  ) => void;

  dashboard?: RepositoryDashboardResponse;

  onOpenDashboard?: (
      dashboard: RepositoryDashboardResponse
  ) => void;
}

export default function RepositoryAnalysisCard({
  repositoryId,
  repositoryName,
  sourceType,
  status,
  progress = 0,
  message,
  onPromptClick,
  dashboard,
  onOpenDashboard,
}: RepositoryAnalysisCardProps) {

  const navigate = useNavigate();

  const normalizedStatus = status.toLowerCase();

  const getStatusColor = () => {
    switch (normalizedStatus) {
      case "completed":
        return "success";

      case "failed":
        return "error";

      default:
        return "primary";
    }
  };

  const getStatusIcon = () => {
    switch (normalizedStatus) {
      case "completed":
        return <CheckCircleOutlinedIcon />;

      case "failed":
        return <ErrorOutlinedIcon />;

      default:
        return <AutorenewIcon />;
    }
  };

  const getSourceIcon = () => {
    switch (sourceType.toLowerCase()) {
      case "github":
        return <GitHubIcon />;

      default:
        return <CloudUploadOutlinedIcon />;
    }
  };

  return (
    <Paper
      elevation={0}
      sx={{
        borderRadius: 3,
        border: "1px solid",
        borderColor: "divider",
        p: 3,
      }}
    >
      <Stack spacing={3}>

        {/* ===================================================== */}
        {/* Header */}
        {/* ===================================================== */}

        <Stack
          direction="row"
          sx={{
            justifyContent: "space-between",
            alignItems: "center",
          }}
        >
          <Stack
            direction="row"
            spacing={2}
            sx={{
              alignItems: "center",
            }}
          >
            {getSourceIcon()}

            <Box>
              <Typography
                variant="h6"
                sx={{
                  fontWeight: 700,
                }}
              >
                Repository Analysis
              </Typography>

              <Typography
                variant="body2"
                color="text.secondary"
              >
                {repositoryName}
              </Typography>
            </Box>
          </Stack>

          <Chip
            icon={getStatusIcon()}
            label={status}
            color={getStatusColor() as any}
          />
        </Stack>

        {/* ===================================================== */}
        {/* Progress */}
        {/* ===================================================== */}

        <Box>

          <Stack
          direction="row"
          sx={{
            justifyContent: "space-between",
            alignItems: "center",
          }}
        >
            <Typography variant="body2">
              Analysis Progress
            </Typography>

            <Typography variant="body2">
              {progress}%
            </Typography>

          </Stack>

          <LinearProgress
            variant="determinate"
            value={progress}
            sx={{
              height: 10,
              borderRadius: 10,
            }}
          />

        </Box>

        {/* ===================================================== */}
        {/* Current Step */}
        {/* ===================================================== */}

        {message && (
          <Typography
            variant="body2"
            color="text.secondary"
          >
            {message}
          </Typography>
        )}

        {/* ===================================================== */}
        {/* Completed Summary */}
        {/* ===================================================== */}

        {normalizedStatus === "completed" && (

          <Stack spacing={2}>

            <Paper
              variant="outlined"
              sx={{
                p: 2,
                bgcolor: "#fafafa",
              }}
            >

              <Typography
                variant="subtitle2"
                gutterBottom
                sx={{
                  fontWeight: 700,
                }}
              >
                🎉 Repository Indexed Successfully
              </Typography>

              <Typography
                variant="body2"
                color="text.secondary"
                sx={{ mb: 2 }}
              >
                You can now ask questions about this repository
                directly in chat or open the visual dashboard.
              </Typography>

              {dashboard?.summary && (

                <Box
                  sx={{
                    mb: 2,
                  }}
                >

                  <Typography
                    variant="h6"
                    gutterBottom
                    sx={{
                      fontWeight: 700,
                    }}
                  >
                    AI Summary
                  </Typography>

                  <Typography
                    variant="body2"
                    color="text.secondary"
                  >
                    {dashboard.summary}
                  </Typography>

                </Box>

              )}

              <Stack
                direction="row"
                spacing={1}
                useFlexGap
                sx={{
                  flexWrap: "wrap",
                }}
              >

                <Chip
                  color="primary"
                  label={`Files : ${
                    dashboard?.files?.count ?? 0
                  }`}
                />

                <Chip
                  color="secondary"
                  label={`Languages : ${
                    Object.keys(
                      dashboard?.languages ?? {}
                    ).length
                  }`}
                />

                <Chip
                  color="info"
                  label={`Frameworks : ${
                    Object.keys(
                      dashboard?.frameworks ?? {}
                    ).length
                  }`}
                />

                {dashboard?.health?.score !== undefined && (

                  <Chip
                    color="success"
                    label={`Health : ${dashboard.health.score}%`}
                  />

                )}

              </Stack>

              <Box
                sx={{
                  mt: 3,
                }}
              >
                <Typography
                  variant="subtitle2"
                  sx={{
                    fontWeight: 700,
                    mb: 1,
                  }}
                >
                  Try asking:
                </Typography>

                <Stack
                  direction="row"
                  spacing={1}
                  useFlexGap
                  sx={{
                    flexWrap: "wrap",
                  }}
                >
                  <Chip
                      clickable
                      label="Explain project architecture"
                      onClick={() =>
                          onPromptClick?.(
                              "Explain the complete project architecture."
                          )
                      }
                  />

                  <Chip
                      clickable
                      label="Show folder structure"
                      onClick={() =>
                          onPromptClick?.(
                              "Show the complete folder structure."
                          )
                      }
                  />

                  <Chip
                      clickable
                      label="List APIs"
                      onClick={() =>
                          onPromptClick?.(
                              "List all REST APIs in this repository."
                          )
                      }
                  />

                  <Chip
                      clickable
                      label="Authentication flow"
                      onClick={() =>
                          onPromptClick?.(
                              "Explain the authentication flow."
                          )
                      }
                  />

                  <Chip
                      clickable
                      label="Database schema"
                      onClick={() =>
                          onPromptClick?.(
                              "Explain the database schema."
                          )
                      }
                  />

                  <Chip
                      clickable
                      label="Find main entry point"
                      onClick={() =>
                          onPromptClick?.(
                              "Find the application's main entry point."
                          )
                      }
                  />
                </Stack>
              </Box>

            </Paper>

            <Button
                variant="contained"
                fullWidth
                startIcon={<VisibilityOutlinedIcon />}
                onClick={() => {

                    if (
                        dashboard &&
                        onOpenDashboard
                    ) {

                        onOpenDashboard(
                            dashboard
                        );

                        return;
                    }

                    navigate(
                        `/repositories/${repositoryId}`
                    );

                }}
            >
                View Repository Dashboard
            </Button>

            <Typography
              variant="caption"
              color="text.secondary"
              align="center"
            >
              Continue chatting normally. The AI can now answer
              repository questions, document questions, and
              general questions in the same conversation.
            </Typography>

          </Stack>

        )}

      </Stack>
    </Paper>
  );
}