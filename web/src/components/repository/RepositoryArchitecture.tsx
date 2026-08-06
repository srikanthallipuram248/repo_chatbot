import AccountTreeRoundedIcon from "@mui/icons-material/AccountTreeRounded";
import ArrowForwardIosRoundedIcon from "@mui/icons-material/ArrowForwardIosRounded";
import FolderRoundedIcon from "@mui/icons-material/FolderRounded";

import {
  Box,
  Chip,
  Paper,
  Stack,
  Typography,
} from "@mui/material";

import type {
  RepositoryArchitecture,
} from "@/api/repositoryApi";

interface RepositoryArchitectureProps {
  architecture: RepositoryArchitecture;
}

const folderColors = [
  "#2563EB",
  "#16A34A",
  "#F59E0B",
  "#DC2626",
  "#7C3AED",
  "#0891B2",
  "#DB2777",
  "#65A30D",
];

const getFolderColor = (
  index: number,
) => folderColors[index % folderColors.length];

export default function RepositoryArchitecture({
  architecture,
}: RepositoryArchitectureProps) {
  const displayedDirectories =
    architecture.top_level_directories.slice(
      0,
      8,
    );

  const totalDirectories =
    architecture.total_directories;

  const hasDirectories =
    displayedDirectories.length > 0;

  return (
    <Paper
      elevation={0}
      sx={{
        p: 3,
        borderRadius: 4,
        border: "1px solid #E5E7EB",
        bgcolor: "#FFFFFF",
        boxShadow:
          "0 2px 12px rgba(15,23,42,.05)",
        height: "100%",
      }}
    >
      <Stack spacing={3}>
        {/* Header */}
        <Stack
          direction="row"
          justifyContent="space-between"
          alignItems="center"
        >
          <Stack
            direction="row"
            spacing={1}
            alignItems="center"
          >
            <AccountTreeRoundedIcon
              color="primary"
            />

            <Typography
              variant="h6"
              fontWeight={700}
            >
              Repository Structure
            </Typography>
          </Stack>

          <Chip
            size="small"
            color="primary"
            label={`${totalDirectories} Directories`}
          />
        </Stack>

        {!hasDirectories ? (
          <Typography
            color="text.secondary"
          >
            No repository structure available.
          </Typography>
        ) : (
          <Stack spacing={1.5}>
            {displayedDirectories.map(
              (directory, index) => {
                const color =
                  getFolderColor(index);

                return (
                  <Box
                    key={directory}
                    sx={{
                      p: 2,
                      borderRadius: 3,
                      border:
                        "1px solid #EEF2F6",
                      transition:
                        "all .25s ease",

                      "&:hover": {
                        bgcolor:
                          "#F8FAFC",
                        transform:
                          "translateX(4px)",
                        boxShadow:
                          "0 4px 12px rgba(15,23,42,.05)",
                      },
                    }}
                  >
                    <Stack
                      direction="row"
                      justifyContent="space-between"
                      alignItems="center"
                    >
                      <Stack
                        direction="row"
                        spacing={2}
                        alignItems="center"
                      >
                        <Box
                          sx={{
                            width: 42,
                            height: 42,
                            borderRadius: 2,
                            bgcolor: `${color}15`,
                            display: "flex",
                            alignItems: "center",
                            justifyContent:
                              "center",
                          }}
                        >
                          <FolderRoundedIcon
                            sx={{
                              color,
                            }}
                          />
                        </Box>

                        <Box>
                          <Typography
                            fontWeight={600}
                          >
                            {directory}
                          </Typography>

                          <Typography
                            variant="caption"
                            color="text.secondary"
                          >
                            Depth {architecture.directory_depth}
                          </Typography>
                        </Box>
                      </Stack>

                      <ArrowForwardIosRoundedIcon
                        sx={{
                          fontSize: 16,
                          color:
                            "text.secondary",
                        }}
                      />
                    </Stack>
                  </Box>
                );
              },
            )}
          </Stack>
        )}

        <Box
          sx={{
            pt: 2,
            borderTop:
              "1px solid #EEF2F6",
          }}
        >
          <Stack
            direction="row"
            justifyContent="space-between"
            alignItems="center"
          >
            <Chip
              icon={
                <AccountTreeRoundedIcon />
              }
              label={`${architecture.top_level_directories.length} Top Level Directories`}
              color="success"
              variant="outlined"
            />

            <Stack
              direction="row"
              spacing={1}
              mt={2}
              flexWrap="wrap"
            >
              <Chip
                label={`Depth: ${architecture.directory_depth}`}
                color="primary"
                variant="outlined"
              />

              <Chip
                label={`Leaf: ${architecture.leaf_directories}`}
                color="success"
                variant="outlined"
              />

              <Chip
                label={architecture.architecture}
                color="secondary"
                variant="outlined"
              />
            </Stack>

            {totalDirectories > 8 && (
              <Typography
                variant="caption"
                color="text.secondary"
              >
                Showing first 8 of{" "}
                {totalDirectories}
              </Typography>
            )}
          </Stack>
        </Box>
      </Stack>
    </Paper>
  );
}