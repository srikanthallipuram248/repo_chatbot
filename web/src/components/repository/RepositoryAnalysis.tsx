import { useEffect, useState } from "react";

import {
  Box,
  CircularProgress,
  Paper,
  Tab,
  Tabs,
} from "@mui/material";

import repositoryApi from "@/api/repositoryApi";

import type {
  RepositoryAnalysisData,
} from "@/types/repository";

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

  // ✅ Hooks go here
  const [repository, setRepository] =
    useState<RepositoryAnalysisData | null>(null);

  const [loading, setLoading] =
    useState(true);

  const [tab, setTab] =
    useState<RepositoryTab>("overview");

  useEffect(() => {
    // Keep your existing loadRepository()
    // code here
  }, [repositoryId]);

  if (loading) {
    return (
      <Box
        sx={{
          display: "flex",
          justifyContent: "center",
          py: 8,
        }}
      >
        <CircularProgress />
      </Box>
    );
  }

  if (!repository) {
    return null;
  }

  // ✅ Return goes here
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