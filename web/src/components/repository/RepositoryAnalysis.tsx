import { useEffect, useState } from "react";

import {
  Box,
  CircularProgress,
  Grid,
  Stack,
} from "@mui/material";

import repositoryApi from "@/api/repositoryApi";

import type {
  RepositoryAnalysisData,
} from "@/types/repository";

import RepositoryArchitecture from "./RepositoryArchitecture";
import RepositoryHeader from "./RepositoryHeader";
import RepositoryQuickActions from "./RepositoryQuickActions";
import RepositoryRecentFiles from "./RepositoryRecentFiles";
import RepositoryStats from "./RepositoryStats";

import DirectoryCard from "./cards/DirectoryCard";
import HealthCard from "./cards/HealthCard";
import LanguageDistributionCard from "./cards/LanguageDistributionCard";

interface RepositoryAnalysisProps {
  repositoryId: string;
}

export default function RepositoryAnalysis({
  repositoryId,
}: RepositoryAnalysisProps) {
  const [
    repository,
    setRepository,
  ] = useState<RepositoryAnalysisData | null>(null);

  const [
    loading,
    setLoading,
  ] = useState(true);

  useEffect(() => {
    const loadRepository = async () => {
      try {
        const dashboard =
          await repositoryApi.getRepositoryDashboard(
            repositoryId,
          );

        const repositoryData: RepositoryAnalysisData = {
          repository: {
            id: dashboard.repository.id,
            name: dashboard.repository.name,
            branch:
              dashboard.repository.branch ?? "",
            commit: "",
            language: Object.keys(
              dashboard.languages,
            )[0] ?? "",
            isPrivate: false,
            url: dashboard.repository.url,
            description:
              dashboard.summary,
            owner: "",
            updatedAt: "",
          },

          stats: {
            files:
              dashboard.statistics
                ?.total_files ?? 0,

            linesOfCode:
              dashboard.statistics
                ?.total_lines ?? 0,

            functions:
              dashboard.statistics
                ?.total_functions ?? 0,

            classes:
              dashboard.statistics
                ?.total_classes ?? 0,

            apis: 0,

            tests: 0,
          },

          languages: Object.entries(
            dashboard.languages ?? {},
          ).map(
            ([
              language,
              percentage,
            ]) => ({
              language,
              percentage:
                Number(
                  percentage,
                ),
            }),
          ),

          directories: [],

          architecture:
            dashboard.architecture
              ?.modules?.map(
                (
                  module,
                  index,
                ) => ({
                  id: `${index}`,
                  name: module,
                  type: "module",
                }),
              ) ?? [],

          health: {
            overallScore:
              dashboard.health
                ?.score ?? 0,

            security: 0,

            codeQuality: 0,

            testCoverage: 0,

            maintainability: 0,
          },

          recentFiles: [],

          quickActions: [
            {
              id: "architecture",
              title:
                "Explain Architecture",
              prompt:
                "Explain this repository architecture",
              type:
                "architecture",
            },
            {
              id: "api",
              title:
                "List APIs",
              prompt:
                "List all APIs in this repository",
              type: "api",
            },
            {
              id: "security",
              title:
                "Security Review",
              prompt:
                "Review repository security",
              type:
                "security",
            },
          ],
        };

        setRepository(
          repositoryData,
        );
      } catch (error) {
        console.error(error);
      } finally {
        setLoading(false);
      }
    };

    void loadRepository();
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

  return (
    <Stack spacing={3}>
      <RepositoryHeader
        repository={
          repository.repository
        }
      />

      <RepositoryStats
        stats={repository.stats}
      />

      <Grid
        container
        spacing={3}
      >
        <Grid
          size={{
            xs: 12,
            lg: 8,
          }}
        >
          <RepositoryArchitecture
            architecture={
              repository.architecture
            }
          />
        </Grid>

        <Grid
          size={{
            xs: 12,
            lg: 4,
          }}
        >
          <Stack spacing={3}>
            <LanguageDistributionCard
              languages={
                repository.languages
              }
            />

            <DirectoryCard
              directories={
                repository.directories
              }
            />

            <HealthCard
              health={
                repository.health
              }
            />
          </Stack>
        </Grid>
      </Grid>

      <RepositoryRecentFiles
        files={
          repository.recentFiles
        }
      />

      <RepositoryQuickActions
        actions={
          repository.quickActions
        }
      />
    </Stack>
  );
}