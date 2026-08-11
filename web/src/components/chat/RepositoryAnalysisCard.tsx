import { useMemo } from "react";

import {
  Avatar,
  Box,
  Card,
  CardContent,
  Chip,
  CircularProgress,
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
import AutoAwesomeRoundedIcon from "@mui/icons-material/AutoAwesomeRounded";
import FolderRoundedIcon from "@mui/icons-material/FolderRounded";
import CodeRoundedIcon from "@mui/icons-material/CodeRounded";
import LayersRoundedIcon from "@mui/icons-material/LayersRounded";
import ArrowForwardRoundedIcon from "@mui/icons-material/ArrowForwardRounded";
import SmartToyRoundedIcon from "@mui/icons-material/SmartToyRounded";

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

  dashboard?: RepositoryDashboardResponse | null;

  onPromptClick?: (
    prompt: string,
  ) => void;

  onOpenDashboard?: (
    dashboard: RepositoryDashboardResponse,
  ) => void;
}

const providerColors: Record<string, string> = {
  github: "#24292F",
  gitlab: "#FC6D26",
  bitbucket: "#0052CC",
  azure: "#0078D4",
};

const gradients = {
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
): string {
  return (
    providerColors[
      provider.toLowerCase()
    ] ?? "#2563EB"
  );
}

function getSourceIcon(
  source: string,
) {
  switch (source.toLowerCase()) {
    case "github":
      return <GitHubIcon />;

    default:
      return <CloudUploadRoundedIcon />;
  }
}

function getStatusIcon(
  status: string,
) {
  switch (status.toLowerCase()) {
    case "completed":
      return <CheckCircleRoundedIcon />;

    case "failed":
      return <ErrorRoundedIcon />;

    default:
      return <AutorenewRoundedIcon />;
  }
}

function getStatusColor(
  status: string,
):
  | "primary"
  | "success"
  | "error" {
  switch (status.toLowerCase()) {
    case "completed":
      return "success";

    case "failed":
      return "error";

    default:
      return "primary";
  }
}

function normalizeProgress(
  progress: number | undefined,
): number {
  return Math.max(
    0,
    Math.min(
      100,
      Number(progress ?? 0),
    ),
  );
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

  const normalizedStatus =
    status.toLowerCase();

  const normalizedProgress =
    normalizeProgress(progress);

  const completed =
    normalizedStatus === "completed";

  const failed =
    normalizedStatus === "failed";

  const processing =
    !completed && !failed;

  const providerColor =
    getProviderColor(sourceType);

  /*
   * ---------------------------------------------------------
   * Dynamic dashboard values
   * ---------------------------------------------------------
   */

  const statistics =
    dashboard?.statistics;

  const languages =
    dashboard?.languages;

  const architecture =
    dashboard?.architecture;

  const health =
    dashboard?.health;

  const totalFiles =
    statistics?.total_files ?? 0;

  const totalLanguages =
    languages?.total_languages ?? 0;

  const totalDirectories =
    architecture?.total_directories ?? 0;

  const healthScore =
    health?.health_score ?? null;

  /*
   * ---------------------------------------------------------
   * Dynamic summary
   * ---------------------------------------------------------
   */

  const summary = useMemo(() => {
    if (dashboard?.summary) {
      return dashboard.summary;
    }

    if (failed) {
      return (
        message ??
        "Repository analysis failed. Please try processing the repository again."
      );
    }

    if (processing) {
      return (
        message ??
        "The repository is currently being processed. Analysis details will appear when indexing is complete."
      );
    }

    return (
      message ??
      "Repository analysis completed successfully."
    );
  }, [
    dashboard?.summary,
    failed,
    processing,
    message,
  ]);

  /*
   * ---------------------------------------------------------
   * Dynamic suggested questions
   *
   * These are generated from available repository information.
   * They are not tied to a particular repository.
   * ---------------------------------------------------------
   */

  const suggestedQuestions =
    useMemo(() => {
      const questions: string[] = [];

      if (
        architecture &&
        totalDirectories > 0
      ) {
        questions.push(
          "Explain the repository architecture",
        );
      }

      if (
        languages &&
        totalLanguages > 0
      ) {
        questions.push(
          "Explain the programming languages used",
        );
      }

      if (totalFiles > 0) {
        questions.push(
          "Explain the important files",
        );
      }

      if (healthScore !== null) {
        questions.push(
          "Explain the repository health",
        );
      }

      questions.push(
        "Explain the project structure",
      );

      questions.push(
        "Explain the main application flow",
      );

      questions.push(
        "Identify important dependencies",
      );

      /*
       * Remove duplicates while preserving order.
       */

      return Array.from(
        new Set(questions),
      ).slice(0, 6);
    }, [
      architecture,
      totalDirectories,
      languages,
      totalLanguages,
      totalFiles,
      healthScore,
    ]);

  /*
   * ---------------------------------------------------------
   * Dashboard navigation
   * ---------------------------------------------------------
   */

  const handleDashboardClick =
    () => {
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
    };

  return (
    <Card
      elevation={0}
      sx={{
        borderRadius: 5,
        overflow: "hidden",
        border:
          "1px solid rgba(226,232,240,.9)",
        background:
          "linear-gradient(180deg,#FFFFFF 0%,#FCFCFF 100%)",
        boxShadow:
          "0 16px 45px rgba(15,23,42,.08)",
      }}
    >
      {/* =====================================================
          Top Accent
      ====================================================== */}

      <Box
        sx={{
          height: 5,
          background:
            gradients.primary,
        }}
      />

      <CardContent
        sx={{
          p: {
            xs: 2.5,
            md: 3.5,
          },
        }}
      >
        <Stack spacing={3}>
          {/* =================================================
              Repository Header
          ================================================== */}

          <Stack
            direction={{
              xs: "column",
              sm: "row",
            }}
            justifyContent="space-between"
            alignItems={{
              xs: "flex-start",
              sm: "center",
            }}
            spacing={2}
          >
            <Stack
              direction="row"
              spacing={2}
              alignItems="center"
            >
              <Avatar
                sx={{
                  width: 54,
                  height: 54,
                  bgcolor:
                    providerColor,
                }}
              >
                {getSourceIcon(
                  sourceType,
                )}
              </Avatar>

              <Box>
                <Typography
                  variant="h6"
                  fontWeight={800}
                >
                  {repositoryName}
                </Typography>

                <Typography
                  variant="body2"
                  color="text.secondary"
                >
                  Repository analysis
                </Typography>

                <Stack
                  direction="row"
                  spacing={1}
                  mt={1}
                  flexWrap="wrap"
                >
                  <Chip
                    size="small"
                    label={sourceType}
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
                    color={getStatusColor(
                      status,
                    )}
                    icon={getStatusIcon(
                      status,
                    )}
                    label={
                      status ||
                      "processing"
                    }
                  />
                </Stack>
              </Box>
            </Stack>

            {/* Small dashboard link */}
            {completed && (
              <Box
                component="button"
                type="button"
                onClick={
                  handleDashboardClick
                }
                sx={{
                  border: 0,
                  background:
                    "transparent",
                  color: "#4F46E5",
                  cursor: "pointer",
                  display: "inline-flex",
                  alignItems: "center",
                  gap: 0.5,
                  fontSize: 14,
                  fontWeight: 700,
                  p: 0,
                  "&:hover": {
                    color: "#3730A3",
                    textDecoration:
                      "underline",
                  },
                }}
              >
                View Dashboard
                <ArrowForwardRoundedIcon
                  sx={{
                    fontSize: 18,
                  }}
                />
              </Box>
            )}
          </Stack>

          {/* =================================================
              Processing Progress
          ================================================== */}

          {(processing || failed) && (
            <Paper
              elevation={0}
              sx={{
                p: 2.5,
                borderRadius: 3,
                bgcolor:
                  failed
                    ? "#FEF2F2"
                    : "#F8FAFC",
                border:
                  failed
                    ? "1px solid #FECACA"
                    : "1px solid #E2E8F0",
              }}
            >
              <Stack spacing={1.5}>
                <Stack
                  direction="row"
                  justifyContent="space-between"
                  alignItems="center"
                >
                  <Typography
                    fontWeight={700}
                  >
                    {failed
                      ? "Repository Analysis Failed"
                      : "Repository Analysis"}
                  </Typography>

                  {!failed && (
                    <Typography
                      fontWeight={700}
                      color="primary"
                    >
                      {normalizedProgress}%
                    </Typography>
                  )}
                </Stack>

                {!failed && (
                  <LinearProgress
                    variant="determinate"
                    value={
                      normalizedProgress
                    }
                    sx={{
                      height: 9,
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
                )}

                <Typography
                  variant="body2"
                  color="text.secondary"
                >
                  {message ??
                    (failed
                      ? "Unable to complete repository processing."
                      : "Clone → Scan → Parse → Analyze → Chunk → Embed → Qdrant")}
                </Typography>
              </Stack>
            </Paper>
          )}

          {/* =================================================
              Dynamic AI Summary
          ================================================== */}

          <Paper
            elevation={0}
            sx={{
              p: 2.8,
              borderRadius: 3.5,
              background:
                "linear-gradient(135deg,#F8FAFF,#EEF4FF)",
              border:
                "1px solid #DCE7FF",
            }}
          >
            <Stack
              direction={{
                xs: "column",
                md: "row",
              }}
              spacing={2}
              alignItems="flex-start"
            >
              <AutoAwesomeRoundedIcon
                sx={{
                  color: "#7C3AED",
                  mt: 0.3,
                }}
              />

              <Box flex={1}>
                <Typography
                  variant="subtitle1"
                  fontWeight={800}
                  mb={1}
                >
                  Repository Summary
                </Typography>

                <Typography
                  color="text.secondary"
                  sx={{
                    lineHeight: 1.75,
                    whiteSpace:
                      "pre-line",
                  }}
                >
                  {summary}
                </Typography>
              </Box>

              {processing && (
                <CircularProgress
                  size={28}
                />
              )}
            </Stack>
          </Paper>

          {/* =================================================
              Dynamic Statistics
          ================================================== */}

          {completed && (
            <>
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
                      p: 2.5,
                      borderRadius: 3,
                      border:
                        "1px solid #E2E8F0",
                    }}
                  >
                    <Stack
                      direction="row"
                      spacing={1.5}
                      alignItems="center"
                    >
                      <Avatar
                        sx={{
                          bgcolor:
                            "#DBEAFE",
                        }}
                      >
                        <FolderRoundedIcon
                          color="primary"
                        />
                      </Avatar>

                      <Box>
                        <Typography
                          variant="h5"
                          fontWeight={800}
                        >
                          {totalFiles}
                        </Typography>

                        <Typography
                          variant="body2"
                          color="text.secondary"
                        >
                          Files
                        </Typography>
                      </Box>
                    </Stack>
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
                      p: 2.5,
                      borderRadius: 3,
                      border:
                        "1px solid #E2E8F0",
                    }}
                  >
                    <Stack
                      direction="row"
                      spacing={1.5}
                      alignItems="center"
                    >
                      <Avatar
                        sx={{
                          bgcolor:
                            "#DCFCE7",
                        }}
                      >
                        <CodeRoundedIcon
                          sx={{
                            color:
                              "#16A34A",
                          }}
                        />
                      </Avatar>

                      <Box>
                        <Typography
                          variant="h5"
                          fontWeight={800}
                        >
                          {totalLanguages}
                        </Typography>

                        <Typography
                          variant="body2"
                          color="text.secondary"
                        >
                          Languages
                        </Typography>
                      </Box>
                    </Stack>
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
                      p: 2.5,
                      borderRadius: 3,
                      border:
                        "1px solid #E2E8F0",
                    }}
                  >
                    <Stack
                      direction="row"
                      spacing={1.5}
                      alignItems="center"
                    >
                      <Avatar
                        sx={{
                          bgcolor:
                            "#FEF3C7",
                        }}
                      >
                        <LayersRoundedIcon
                          sx={{
                            color:
                              "#D97706",
                          }}
                        />
                      </Avatar>

                      <Box>
                        <Typography
                          variant="h5"
                          fontWeight={800}
                        >
                          {totalDirectories}
                        </Typography>

                        <Typography
                          variant="body2"
                          color="text.secondary"
                        >
                          Directories
                        </Typography>
                      </Box>
                    </Stack>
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
                      p: 2.5,
                      borderRadius: 3,
                      border:
                        "1px solid #E2E8F0",
                    }}
                  >
                    <Stack
                      direction="row"
                      spacing={1.5}
                      alignItems="center"
                    >
                      <Avatar
                        sx={{
                          background:
                            gradients.success,
                        }}
                      >
                        <CheckCircleRoundedIcon />
                      </Avatar>

                      <Box>
                        <Typography
                          variant="h5"
                          fontWeight={800}
                        >
                          {healthScore !==
                          null
                            ? `${healthScore}%`
                            : "—"}
                        </Typography>

                        <Typography
                          variant="body2"
                          color="text.secondary"
                        >
                          Health Score
                        </Typography>
                      </Box>
                    </Stack>
                  </Paper>
                </Grid>
              </Grid>

              {/* =================================================
                  Dynamic Suggested Questions
              ================================================== */}

              {suggestedQuestions.length >
                0 && (
                <Paper
                  elevation={0}
                  sx={{
                    p: 2.8,
                    borderRadius: 3.5,
                    border:
                      "1px solid #E2E8F0",
                  }}
                >
                  <Stack spacing={2}>
                    <Stack
                      direction="row"
                      spacing={1}
                      alignItems="center"
                    >
                      <SmartToyRoundedIcon
                        color="primary"
                      />

                      <Typography
                        fontWeight={800}
                      >
                        Ask about this repository
                      </Typography>
                    </Stack>

                    <Box
                      sx={{
                        display:
                          "flex",
                        flexWrap:
                          "wrap",
                        gap: 1,
                      }}
                    >
                      {suggestedQuestions.map(
                        (prompt) => (
                          <Chip
                            key={prompt}
                            clickable
                            label={
                              prompt
                            }
                            deleteIcon={
                              <ArrowForwardRoundedIcon />
                            }
                            onClick={() =>
                              onPromptClick?.(
                                prompt,
                              )
                            }
                            onDelete={() =>
                              onPromptClick?.(
                                prompt,
                              )
                            }
                            sx={{
                              borderRadius:
                                999,
                              fontWeight:
                                600,
                            }}
                          />
                        ),
                      )}
                    </Box>
                  </Stack>
                </Paper>
              )}
            </>
          )}

          <Divider />

          {/* =================================================
              Bottom actions
          ================================================== */}

          <Stack
            direction={{
              xs: "column",
              sm: "row",
            }}
            justifyContent="space-between"
            alignItems={{
              xs: "stretch",
              sm: "center",
            }}
            spacing={2}
          >
            <Stack
              direction="row"
              spacing={1}
              alignItems="center"
            >
              {completed && (
                <>
                  <CheckCircleRoundedIcon
                    sx={{
                      color:
                        "#10B981",
                    }}
                  />

                  <Typography
                    variant="body2"
                    fontWeight={700}
                    color="success.main"
                  >
                    Repository ready
                  </Typography>
                </>
              )}

              {processing && (
                <>
                  <AutorenewRoundedIcon
                    color="primary"
                  />

                  <Typography
                    variant="body2"
                    color="text.secondary"
                  >
                    Processing repository…
                  </Typography>
                </>
              )}

              {failed && (
                <>
                  <ErrorRoundedIcon
                    color="error"
                  />

                  <Typography
                    variant="body2"
                    color="error"
                  >
                    Repository processing failed
                  </Typography>
                </>
              )}
            </Stack>

            {completed && (
              <Box
                component="button"
                type="button"
                onClick={
                  handleDashboardClick
                }
                sx={{
                  border: 0,
                  background:
                    "transparent",
                  color: "#4F46E5",
                  cursor: "pointer",
                  display: "inline-flex",
                  alignItems: "center",
                  justifyContent:
                    "center",
                  gap: 0.5,
                  fontSize: 14,
                  fontWeight: 800,
                  p: 0,
                  "&:hover": {
                    textDecoration:
                      "underline",
                    color:
                      "#3730A3",
                  },
                }}
              >
                View Dashboard
                <ArrowForwardRoundedIcon
                  sx={{
                    fontSize: 18,
                  }}
                />
              </Box>
            )}
          </Stack>
        </Stack>
      </CardContent>
    </Card>
  );
}