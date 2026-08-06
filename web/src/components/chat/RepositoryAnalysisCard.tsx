import {
  Avatar,
  Box,
  Button,
  Card,
  CardContent,
  Chip,
  Divider,
  Grid,
  LinearProgress,
  Paper,
  Stack,
  Typography,
} from "@mui/material";

import { useNavigate } from "react-router-dom";

import GitHubIcon from "@mui/icons-material/GitHub";
import CloudUploadRoundedIcon from "@mui/icons-material/CloudUploadRounded";
import CheckCircleRoundedIcon from "@mui/icons-material/CheckCircleRounded";
import ErrorRoundedIcon from "@mui/icons-material/ErrorRounded";
import AutorenewRoundedIcon from "@mui/icons-material/AutorenewRounded";
import SmartToyRoundedIcon from "@mui/icons-material/SmartToyRounded";
import VisibilityRoundedIcon from "@mui/icons-material/VisibilityRounded";
import AutoAwesomeRoundedIcon from "@mui/icons-material/AutoAwesomeRounded";
import FolderRoundedIcon from "@mui/icons-material/FolderRounded";
import CodeRoundedIcon from "@mui/icons-material/CodeRounded";
import LayersRoundedIcon from "@mui/icons-material/LayersRounded";
import ArrowForwardRoundedIcon from "@mui/icons-material/ArrowForwardRounded";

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

  dashboard?: RepositoryDashboardResponse;

  onPromptClick?: (
    prompt: string,
  ) => void;

  onOpenDashboard?: (
    dashboard: RepositoryDashboardResponse,
  ) => void;
}

const providerColors: Record<
  string,
  string
> = {
  github: "#24292F",
  gitlab: "#FC6D26",
  bitbucket: "#0052CC",
  azure: "#0078D4",
};

const gradients: Record<
  string,
  string
> = {
  primary:
    "linear-gradient(135deg,#7C3AED,#4F46E5)",

  success:
    "linear-gradient(135deg,#10B981,#059669)",

  info:
    "linear-gradient(135deg,#06B6D4,#3B82F6)",

  warning:
    "linear-gradient(135deg,#F59E0B,#FB7185)",
};

function getProviderColor(
  provider: string,
) {
  return (
    providerColors[
      provider.toLowerCase()
    ] ?? "#2563EB"
  );
}

function getSourceIcon(
  source: string,
) {
  switch (
    source.toLowerCase()
  ) {
    case "github":
      return <GitHubIcon />;

    default:
      return (
        <CloudUploadRoundedIcon />
      );
  }
}

function getStatusIcon(
  status: string,
) {
  switch (
    status.toLowerCase()
  ) {
    case "completed":
      return (
        <CheckCircleRoundedIcon />
      );

    case "failed":
      return (
        <ErrorRoundedIcon />
      );

    default:
      return (
        <AutorenewRoundedIcon />
      );
  }
}

type StatusColor =
    | "primary"
    | "success"
    | "error";

function getStatusColor(
    status: string,
): StatusColor {
  switch (
    status.toLowerCase()
  ) {
    case "completed":
      return "success";

    case "failed":
      return "error";

    default:
      return "primary";
  }
}

export default function RepositoryAnalysisCard({
  repositoryId,
  repositoryName,
  sourceType,
  status,
  progress = 0,
  message,
  dashboard,
  onPromptClick,
  onOpenDashboard,
}: RepositoryAnalysisCardProps) {
  const navigate = useNavigate();

  const providerColor =
    getProviderColor(sourceType);

  const statusColor =
    getStatusColor(status);

  const completed =
    status.toLowerCase() ===
    "completed";

  return (
    <Card
      elevation={0}
      sx={{
        borderRadius: 6,
        overflow: "hidden",
        border:
          "1px solid rgba(226,232,240,.9)",

        background:
          "linear-gradient(180deg,#FFFFFF 0%,#FCFCFF 100%)",

        boxShadow:
          "0 20px 50px rgba(15,23,42,.08)",

        transition: ".25s",

        "&:hover": {
          transform: "translateY(-4px)",

          boxShadow:
            "0 28px 60px rgba(15,23,42,.12)",
        },
      }}
    >
      {/* Top Gradient */}

      <Box
        sx={{
          height: 5,
          background:
            gradients.primary,
        }}
      />

      <CardContent
        sx={{
          p: 4,
        }}
      >
        <Stack spacing={4}>
          {/* Repository Header */}

          <Stack
            direction="row"
            justifyContent="space-between"
            alignItems="center"
          >
            <Stack
              direction="row"
              spacing={2.5}
              alignItems="center"
            >
              <Avatar
                sx={{
                  width: 64,
                  height: 64,

                  bgcolor:
                    providerColor,

                  boxShadow:
                    "0 12px 28px rgba(0,0,0,.15)",
                }}
              >
                {getSourceIcon(
                  sourceType,
                )}
              </Avatar>

              <Box>
                <Typography
                  variant="h5"
                  fontWeight={800}
                >
                  {repositoryName}
                </Typography>

                <Typography
                  variant="body2"
                  color="text.secondary"
                  sx={{
                    mt: .5,
                  }}
                >
                  AI Repository Analysis
                </Typography>

                <Stack
                  direction="row"
                  spacing={1}
                  mt={2}
                  flexWrap="wrap"
                >
                  <Chip
                    label={sourceType}
                    size="small"
                    sx={{
                      bgcolor:
                        `${providerColor}15`,
                      color:
                        providerColor,
                      fontWeight: 700,
                      textTransform:
                        "capitalize",
                    }}
                  />

                  <Chip
                    size="small"
                    color={statusColor}
                    icon={getStatusIcon(
                      status,
                    )}
                    label={status}
                  />

                  {completed && (
                    <Chip
                      size="small"
                      icon={
                        <AutoAwesomeRoundedIcon />
                      }
                      label="AI Ready"
                      sx={{
                        color: "#fff",

                        fontWeight: 700,

                        background:
                          gradients.success,
                      }}
                    />
                  )}
                </Stack>
              </Box>
            </Stack>

            <Button
              disabled={!completed}
              variant="contained"
              startIcon={
                <VisibilityRoundedIcon />
              }
              onClick={() => {
                if (
                  dashboard &&
                  onOpenDashboard
                ) {
                  onOpenDashboard(
                    dashboard,
                  );
                  return;
                }

                navigate(
                  `/repositories/${repositoryId}`,
                );
              }}
              sx={{
                px: 3.5,

                height: 48,

                borderRadius: 3,

                fontWeight: 700,

                background:
                  gradients.primary,

                boxShadow:
                  "0 12px 30px rgba(124,58,237,.35)",

                "&:hover": {
                  background:
                    gradients.primary,

                  transform:
                    "translateY(-2px)",
                },
              }}
            >
              Open Dashboard
            </Button>
          </Stack>

          {/* Progress */}

          <Paper
            elevation={0}
            sx={{
              p: 3,

              borderRadius: 4,

              bgcolor: "#F8FAFC",

              border:
                "1px solid #E2E8F0",
            }}
          >
            <Stack spacing={2}>
              <Stack
                direction="row"
                justifyContent="space-between"
              >
                <Typography
                  fontWeight={700}
                >
                  Repository Analysis
                </Typography>

                <Typography
                  fontWeight={700}
                  color="primary"
                >
                  {progress}%
                </Typography>
              </Stack>

              <LinearProgress
                variant="determinate"
                value={progress}
                sx={{
                  height: 12,

                  borderRadius: 999,

                  bgcolor:
                    "#E2E8F0",

                  "& .MuiLinearProgress-bar":
                    {
                      borderRadius: 999,

                      background:
                        gradients.primary,
                    },
                }}
              />

              <Typography
                variant="body2"
                color="text.secondary"
              >
                {message ??
                  "Repository indexing completed successfully."}
              </Typography>
            </Stack>
          </Paper>
                    {/* ============================================
              AI Summary
          ============================================ */}

          <Paper
            elevation={0}
            sx={{
              p: 3,
              borderRadius: 4,
              background:
                "linear-gradient(135deg,#F8FAFF,#EEF4FF)",
              border: "1px solid #DCE7FF",
            }}
          >
            <Stack
              direction={{
                xs: "column",
                md: "row",
              }}
              spacing={3}
              alignItems="center"
            >
              <Box flex={1}>
                <Stack
                  direction="row"
                  spacing={1}
                  alignItems="center"
                  mb={2}
                >
                  <AutoAwesomeRoundedIcon
                    sx={{
                      color: "#7C3AED",
                    }}
                  />

                  <Typography
                    variant="h6"
                    fontWeight={700}
                  >
                    AI Repository Summary
                  </Typography>
                </Stack>

                <Typography
                  color="text.secondary"
                  sx={{
                    lineHeight: 1.8,
                  }}
                >
                  {completed
                    ? (
                        dashboard?.summary ??
                        "Repository indexed successfully."
                      )
                    : "Repository is currently being analyzed. AI summary will appear after indexing completes."}
                </Typography>
              </Box>

              <Avatar
                sx={{
                  width: 90,
                  height: 90,
                  bgcolor: "#EEF2FF",
                }}
              >
                <SmartToyRoundedIcon
                  sx={{
                    fontSize: 42,
                    color: "#4F46E5",
                  }}
                />
              </Avatar>
            </Stack>
          </Paper>

          {/* ============================================
                Repository Statistics
          ============================================ */}

          <Grid
            container
            spacing={2}
          >
            <Grid
              item
              xs={12}
              sm={6}
              md={3}
            >
              <Paper
                elevation={0}
                sx={{
                  p: 3,
                  borderRadius: 4,
                  border:
                    "1px solid #E2E8F0",
                  textAlign: "center",
                  transition: ".25s",

                  "&:hover": {
                    transform:
                      "translateY(-4px)",
                  },
                }}
              >
                <Avatar
                  sx={{
                    mx: "auto",
                    mb: 2,
                    bgcolor: "#DBEAFE",
                  }}
                >
                  <FolderRoundedIcon
                    color="primary"
                  />
                </Avatar>

                <Typography
                  variant="h4"
                  fontWeight={800}
                >
                  {dashboard?.statistics?.total_files ?? 0}
                </Typography>

                <Typography
                  color="text.secondary"
                >
                  Files
                </Typography>
              </Paper>
            </Grid>

            <Grid
              item
              xs={12}
              sm={6}
              md={3}
            >
              <Paper
                elevation={0}
                sx={{
                  p: 3,
                  borderRadius: 4,
                  border:
                    "1px solid #E2E8F0",
                  textAlign: "center",
                }}
              >
                <Avatar
                  sx={{
                    mx: "auto",
                    mb: 2,
                    bgcolor: "#DCFCE7",
                  }}
                >
                  <CodeRoundedIcon
                    sx={{
                      color: "#16A34A",
                    }}
                  />
                </Avatar>

                <Typography
                  variant="h4"
                  fontWeight={800}
                >
                  {dashboard?.languages?.total_languages ?? 0}
                </Typography>

                <Typography
                  color="text.secondary"
                >
                  Languages
                </Typography>
              </Paper>
            </Grid>

            <Grid
              item
              xs={12}
              sm={6}
              md={3}
            >
              <Paper
                elevation={0}
                sx={{
                  p: 3,
                  borderRadius: 4,
                  border:
                    "1px solid #E2E8F0",
                  textAlign: "center",
                }}
              >
                <Avatar
                  sx={{
                    mx: "auto",
                    mb: 2,
                    bgcolor: "#FEF3C7",
                  }}
                >
                  <LayersRoundedIcon
                    sx={{
                      color: "#D97706",
                    }}
                  />
                </Avatar>

                <Typography
                  variant="h4"
                  fontWeight={800}
                >
                  {dashboard?.architecture?.total_directories ?? 0}
                </Typography>

                <Typography
                  color="text.secondary"
                >
                  Modules
                </Typography>
              </Paper>
            </Grid>

            <Grid
              item
              xs={12}
              sm={6}
              md={3}
            >
              <Paper
                elevation={0}
                sx={{
                  p: 3,
                  borderRadius: 4,
                  border:
                    "1px solid #E2E8F0",
                  textAlign: "center",
                }}
              >
                <Avatar
                  sx={{
                    mx: "auto",
                    mb: 2,
                    background:
                      gradients.success,
                  }}
                >
                  <CheckCircleRoundedIcon />
                </Avatar>

                <Typography
                  variant="h4"
                  fontWeight={800}
                >
                  {dashboard?.health
                    ?.health_score ?? 0}
                  %
                </Typography>

                <Typography
                  color="text.secondary"
                >
                  Health Score
                </Typography>
              </Paper>
            </Grid>
          </Grid>
                    {/* ============================================
                Suggested Questions
          ============================================ */}

          <Paper
            elevation={0}
            sx={{
              p: 3,
              borderRadius: 4,
              border: "1px solid #E2E8F0",
              bgcolor: "#FFFFFF",
            }}
          >
            <Stack spacing={2.5}>
              <Stack
                direction="row"
                spacing={1}
                alignItems="center"
              >
                <AutoAwesomeRoundedIcon
                  color="primary"
                />

                <Typography
                  variant="h6"
                  fontWeight={700}
                >
                  Suggested Questions
                </Typography>
              </Stack>

              <Box
                sx={{
                  display: "flex",
                  flexWrap: "wrap",
                  gap: 1.2,
                }}
              >
                {[
                  "Explain Architecture",
                  "List APIs",
                  "Authentication Flow",
                  "Database Design",
                  "Folder Structure",
                  "Security Review",
                  "Dependencies",
                  "Entry Point",
                ].map((prompt) => (
                  <Chip
                    key={prompt}
                    clickable
                    label={prompt}
                    onClick={() =>
                      onPromptClick?.(prompt)
                    }
                    deleteIcon={
                      <ArrowForwardRoundedIcon />
                    }
                    onDelete={() =>
                      onPromptClick?.(prompt)
                    }
                    sx={{
                      borderRadius: 999,
                      px: 1,
                      py: 2.5,
                      bgcolor: "#F8FAFC",
                      border:
                        "1px solid #E2E8F0",
                      fontWeight: 600,
                      transition: ".25s",

                      "&:hover": {
                        bgcolor: "#EEF2FF",
                        borderColor: "#6366F1",
                        color: "#4F46E5",
                        transform:
                          "translateY(-2px)",
                      },
                    }}
                  />
                ))}
              </Box>
            </Stack>
          </Paper>

          <Divider />

          {/* ============================================
                Action Buttons
          ============================================ */}

          <Stack
            direction={{
              xs: "column",
              sm: "row",
            }}
            spacing={2}
          >
            <Button
              fullWidth
              size="large"
              variant="contained"
              startIcon={
                <VisibilityRoundedIcon />
              }
              onClick={() => {
                if (
                  dashboard &&
                  onOpenDashboard
                ) {
                  onOpenDashboard(
                    dashboard,
                  );
                  return;
                }

                navigate(
                  `/repositories/${repositoryId}`,
                );
              }}
              sx={{
                height: 56,
                borderRadius: 3,
                fontWeight: 700,
                fontSize: 15,
                textTransform: "none",

                background:
                  gradients.primary,

                boxShadow:
                  "0 12px 30px rgba(99,102,241,.35)",

                "&:hover": {
                  background:
                    gradients.primary,
                  transform:
                    "translateY(-2px)",
                },
              }}
            >
              Open Repository Dashboard
            </Button>

            <Button
              fullWidth
              size="large"
              variant="outlined"
              startIcon={
                <SmartToyRoundedIcon />
              }
              onClick={() =>
                onPromptClick?.(
                  "Explain this repository in detail.",
                )
              }
              sx={{
                height: 56,
                borderRadius: 3,
                fontWeight: 700,
                fontSize: 15,
                textTransform: "none",

                borderWidth: 2,

                "&:hover": {
                  borderWidth: 2,
                  bgcolor: "#EEF2FF",
                },
              }}
            >
              Ask AI
            </Button>
          </Stack>

          {/* ============================================
                Repository Ready
          ============================================ */}

          <Paper
            elevation={0}
            sx={{
              p: 3,
              borderRadius: 4,
              bgcolor: "#ECFDF5",
              border: "1px solid #BBF7D0",
            }}
          >
            <Stack
              direction="row"
              spacing={2}
              alignItems="center"
            >
              <Avatar
                sx={{
                  bgcolor: "#10B981",
                }}
              >
                <CheckCircleRoundedIcon />
              </Avatar>

              <Box>
                <Typography
                  fontWeight={700}
                >
                  {
                  completed
                      ? "Repository Ready"
                      : "Repository Processing"
                  }
                </Typography>

                <Typography
                  variant="body2"
                  color="text.secondary"
                  mt={0.5}
                >
                  {completed
                    ? "Your repository has been successfully indexed. You can now explore architecture, APIs, dependencies and AI insights."
                    : "Repository indexing is currently running. This page will automatically become fully available after processing finishes."}
                </Typography>
              </Box>
            </Stack>
          </Paper>

        </Stack>
      </CardContent>
    </Card>
  );
}