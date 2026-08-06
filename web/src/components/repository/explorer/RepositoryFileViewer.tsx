import DescriptionRoundedIcon from "@mui/icons-material/DescriptionRounded";
import InsertDriveFileRoundedIcon from "@mui/icons-material/InsertDriveFileRounded";

import {
  Box,
  Chip,
  CircularProgress,
  Paper,
  Stack,
  Typography,
} from "@mui/material";

import type {
  RepositoryFileResponse,
} from "@/api/repositoryApi";

interface RepositoryFileViewerProps {
  file: RepositoryFileResponse | null;

  loading?: boolean;
}

export default function RepositoryFileViewer({
  file,
  loading = false,
}: RepositoryFileViewerProps) {
  if (loading) {
    return (
      <Paper
        elevation={0}
        sx={{
          height: "100%",
          minHeight: 600,
          display: "flex",
          justifyContent: "center",
          alignItems: "center",
          borderRadius: 4,
          border: "1px solid #E5E7EB",
        }}
      >
        <CircularProgress />
      </Paper>
    );
  }

  if (!file) {
    return (
      <Paper
        elevation={0}
        sx={{
          height: "100%",
          minHeight: 600,
          borderRadius: 4,
          border: "1px solid #E5E7EB",
          display: "flex",
          justifyContent: "center",
          alignItems: "center",
        }}
      >
        <Stack
          spacing={2}
          alignItems="center"
        >
          <DescriptionRoundedIcon
            sx={{
              fontSize: 60,
              color: "#CBD5E1",
            }}
          />

          <Typography
            variant="h6"
            fontWeight={700}
          >
            Select a file
          </Typography>

          <Typography color="text.secondary">
            Choose a file from the repository explorer.
          </Typography>
        </Stack>
      </Paper>
    );
  }

  return (
    <Paper
      elevation={0}
      sx={{
        height: "100%",
        minHeight: 600,
        borderRadius: 4,
        border: "1px solid #E5E7EB",
        overflow: "hidden",
      }}
    >
      {/* Header */}

      <Box
        sx={{
          px: 3,
          py: 2,
          borderBottom: "1px solid #E5E7EB",
          bgcolor: "#FAFAFA",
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
            <InsertDriveFileRoundedIcon color="primary" />

            <Box>
              <Typography fontWeight={700}>
                {file.filename}
              </Typography>

              <Typography
                variant="caption"
                color="text.secondary"
              >
                {file.path}
              </Typography>
            </Box>
          </Stack>

          <Stack
            direction="row"
            spacing={1}
          >
            {file.language && (
              <Chip
                size="small"
                label={file.language}
              />
            )}

            <Chip
              size="small"
              variant="outlined"
              label={file.extension}
            />

            <Chip
              size="small"
              variant="outlined"
              label={
                  file.size > 1024
                      ? `${(file.size / 1024).toFixed(1)} KB`
                      : `${file.size} B`
              }
            />
          </Stack>
        </Stack>
      </Box>

      {/* Code */}

      <Box
        sx={{
          height: "calc(100% - 76px)",
          overflow: "auto",
          bgcolor: "#0F172A",
        }}
      >
        <Box
          component="pre"
          sx={{
            m: 0,
            p: 3,
            color: "#E2E8F0",
            fontSize: 14,
            fontFamily: "JetBrains Mono, Consolas, Monaco, monospace",
            whiteSpace: "pre-wrap",
            wordBreak: "break-word",
            lineHeight: 1.6,
          }}
        >
          {file.content?.trim() || "// Empty file"}
        </Box>
      </Box>
    </Paper>
  );
}