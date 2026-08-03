import OpenInNewIcon from "@mui/icons-material/OpenInNew";
import LockOutlinedIcon from "@mui/icons-material/LockOutlined";
import PublicIcon from "@mui/icons-material/Public";

import Avatar from "@mui/material/Avatar";
import Box from "@mui/material/Box";
import Button from "@mui/material/Button";
import Chip from "@mui/material/Chip";
import Paper from "@mui/material/Paper";
import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";

import type { RepositoryInfo } from "@/types/repository";

interface RepositoryHeaderProps {
  repository: RepositoryInfo;
  onOpenRepository?: () => void;
}

export default function RepositoryHeader({
  repository,
  onOpenRepository,
}: RepositoryHeaderProps) {
  const handleOpenRepository = () => {
    if (repository.url) {
      window.open(
        repository.url,
        "_blank",
        "noopener,noreferrer",
      );
    }

    onOpenRepository?.();
  };

  return (
    <Paper
      elevation={0}
      sx={{
        p: 3,
        borderRadius: 3,
        border: "1px solid",
        borderColor: "divider",
      }}
    >
      <Stack
        direction={{
          xs: "column",
          md: "row",
        }}
        spacing={3}
        sx={{
          justifyContent: "space-between",
        }}
      >
        <Stack
          spacing={2}
          sx={{
            flex: 1,
          }}
        >
          <Stack
            direction="row"
            spacing={2}
            sx={{
              alignItems: "center",
            }}
          >
            <Avatar
              sx={{
                width: 52,
                height: 52,
                bgcolor: repository.isPrivate
                  ? "warning.main"
                  : "primary.main",
              }}
            >
              {repository.isPrivate ? (
                <LockOutlinedIcon />
              ) : (
                <PublicIcon />
              )}
            </Avatar>

            <Box>
              <Stack
                direction="row"
                spacing={1}
                useFlexGap
                sx={{
                  alignItems: "center",
                  flexWrap: "wrap",
                }}
              >
                <Typography
                  variant="h5"
                  fontWeight={700}
                >
                  {repository.name || "Unknown Repository"}
                </Typography>

                <Chip
                  size="small"
                  label={
                    repository.isPrivate
                      ? "Private"
                      : "Public"
                  }
                  color={
                    repository.isPrivate
                      ? "warning"
                      : "success"
                  }
                />
              </Stack>

              <Typography
                variant="body2"
                color="text.secondary"
                sx={{
                  mt: 0.5,
                }}
              >
                {repository.description ??
                  "No description available"}
              </Typography>
            </Box>
          </Stack>

          <Stack
            direction="row"
            spacing={3}
            useFlexGap
            sx={{
              flexWrap: "wrap",
            }}
          >
            <Typography variant="body2">
              🌿 {repository.branch || "-"}
            </Typography>

            <Typography variant="body2">
              {repository.commit || "-"}
            </Typography>

            <Typography variant="body2">
              {repository.language || "-"}
            </Typography>

            {repository.owner && (
              <Typography variant="body2">
                👤 {repository.owner}
              </Typography>
            )}

            <Typography variant="body2">
              Updated {repository.updatedAt || "-"}
            </Typography>
          </Stack>
        </Stack>

        <Stack
          sx={{
            justifyContent: "center",
          }}
        >
          <Button
            variant="contained"
            endIcon={<OpenInNewIcon />}
            disabled={!repository.url}
            onClick={handleOpenRepository}
          >
            Open Repository
          </Button>
        </Stack>
      </Stack>
    </Paper>
  );
}