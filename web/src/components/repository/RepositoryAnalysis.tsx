import { useCallback, useEffect, useState } from "react";

import {
  Alert,
  Box,
  CircularProgress,
  Paper,
  Tab,
  Tabs,
} from "@mui/material";

import repositoryApi from "@/api/repositoryApi";

import type {
  RepositoryDashboardResponse,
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
    useState<RepositoryDashboardResponse | null>(
      null,
    );

  const [loading, setLoading] =
    useState(true);

  const [error, setError] =
    useState("");

  const [tab, setTab] =
    useState<RepositoryTab>("overview");

  const loadRepository = useCallback(
    async () => {

      try {

        setLoading(true);

        setError("");

        const dashboard =
          await repositoryApi.getRepositoryDashboard(
            repositoryId,
          );

        setRepository(
          dashboard,
        );

      } catch (err) {

        console.error(err);

        setError(
          "Unable to load repository dashboard.",
        );

      } finally {

        setLoading(false);

      }

    },
    [repositoryId],
  );

  useEffect(() => {

    loadRepository();

  }, [loadRepository]);

  if (loading) {
    return (
      <Box
        sx={{
          display: "flex",
          justifyContent: "center",
          alignItems: "center",
          py: 8,
        }}
      >
        <CircularProgress />
      </Box>
    );
  }

  if (error) {
    return (
      <Alert severity="error">
        {error}
      </Alert>
    );
  }

  if (!repository) {
    return (
      <Alert severity="warning">
        Repository not found.
      </Alert>
    );
  }

  return (
    <Box
      sx={{
        bgcolor: "#F5F7FB",
        borderRadius: 4,
        p: 3,
      }}
    >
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