import { memo } from "react";

import ChevronRightRoundedIcon from "@mui/icons-material/ChevronRightRounded";
import DescriptionRoundedIcon from "@mui/icons-material/DescriptionRounded";
import InsertDriveFileRoundedIcon from "@mui/icons-material/InsertDriveFileRounded";

import {
  Avatar,
  Box,
  Chip,
  Divider,
  List,
  ListItemButton,
  ListItemText,
  Paper,
  Stack,
  Tooltip,
  Typography,
} from "@mui/material";

import type {
  RecentFile,
} from "@/types/repository";

interface RepositoryRecentFilesProps {
  files?: RecentFile[];
}

function formatFileSize(size?: number): string {
  if (!size || size <= 0) {
    return "";
  }

  if (size >= 1024 * 1024) {
    return `${(size / (1024 * 1024)).toFixed(2)} MB`;
  }

  return `${(size / 1024).toFixed(1)} KB`;
}

const languageColors: Record<string, string> = {
  TypeScript: "#3178C6",
  JavaScript: "#F7DF1E",
  Python: "#3776AB",
  Java: "#F89820",
  HTML: "#E34F26",
  CSS: "#1572B6",
  React: "#61DAFB",
};

const getLanguageColor = (
  language?: string,
) =>
  languageColors[language ?? ""] ??
  "#1976D2";

  function RepositoryRecentFiles({
  files = [],
}: RepositoryRecentFilesProps) {
  return (
    <Paper
      elevation={0}
      sx={{
        p: 3,
        borderRadius: 4,
        border: "1px solid #E5E7EB",
        bgcolor: "#fff",
        boxShadow:
          "0 2px 12px rgba(15,23,42,.05)",
      }}
    >
      <Stack
        direction="row"
        justifyContent="space-between"
        alignItems="center"
        mb={3}
      >
        <Typography
          variant="h6"
          fontWeight={700}
        >
          Recent Files
        </Typography>

        <Chip
          size="small"
          color="primary"
          label={`${files.length} Files`}
        />
      </Stack>

      {files.length === 0 ? (
        <Box
          sx={{
            py: 6,
            textAlign: "center",
          }}
        >
          <DescriptionRoundedIcon
            sx={{
              fontSize: 48,
              color: "#CBD5E1",
              mb: 2,
            }}
          />

          <Typography
            color="text.secondary"
          >
            No recent files available.
          </Typography>
        </Box>
      ) : (
        <List disablePadding>
          {files.map(
            (file, index) => {
              const color =
                getLanguageColor(
                  file.language,
                );

              return (
                <Box
                  key={`${file.path}-${index}`}
                >
                  <ListItemButton
                    sx={{
                      py: 1.5,
                      borderRadius: 2,

                      "&:hover": {
                        bgcolor:
                          "#F8FAFC",
                      },
                    }}
                  >
                    <Avatar
                      sx={{
                        width: 42,
                        height: 42,
                        mr: 2,
                        bgcolor: `${color}15`,
                        color,
                      }}
                    >
                      <InsertDriveFileRoundedIcon />
                    </Avatar>

                    <Tooltip
                      title={file.path}
                      arrow
                    >
                      <ListItemText
                        primary={
                          <Typography
                            fontWeight={600}
                            noWrap
                          >
                            {file.path}
                          </Typography>
                        }
                        secondary={
                          <Typography
                            variant="caption"
                            color="text.secondary"
                          >
                            {file.lastModified}

                            {file.size
                              ? ` • ${formatFileSize(
                                  file.size,
                                )}`
                              : ""}
                          </Typography>
                        }
                      />
                    </Tooltip>

                    <Chip
                      size="small"
                      label={
                        file.language ||
                        "Unknown"
                      }
                      sx={{
                        mr: 2,
                        bgcolor: `${color}15`,
                        color,
                        fontWeight: 700,
                      }}
                    />

                    <ChevronRightRoundedIcon
                      sx={{
                        color:
                          "text.secondary",
                      }}
                    />
                  </ListItemButton>

                  {index <
                    files.length - 1 && (
                    <Divider />
                  )}
                </Box>
              );
            },
          )}
        </List>
      )}
    </Paper>
  );
}

export default memo(
  RepositoryRecentFiles,
);