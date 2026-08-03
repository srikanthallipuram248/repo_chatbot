import { useEffect, useState } from "react";

import Box from "@mui/material/Box";
import CircularProgress from "@mui/material/CircularProgress";
import Grid from "@mui/material/Grid";
import Stack from "@mui/material/Stack";

import repositoryApi from "@/api/repositoryApi";

import type { RepositoryAnalysisData } from "@/types/repository";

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
  const [repository, setRepository] =
    useState<RepositoryAnalysisData | null>(null);

  const [loading, setLoading] = useState(true);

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
            language:
              dashboard.languages.primary_language ??
              "",
            isPrivate: false,
            url: dashboard.repository.url,
            description:
              dashboard.summary ??
              "No description available",
            owner: "",
            updatedAt: "",
          },

          stats: {
            files:
              dashboard.statistics.total_files ?? 0,

            directories:
              dashboard.statistics.total_directories ??
              0,

            linesOfCode:
              dashboard.statistics.total_lines ?? 0,

            functions:
              dashboard.statistics.total_functions ??
              0,

            classes:
              dashboard.statistics.total_classes ??
              0,

            apis:
              dashboard.statistics.total_apis ?? 0,

            tests:
              dashboard.statistics.test_files ?? 0,

            controllers:
              dashboard.statistics.controllers ?? 0,

            services:
              dashboard.statistics.services ?? 0,

            models:
              dashboard.statistics.models ?? 0,

            routes:
              dashboard.statistics.routes ?? 0,

            middlewares:
              dashboard.statistics.middlewares ?? 0,

            components:
              dashboard.statistics.components ?? 0,

            views:
              dashboard.statistics.views ?? 0,
          },

          languages:
            dashboard.languages.languages.map(
              (item) => ({
                language: item.language,
                files: item.files,
                percentage:
                  item.percentage,
              }),
            ),

          directories: Object.entries(
            dashboard.architecture
              .largest_directories,
          ).map(([path, fileCount]) => ({
            path,
            fileCount,
          })),

          architecture:
            dashboard.architecture.top_level_directories.map(
              (directory, index) => ({
                id: String(index),
                name: directory,
                type: "module",
              }),
            ),

          health: {
            overallScore:
              dashboard.health.health_score,

            security:
              dashboard.health.has_ci
                ? 100
                : 60,

            codeQuality:
              dashboard.health
                .documentation_coverage,

            testCoverage:
              dashboard.statistics.test_files > 0
                ? 100
                : 0,

            maintainability:
              dashboard.health.health_score,

            hasReadme:
              dashboard.health.has_readme,

            hasLicense:
              dashboard.health.has_license,

            hasCi:
              dashboard.health.has_ci,

            hasDocker:
              dashboard.health.has_docker,

            hasGitignore:
              dashboard.health.has_gitignore,

            binaryFiles:
              dashboard.health.binary_files,

            averageFileSize:
              dashboard.health.average_file_size,

            largestFileSize:
              dashboard.health.largest_file_size,
          },

          recentFiles:
            dashboard.files.recent_files.map(
              (file) => ({
                path: file.path,
                language: file.language,
                lastModified:
                  file.last_modified,
                size: file.size,
              }),
            ),

          quickActions: [
            {
              id: "architecture",
              title: "Explain Architecture",
              prompt:
                "Explain this repository architecture",
              type: "architecture",
            },
            {
              id: "api",
              title: "List APIs",
              prompt:
                "List all APIs in this repository",
              type: "api",
            },
            {
              id: "security",
              title: "Security Review",
              prompt:
                "Review repository security",
              type: "security",
            },
          ],
        };

        setRepository(repositoryData);
      } catch (error) {
        console.error(
          "Failed to load repository:",
          error,
        );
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
    <Box
      sx={{
        bgcolor: "#f5f7fb",
        minHeight: "100%",
        borderRadius: 4,
        p: 3,
      }}
    >
      <Stack spacing={3}>
        <RepositoryHeader
          repository={repository.repository}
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
              lg: 4,
            }}
          >
            <Stack spacing={3}>
              <RepositoryArchitecture
                architecture={
                  repository.architecture
                }
              />

              <HealthCard
                health={
                  repository.health
                }
              />
            </Stack>
          </Grid>

          <Grid
            size={{
              xs: 12,
              lg: 8,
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
    </Box>
  );
}