import { useEffect, useState } from "react";

import HubRoundedIcon from "@mui/icons-material/HubRounded";
import ArrowForwardRoundedIcon from "@mui/icons-material/ArrowForwardRounded";

import {
  Alert,
  Avatar,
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

import type { RepositoryDependencyGraphResponse } from "@/api/repositoryApi";

interface RepositoryDependencyGraphProps {
  repositoryId: string;
}

export default function RepositoryDependencyGraph({
  repositoryId,
}: RepositoryDependencyGraphProps) {
  const [graph, setGraph] = useState<RepositoryDependencyGraphResponse | null>(
    null,
  );

  const [loading, setLoading] = useState(true);

  const [error, setError] = useState("");

  useEffect(() => {
    void loadDependencies();
  }, [repositoryId]);

  const loadDependencies = async () => {
    try {
      setLoading(true);

      setError("");

      const response =
        await repositoryApi.getRepositoryDependencies(repositoryId);

      setGraph(response);
    } catch {
      setError("Unable to load repository dependencies.");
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

  if (error || !graph) {
    return (
      <Alert severity="error">{error || "Dependency graph unavailable."}</Alert>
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
          <HubRoundedIcon color="primary" fontSize="large" />

          <Box>
            <Typography variant="h5" fontWeight={700}>
              Dependency Graph
            </Typography>

            <Typography color="text.secondary">
              Repository Graph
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
                Total Nodes
              </Typography>

              <Typography variant="h4" fontWeight={700}>
                {graph.statistics.nodes}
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
                Total Edges
              </Typography>

              <Typography variant="h4" fontWeight={700}>
                {graph.statistics.edges}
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
                Repository
              </Typography>

              <Typography variant="body1" fontWeight={700}>
                {graph.repository_id}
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
                Graph Status
              </Typography>

              <Chip
                color="success"
                size="small"
                label="Loaded"
                sx={{
                  mt: 1,
                }}
              />
            </Paper>
          </Grid>
        </Grid>

        <Divider />

        <Stack spacing={3}>
          <Typography variant="h6" fontWeight={700}>
            Dependency Nodes
          </Typography>

          <Stack
            direction="row"
            spacing={2}
            justifyContent="center"
            useFlexGap
            flexWrap="wrap"
          >
            {graph.nodes.map((node) => (
              <Stack
                key={node.id}
                direction="row"
                spacing={2}
                alignItems="center"
              >
                <Paper
                  variant="outlined"
                  sx={{
                    px: 3,
                    py: 2,
                    borderRadius: 3,
                    minWidth: 220,
                  }}
                >
                  <Stack direction="row" spacing={2} alignItems="center">
                    <Avatar
                      sx={{
                        bgcolor: "#E3F2FD",
                        color: "#1976D2",
                      }}
                    >
                      <HubRoundedIcon />
                    </Avatar>

                    <Box>
                      <Typography fontWeight={700}>{node.name}</Typography>

                      <Chip
                        size="small"
                        color={
                            node.type === "module"
                                ? "primary"
                                : node.type === "class"
                                ? "warning"
                                : node.type === "file"
                                ? "success"
                                : "default"
                        }
                        label={node.type}
                      />
                    </Box>
                  </Stack>
                </Paper>

                {graph.edges.find((edge) => edge.source === node.id) && (
                  <ArrowForwardRoundedIcon color="action" />
                )}
              </Stack>
            ))}
          </Stack>
        </Stack>

        <Divider />

        {/* Dependency Connections */}

        <Stack spacing={3}>
          <Typography variant="h6" fontWeight={700}>
            Dependency Connections
          </Typography>

          {graph.edges.length ? (
            <Stack spacing={2}>
              {graph.edges.slice(0,100).map((edge, index) => {
                const source = graph.nodes.find(
                  (node) => node.id === edge.source,
                );

                const target = graph.nodes.find(
                  (node) => node.id === edge.target,
                );

                return (
                  <Paper
                    key={`${edge.source}-${edge.target}-${index}`}
                    variant="outlined"
                    sx={{
                      p: 2,
                      borderRadius: 3,
                    }}
                  >
                    <Stack
                      direction="row"
                      spacing={2}
                      alignItems="center"
                      justifyContent="space-between"
                      flexWrap="wrap"
                    >
                      <Stack direction="row" spacing={2} alignItems="center">
                        <Chip
                          color="primary"
                          label={source?.name ?? edge.source}
                        />

                        <ArrowForwardRoundedIcon color="action" />

                        <Chip
                          color="success"
                          label={target?.name ?? edge.target}
                        />
                      </Stack>

                      <Chip size="small" variant="outlined" label={edge.type} />
                    </Stack>

                    {edge.line && (
                      <Typography
                        variant="caption"
                        color="text.secondary"
                        sx={{
                          mt: 1,
                          display: "block",
                        }}
                      >
                        Line: {edge.line}
                      </Typography>
                    )}
                  </Paper>
                );
              })}
            </Stack>
          ) : (
            <Typography color="text.secondary">
              No dependency connections detected.
            </Typography>
          )}
        </Stack>

        <Divider />

        {/* Graph Summary */}

        <Stack spacing={3}>
          <Typography variant="h6" fontWeight={700}>
            Dependency Summary
          </Typography>

          <Paper
            variant="outlined"
            sx={{
              p: 3,
              borderRadius: 3,
            }}
          >
            <Grid container spacing={2}>
              <Grid
                size={{
                  xs: 12,
                  md: 6,
                }}
              >
                <Typography variant="body2" color="text.secondary">
                  Total Nodes
                </Typography>

                <Typography variant="h5" fontWeight={700}>
                  {graph.statistics.nodes}
                </Typography>
              </Grid>

              <Grid
                size={{
                  xs: 12,
                  md: 6,
                }}
              >
                <Typography variant="body2" color="text.secondary">
                  Total Dependencies
                </Typography>

                <Typography variant="h5" fontWeight={700}>
                  {graph.statistics.edges}
                </Typography>
              </Grid>
            </Grid>
          </Paper>
        </Stack>

        <Divider />

        <Typography variant="body2" color="text.secondary">
          This dependency graph is generated from the indexed repository source
          code and reflects the relationships discovered during repository
          analysis.
        </Typography>
      </Stack>
    </Paper>
  );
}
