import { useEffect, useState } from "react";

import AccountTreeRoundedIcon from "@mui/icons-material/AccountTreeRounded";
import FolderRoundedIcon from "@mui/icons-material/FolderRounded";

import {
  Alert,
  Box,
  Chip,
  CircularProgress,
  Divider,
  Grid,
  Paper,
  Stack,
  Typography,
} from "@mui/material";

import repositoryApi from "@/api/repositoryApi";

import type { RepositoryArchitectureResponse } from "@/api/repositoryApi";

interface RepositoryArchitectureGraphProps {
  repositoryId: string;
}

export default function RepositoryArchitectureGraph({
  repositoryId,
}: RepositoryArchitectureGraphProps) {
  const [architecture, setArchitecture] =
    useState<RepositoryArchitectureResponse | null>(null);

  const [loading, setLoading] = useState(true);

  const [error, setError] = useState("");

  useEffect(() => {
    void loadArchitecture();
  }, [repositoryId]);

  const loadArchitecture = async () => {
    try {
      setLoading(true);

      setError("");

      const response =
        await repositoryApi.getRepositoryArchitecture(repositoryId);

      setArchitecture(response);
    } catch (error) {
      console.error(error);

      setError("Unable to load repository architecture.");
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <Paper
        elevation={0}
        sx={{
          height: 600,
          display: "flex",
          justifyContent: "center",
          alignItems: "center",
          borderRadius: 4,
        }}
      >
        <CircularProgress />
      </Paper>
    );
  }

  if (error || !architecture) {
    return (
      <Alert severity="error">{error || "Architecture not available."}</Alert>
    );
  }

  return (
    <Paper
      elevation={0}
      sx={{
        p: 4,
        borderRadius: 4,
        border: "1px solid #E5E7EB",
      }}
    >
      <Stack spacing={4}>
        <Stack direction="row" spacing={2} alignItems="center">
          <AccountTreeRoundedIcon color="primary" fontSize="large" />

          <Box>
            <Typography variant="h5" fontWeight={700}>
              Repository Architecture
            </Typography>

            <Typography color="text.secondary">
              Repository ID: {repositoryId}
            </Typography>

            <Typography variant="body2" color="text.secondary">
              Architecture Type:{" "}
              {architecture.statistics.total_directories > 0
                ? "Detected"
                : "Unknown"}
            </Typography>
          </Box>
        </Stack>

        <Divider />

        {/* Statistics */}

        <Grid container spacing={2}>
          <Grid
            size={{
              xs: 12,
              sm: 6,
              md: 3,
            }}
          >
            <Paper
              variant="outlined"
              sx={{
                p: 2,
                borderRadius: 3,
              }}
            >
              <Typography variant="caption" color="text.secondary">
                Total Files
              </Typography>

              <Typography variant="h4" fontWeight={700}>
                {architecture.statistics.total_files}
              </Typography>
            </Paper>
          </Grid>

          <Grid
            size={{
              xs: 12,
              sm: 6,
              md: 3,
            }}
          >
            <Paper
              variant="outlined"
              sx={{
                p: 2,
                borderRadius: 3,
              }}
            >
              <Typography variant="caption" color="text.secondary">
                Directories
              </Typography>

              <Typography variant="h4" fontWeight={700}>
                {architecture.statistics.total_directories}
              </Typography>
            </Paper>
          </Grid>

          <Grid
            size={{
              xs: 12,
              sm: 6,
              md: 3,
            }}
          >
            <Paper
              variant="outlined"
              sx={{
                p: 2,
                borderRadius: 3,
              }}
            >
              <Typography variant="caption" color="text.secondary">
                Modules
              </Typography>

              <Typography variant="h4" fontWeight={700}>
                {architecture.modules.length}
              </Typography>
            </Paper>
          </Grid>

          <Grid
            size={{
              xs: 12,
              sm: 6,
              md: 3,
            }}
          >
            <Paper
              variant="outlined"
              sx={{
                p: 2,
                borderRadius: 3,
              }}
            >
              <Typography
                variant="body2"
                color="text.secondary"
                gutterBottom
              >
                Total Dependencies
              </Typography>

              <Typography
                variant="h4"
                fontWeight={700}
                mb={2}
              >
                {architecture.dependencies.length}
              </Typography>

              <Stack spacing={1}>
                {architecture.dependencies
                  .slice(0, 5)
                  .map((dependency) => (
                    <Typography
                      key={`${dependency.source}-${dependency.target}`}
                      variant="body2"
                    >
                      {dependency.source} → {dependency.target}
                    </Typography>
                  ))}
              </Stack>
            </Paper>
          </Grid>
        </Grid>

        <Divider />

        <Stack spacing={3}>
          <Typography variant="h6" fontWeight={700}>
            Repository Modules
          </Typography>

          <Stack direction="row" spacing={1} useFlexGap flexWrap="wrap">
            {architecture.modules.length ? (
              architecture.modules.map((module) => (
                <Chip
                  key={module.id}
                  icon={<FolderRoundedIcon />}
                  label={`${module.name} (${module.files})`}
                  color="primary"
                  variant="outlined"
                />
              ))
            ) : (
              <Typography color="text.secondary">
                No modules detected.
              </Typography>
            )}
          </Stack>
        </Stack>

        <Divider />

        {/* Directories */}

        <Stack spacing={3}>
          <Typography variant="h6" fontWeight={700}>
            Repository Directories
          </Typography>

          <Grid container spacing={2}>
            {architecture.directories.length ? (
              architecture.directories.map((directory) => (
                <Grid
                  key={directory.path}
                  size={{
                    xs: 12,
                    sm: 6,
                    md: 4,
                  }}
                >
                  <Paper
                    variant="outlined"
                    sx={{
                      p: 2,
                      borderRadius: 3,
                      height: "100%",
                    }}
                  >
                    <Stack spacing={1}>
                      <Stack direction="row" spacing={1} alignItems="center">
                        <FolderRoundedIcon color="warning" />

                        <Typography fontWeight={600}>
                          {directory.name}
                        </Typography>
                      </Stack>

                      <Typography
                        variant="body2"
                        color="text.secondary"
                        sx={{
                          wordBreak: "break-all",
                        }}
                      >
                        {directory.path}
                      </Typography>

                      <Chip
                        size="small"
                        label={`${directory.files} files`}
                        sx={{
                          width: "fit-content",
                        }}
                      />
                    </Stack>
                  </Paper>
                </Grid>
              ))
            ) : (
              <Grid size={12}>
                <Typography color="text.secondary">
                  No directories found.
                </Typography>
              </Grid>
            )}
          </Grid>
        </Stack>

        <Divider />

        {/* Languages */}

        <Stack spacing={3}>
          <Stack
            direction="row"
            justifyContent="space-between"
            alignItems="center"
          >
            <Typography
              variant="h6"
              fontWeight={700}
            >
              Languages
            </Typography>

            <Chip
              size="small"
              color="primary"
              label={`${Object.keys(
                architecture.statistics.languages,
              ).length} Languages`}
            />
          </Stack>

          <Stack direction="row" spacing={1} useFlexGap flexWrap="wrap">
            {Object.entries(architecture.statistics.languages).length ? (
              Object.entries(architecture.statistics.languages).map(
                ([language, count]) => (
                  <Chip
                    key={language}
                    color="success"
                    variant="outlined"
                    label={`${language} (${count})`}
                  />
                ),
              )
            ) : (
              <Typography color="text.secondary">
                No languages detected.
              </Typography>
            )}
          </Stack>
        </Stack>

        <Divider />

        {/* File Extensions */}

        <Stack spacing={3}>
          <Stack
            direction="row"
            justifyContent="space-between"
            alignItems="center"
          >
            <Typography variant="h6" fontWeight={700}>
              File Extensions
            </Typography>

            <Chip
              size="small"
              label={`${
                Object.keys(architecture.statistics.extensions).length
              } Extensions`}
            />
          </Stack>

          <Stack direction="row" spacing={1} useFlexGap flexWrap="wrap">
            {Object.entries(architecture.statistics.extensions).length ? (
              Object.entries(architecture.statistics.extensions).map(
                ([extension, count]) => (
                  <Chip
                    key={extension}
                    color="secondary"
                    variant="outlined"
                    label={`${extension} (${count})`}
                  />
                ),
              )
            ) : (
              <Typography color="text.secondary">
                No file extensions detected.
              </Typography>
            )}
          </Stack>
        </Stack>

        <Divider />

        {/* Dependency Summary */}

        <Stack spacing={3}>
          <Typography variant="h6" fontWeight={700}>
            Dependency Summary
          </Typography>

          {architecture.dependencies.length ? (
            <Paper
              variant="outlined"
              sx={{
                p: 2,
                borderRadius: 3,
              }}
            >
              <Typography variant="body2" color="text.secondary" gutterBottom>
                Total Dependencies
              </Typography>

              <Typography variant="h4" fontWeight={700}>
                {architecture.dependencies.length}
              </Typography>
            </Paper>
          ) : (
            <Typography color="text.secondary">
              No dependencies detected.
            </Typography>
          )}
        </Stack>

        <Divider />

        <Typography variant="body2" color="text.secondary">
          Repository architecture is generated dynamically from the indexed
          repository and reflects the current project structure.
        </Typography>
      </Stack>
    </Paper>
  );
}
