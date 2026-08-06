import { memo, useMemo } from "react";

import FolderRoundedIcon from "@mui/icons-material/FolderRounded";
import InsertDriveFileRoundedIcon from "@mui/icons-material/InsertDriveFileRounded";

import {
  Box,
  Chip,
  Paper,
  Stack,
  Typography,
  LinearProgress,
} from "@mui/material";

import type { RepositoryArchitecture } from "@/api/repositoryApi";

interface DirectoryCardProps {
  architecture?: RepositoryArchitecture;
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

const getFolderColor = (index: number) =>
  folderColors[index % folderColors.length];

const DirectoryCard = memo(function DirectoryCard({
  architecture,
}: DirectoryCardProps) {
  const directories = useMemo(() => {
    if (!architecture) {
      return [];
    }

    return Object.entries(architecture.largest_directories).map(
      ([path, files]) => ({
        path,
        fileCount: files,
      }),
    );
  }, [architecture]);

  const maxFiles =
    directories.length > 0
      ? Math.max(...directories.map((d) => d.fileCount))
      : 1;

  return (
    <Paper
      elevation={0}
      sx={{
        p: 3,
        borderRadius: 4,
        border: "1px solid #E5E7EB",
        bgcolor: "#fff",
        boxShadow: "0 2px 12px rgba(15,23,42,.05)",
        height: "100%",
      }}
    >
      <Stack spacing={3}>
        <Stack
          direction="row"
          justifyContent="space-between"
          alignItems="center"
        >
          <Typography variant="h6" fontWeight={700}>
            Top Directories
          </Typography>

          <Chip
            size="small"
            color="primary"
            label={`${directories.length} Directories`}
          />
        </Stack>

        {directories.length === 0 ? (
          <Typography color="text.secondary">
            No directory information available.
          </Typography>
        ) : (
          <Stack spacing={2}>
            {directories.map((directory, index) => {
              const color = getFolderColor(index);

              const progress = (directory.fileCount / maxFiles) * 100;

              return (
                <Box
                  key={directory.path}
                  sx={{
                    p: 2,
                    borderRadius: 3,
                    border: "1px solid #EEF2F6",
                    transition: ".25s",

                    "&:hover": {
                      bgcolor: "#F8FAFC",
                      transform: "translateY(-2px)",
                    },
                  }}
                >
                  <Stack
                    direction="row"
                    justifyContent="space-between"
                    spacing={2}
                  >
                    <Stack direction="row" spacing={2} flex={1}>
                      <Box
                        sx={{
                          width: 42,
                          height: 42,
                          borderRadius: 2,
                          bgcolor: `${color}15`,
                          display: "flex",
                          alignItems: "center",
                          justifyContent: "center",
                        }}
                      >
                        <FolderRoundedIcon
                          sx={{
                            color,
                          }}
                        />
                      </Box>

                      <Box flex={1}>
                        <Typography fontWeight={600} noWrap>
                          {directory.path}
                        </Typography>

                        <Typography variant="caption" color="text.secondary">
                          {directory.fileCount.toLocaleString()} Files
                        </Typography>

                        <LinearProgress
                          variant="determinate"
                          value={progress}
                          sx={{
                            mt: 1,
                            height: 8,
                            borderRadius: 999,
                            bgcolor: "#EEF2F6",

                            "& .MuiLinearProgress-bar": {
                              borderRadius: 999,
                              backgroundColor: color,
                            },
                          }}
                        />
                      </Box>
                    </Stack>

                    <Chip
                      icon={<InsertDriveFileRoundedIcon />}
                      label={`${directory.fileCount}`}
                      sx={{
                        bgcolor: `${color}15`,
                        color,
                        fontWeight: 700,
                      }}
                    />
                  </Stack>
                </Box>
              );
            })}
          </Stack>
        )}
      </Stack>
    </Paper>
  );
});

export default DirectoryCard;
