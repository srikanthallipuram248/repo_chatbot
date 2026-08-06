import OpenInNewRoundedIcon from "@mui/icons-material/OpenInNewRounded";
import AccountTreeRoundedIcon from "@mui/icons-material/AccountTreeRounded";
import CodeRoundedIcon from "@mui/icons-material/CodeRounded";
import UpdateRoundedIcon from "@mui/icons-material/UpdateRounded";
import SourceRoundedIcon from "@mui/icons-material/SourceRounded";

import {
  Avatar,
  Box,
  Button,
  Chip,
  Divider,
  Paper,
  Stack,
  Typography,
} from "@mui/material";

import type {
  RepositoryDashboardResponse,
} from "@/api/repositoryApi";

interface RepositoryHeaderProps {
  repository: RepositoryDashboardResponse["repository"];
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

  const getProvider = () => {
    const url = repository.url?.toLowerCase() ?? "";

    if (url.includes("github")) {
      return {
        name: "GitHub",
        color: "#24292F",
      };
    }

    if (url.includes("gitlab")) {
      return {
        name: "GitLab",
        color: "#FC6D26",
      };
    }

    if (url.includes("bitbucket")) {
      return {
        name: "Bitbucket",
        color: "#0052CC",
      };
    }

    if (url.includes("dev.azure")) {
      return {
        name: "Azure DevOps",
        color: "#0078D4",
      };
    }

    return {
      name: "Repository",
      color: "#1976d2",
    };
  };

  const provider = getProvider();

  return (
    <Paper
      elevation={0}
      sx={{
        p: 4,
        borderRadius: 4,
        border: "1px solid #E5E7EB",
        background:
          "linear-gradient(135deg,#ffffff 0%,#f8fbff 100%)",
        boxShadow: "0 10px 30px rgba(15,23,42,.06)",
      }}
    >
      <Stack
        direction={{
          xs: "column",
          lg: "row",
        }}
        spacing={4}
        justifyContent="space-between"
      >
        <Stack
          direction="row"
          spacing={3}
          flex={1}
        >
          <Avatar
            sx={{
              width: 72,
              height: 72,
              bgcolor: provider.color,
              fontSize: 28,
              fontWeight: 700,
            }}
          >
            {repository.name?.charAt(0)?.toUpperCase() ?? "R"}
          </Avatar>

          <Box flex={1}>
            <Stack
              direction="row"
              spacing={1}
              flexWrap="wrap"
              alignItems="center"
            >
              <Typography
                variant="h4"
                fontWeight={800}
              >
                {repository.name || "Unknown Repository"}
              </Typography>

              <Chip
                size="small"
                label={repository.status}
                color="primary"
              />

              <Chip
                size="small"
                label={provider.name}
                sx={{
                  bgcolor: provider.color,
                  color: "#fff",
                  fontWeight: 600,
                }}
              />
            </Stack>

            <Stack
              direction="row"
              spacing={1}
              mt={1} 
              alignItems="center"
            >
              <SourceRoundedIcon
                fontSize="small"
                color="action"
              />

              <Typography color="text.secondary">
                {repository.source}
              </Typography>
            </Stack>

            <Divider sx={{ my: 2 }} />

            <Typography
              variant="caption"
              color="text.secondary"
              sx={{
                fontFamily: "monospace",
              }}
            >
              ID: {repository.id}
            </Typography>

            <Stack
              direction="row"
              spacing={1}
              useFlexGap
              flexWrap="wrap"
            >
              <Chip
                icon={<AccountTreeRoundedIcon />}
                label={
                  repository.branch || "Unknown Branch"
                }
                variant="outlined"
              />

              <Chip
                icon={<CodeRoundedIcon />}
                label="Repository"
                variant="outlined"
              />

              <Chip
                icon={<UpdateRoundedIcon />}
                label={repository.status}
                variant="outlined"
              />
            </Stack>
          </Box>
        </Stack>

        <Stack
          direction={{
            xs: "row",
            sm: "column",
          }}
          spacing={2}
          justifyContent="center"
        >
          <Button
            variant="contained"
            size="large"
            endIcon={<OpenInNewRoundedIcon />}
            disabled={!repository.url}
            onClick={handleOpenRepository}
            sx={{
              px: 3,
              borderRadius: 2,
            }}
          >
            Open Repository
          </Button>

          <Button
            variant="outlined"
            size="large"
            disabled
            sx={{
              borderRadius: 2,
            }}
          >
            Export Report
          </Button>
        </Stack>
      </Stack>
    </Paper>
  );
}