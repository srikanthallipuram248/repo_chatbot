import { useCallback, useEffect, useState } from "react";

import {
  Alert,
  Box,
  Button,
  CircularProgress,
  LinearProgress,
  Paper,
  Tab,
  Tabs,
  Typography,
} from "@mui/material";

import repositoryApi from "@/api/repositoryApi";

import type {
  RepositoryDashboardResponse,
  RepositoryStatusResponse,
} from "@/api/repositoryApi";

import RepositoryOverview from "./RepositoryOverview";
import RepositoryExplorer from "./explorer/RepositoryExplorer";
import RepositoryArchitectureGraph from "./architecture/RepositoryArchitectureGraph";
import RepositoryDependencyGraph from "./dependency/RepositoryDependencyGraph";
import RepositorySymbolExplorer from "./symbols/RepositorySymbolExplorer";

interface RepositoryAnalysisProps {
  repositoryId: string;
}

type RepositoryTab =
  | "overview"
  | "explorer"
  | "architecture"
  | "dependency"
  | "symbols";

export default function RepositoryAnalysis({
  repositoryId,
}: RepositoryAnalysisProps) {
  const [repository, setRepository] =
    useState<RepositoryDashboardResponse | null>(null);

  const [status, setStatus] =
    useState<RepositoryStatusResponse | null>(null);

  const [loading, setLoading] = useState(true);

  const [refreshing, setRefreshing] = useState(false);

  const [error, setError] = useState("");

  const [tab, setTab] =
    useState<RepositoryTab>("overview");

  const normalizedStatus =
    status?.status?.toLowerCase() ?? "";

  const isCompleted =
    normalizedStatus === "completed";

  const isFailed =
    normalizedStatus === "failed";

  // ==========================================================
  // Load processing status
  // ==========================================================

  const loadStatus = useCallback(
    async () => {
      try {
        const currentStatus =
          await repositoryApi.getRepositoryStatus(
            repositoryId,
          );

        console.log(
          "========== REPOSITORY STATUS ==========",
        );

        console.log(currentStatus);

        console.log(
          "Status:",
          currentStatus.status,
        );

        console.log(
          "Progress:",
          currentStatus.progress,
        );

        console.log(
          "Current step:",
          currentStatus.currentStep,
        );

        console.log(
          "=======================================",
        );

        setStatus(currentStatus);

        return currentStatus;
      } catch (err) {
        console.error(
          "Failed to load repository status:",
          err,
        );

        throw err;
      }
    },
    [repositoryId],
  );

  // ==========================================================
  // Load dashboard
  // ==========================================================

  const loadDashboard =
    useCallback(async () => {
      try {
        setRefreshing(true);
        setError("");

        const dashboard =
          await repositoryApi.getRepositoryDashboard(
            repositoryId,
          );

        console.log(
          "========== DASHBOARD ==========",
        );

        console.log(dashboard);

        console.log(
          "Statistics:",
          dashboard.statistics,
        );

        console.log(
          "===============================",
        );

        setRepository(dashboard);
      } catch (err) {
        console.error(
          "Failed to load repository dashboard:",
          err,
        );

        setError(
          "Repository processing completed, but the dashboard could not be loaded.",
        );
      } finally {
        setRefreshing(false);
      }
    }, [repositoryId]);

  // ==========================================================
  // Initial status
  // ==========================================================

  useEffect(() => {
    let mounted = true;

    const initialize = async () => {
      try {
        setLoading(true);
        setError("");

        const currentStatus =
          await loadStatus();

        if (!mounted) {
          return;
        }

        if (
          currentStatus.status
            .toLowerCase() === "completed"
        ) {
          await loadDashboard();
        }
      } catch (err) {
        if (!mounted) {
          return;
        }

        console.error(err);

        setError(
          "Unable to load repository processing status.",
        );
      } finally {
        if (mounted) {
          setLoading(false);
        }
      }
    };

    void initialize();

    return () => {
      mounted = false;
    };
  }, [loadStatus, loadDashboard]);

  // ==========================================================
  // Poll repository processing
  // ==========================================================

  useEffect(() => {
    if (loading) {
      return;
    }

    if (isCompleted || isFailed) {
      return;
    }

    let cancelled = false;

    const interval = window.setInterval(
      async () => {
        if (cancelled) {
          return;
        }

        try {
          const currentStatus =
            await loadStatus();

          if (
            cancelled
          ) {
            return;
          }

          if (
            currentStatus.status
              .toLowerCase() === "completed"
          ) {
            window.clearInterval(
              interval,
            );

            await loadDashboard();

            return;
          }

          if (
            currentStatus.status
              .toLowerCase() === "failed"
          ) {
            window.clearInterval(
              interval,
            );

            return;
          }
        } catch (err) {
          console.error(
            "Repository status polling failed:",
            err,
          );

          // IMPORTANT:
          // Do not stop polling because of
          // one temporary network failure.
        }
      },
      3000,
    );

    return () => {
      cancelled = true;

      window.clearInterval(
        interval,
      );
    };
  }, [
    loading,
    isCompleted,
    isFailed,
    loadStatus,
    loadDashboard,
  ]);

  // ==========================================================
  // Loading
  // ==========================================================

  if (loading) {
    return (
      <Box
        sx={{
          py: 10,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          justifyContent: "center",
          gap: 2,
        }}
      >
        <CircularProgress />

        <Typography
          variant="body2"
          color="text.secondary"
        >
          Loading repository...
        </Typography>
      </Box>
    );
  }

  // ==========================================================
  // Processing
  // ==========================================================

  if (!isCompleted) {
    const progress =
      status?.progress ?? 0;

    const currentStep =
      status?.currentStep ||
      "Processing repository...";

    if (isFailed) {
      return (
        <Paper
          elevation={0}
          sx={{
            p: 5,
            borderRadius: 4,
            border: "1px solid",
            borderColor: "error.light",
          }}
        >
          <Alert severity="error">
            Repository processing failed.
          </Alert>

          <Typography
            sx={{ mt: 2 }}
            variant="body2"
            color="text.secondary"
          >
            {currentStep}
          </Typography>
        </Paper>
      );
    }

    return (
      <Paper
        elevation={0}
        sx={{
          p: 5,
          borderRadius: 4,
          border: "1px solid",
          borderColor: "divider",
          backgroundColor: "#FFFFFF",
        }}
      >
        <Box
          sx={{
            display: "flex",
            alignItems: "center",
            gap: 2,
            mb: 3,
          }}
        >
          <CircularProgress
            size={28}
          />

          <Box>
            <Typography
              variant="h6"
              fontWeight={700}
            >
              Repository Analysis
            </Typography>

            <Typography
              variant="body2"
              color="text.secondary"
            >
              Your repository is being
              analyzed. Dashboard will be
              available when processing
              completes.
            </Typography>
          </Box>
        </Box>

        <Box sx={{ mb: 1 }}>
          <Box
            sx={{
              display: "flex",
              justifyContent:
                "space-between",
              mb: 1,
            }}
          >
            <Typography
              variant="body2"
              fontWeight={600}
            >
              {currentStep}
            </Typography>

            <Typography
              variant="body2"
              fontWeight={700}
            >
              {progress}%
            </Typography>
          </Box>

          <LinearProgress
            variant="determinate"
            value={Math.min(
              Math.max(
                progress,
                0,
              ),
              100,
            )}
            sx={{
              height: 8,
              borderRadius: 10,
            }}
          />
        </Box>

        <Typography
          variant="caption"
          color="text.secondary"
        >
          Clone → Scan → Parse → Analyze
          → Chunk → Embed → Qdrant → Ready
        </Typography>
      </Paper>
    );
  }

  // ==========================================================
  // Dashboard error
  // ==========================================================

  if (error) {
    return (
      <Alert
        severity="error"
        action={
          <Button
            color="inherit"
            size="small"
            onClick={() =>
              void loadDashboard()
            }
          >
            Retry
          </Button>
        }
      >
        {error}
      </Alert>
    );
  }

  // ==========================================================
  // Dashboard not found
  // ==========================================================

  if (!repository) {
    return (
      <Alert severity="warning">
        Repository dashboard data was not
        found.
      </Alert>
    );
  }

  // ==========================================================
  // Full Dashboard
  // ==========================================================

  return (
    <Box
      sx={{
        bgcolor: "#F5F7FB",
        borderRadius: 4,
        p: 3,
        position: "relative",
      }}
    >
      {refreshing && (
        <CircularProgress
          size={20}
          sx={{
            position: "absolute",
            right: 20,
            top: 20,
          }}
        />
      )}

      <Paper
        elevation={0}
        sx={{
          mb: 3,
          borderRadius: 4,
        }}
      >
        <Tabs
          value={tab}
          onChange={(_, value) =>
            setTab(value)
          }
          variant="scrollable"
          scrollButtons="auto"
        >
          <Tab
            value="overview"
            label="Overview"
          />

          <Tab
            value="explorer"
            label="Explorer"
          />

          <Tab
            value="architecture"
            label="Architecture"
          />

          <Tab
            value="dependency"
            label="Dependencies"
          />

          <Tab
            value="symbols"
            label="Symbols"
          />
        </Tabs>
      </Paper>

      {tab === "overview" && (
        <RepositoryOverview
          repository={repository}
        />
      )}

      {tab === "explorer" && (
        <RepositoryExplorer
          repositoryId={repositoryId}
        />
      )}

      {tab === "architecture" && (
        <RepositoryArchitectureGraph
          repositoryId={repositoryId}
        />
      )}

      {tab === "dependency" && (
        <RepositoryDependencyGraph
          repositoryId={repositoryId}
        />
      )}

      {tab === "symbols" && (
        <RepositorySymbolExplorer
          repositoryId={repositoryId}
        />
      )}
    </Box>
  );
}