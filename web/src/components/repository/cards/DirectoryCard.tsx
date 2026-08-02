import FolderOutlinedIcon from "@mui/icons-material/FolderOutlined";

import {
  Box,
  Chip,
  Paper,
  Stack,
  Typography,
} from "@mui/material";

import type {
  DirectorySummary,
} from "@/types/repository";

interface DirectoryCardProps {
  directories?: DirectorySummary[];
}

export default function DirectoryCard({
  directories = [],
}: DirectoryCardProps) {

  return (
    <Paper
      elevation={0}
      sx={{
        p: 3,
        borderRadius: 3,
        border: "1px solid",
        borderColor: "divider",
        height: "100%",
      }}
    >
      <Typography
        variant="h6"
        fontWeight={600}
        mb={3}
      >
        Top Directories
      </Typography>

      {directories.length === 0 ? (
        <Typography
          variant="body2"
          color="text.secondary"
        >
          No directory information available.
        </Typography>
      ) : (
        <Stack spacing={2}>
          {directories.map((directory, index) => (
            <Box
              key={
                directory.path ??
                `directory-${index}`
              }
              sx={{
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
              }}
            >
              <Stack
                direction="row"
                spacing={1}
                sx={{
                  alignItems: "center",
                  minWidth: 0,
                  flex: 1,
                }}
              >
                <FolderOutlinedIcon
                  color="primary"
                  fontSize="small"
                />

                <Box
                  sx={{
                    minWidth: 0,
                  }}
                >
                  <Typography
                    variant="body2"
                    fontWeight={600}
                    noWrap
                  >
                    {directory.path || "Unknown"}
                  </Typography>

                  {directory.linesOfCode !== undefined && (
                    <Typography
                      variant="caption"
                      color="text.secondary"
                    >
                      {directory.linesOfCode.toLocaleString()} LOC
                    </Typography>
                  )}
                </Box>
              </Stack>

              <Chip
                size="small"
                variant="outlined"
                label={`${(
                  directory.fileCount ?? 0
                ).toLocaleString()} files`}
              />
            </Box>
          ))}
        </Stack>
      )}
    </Paper>
  );
}