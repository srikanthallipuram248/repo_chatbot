import {
  Box,
  Chip,
  Dialog,
  DialogContent,
  DialogTitle,
  IconButton,
  Stack,
  Typography,
  useMediaQuery,
  useTheme,
} from "@mui/material";

import CloseRoundedIcon from "@mui/icons-material/CloseRounded";
import GitHubIcon from "@mui/icons-material/GitHub";
import StorageRoundedIcon from "@mui/icons-material/StorageRounded";

import RepositoryAnalysis from "@/components/repository/RepositoryAnalysis";

import type {
  RepositoryDashboardResponse,
} from "@/api/repositoryApi";

interface RepositoryDashboardDialogProps {
  open: boolean;
  dashboard: RepositoryDashboardResponse | null;
  onClose: () => void;
}

const getProvider = (
  url?: string,
) => {
  const value =
    url?.toLowerCase() ?? "";

  if (value.includes("github"))
    return "GitHub";

  if (value.includes("gitlab"))
    return "GitLab";

  if (value.includes("bitbucket"))
    return "Bitbucket";

  if (value.includes("azure"))
    return "Azure DevOps";

  return "Repository";
};

export default function RepositoryDashboardDialog({
  open,
  dashboard,
  onClose,
}: RepositoryDashboardDialogProps) {
  const theme = useTheme();

  const mobile =
    useMediaQuery(
      theme.breakpoints.down("md"),
    );

  if (!dashboard) return null;

  const provider = getProvider(
    dashboard.repository.url,
  );

  return (
    <Dialog
      open={open}
      onClose={onClose}
      fullScreen={mobile}
      fullWidth
      maxWidth="xl"
      scroll="paper"
      PaperProps={{
        sx: {
          borderRadius: mobile
            ? 0
            : 5,
          bgcolor: "#F8FAFC",
          height: mobile
            ? "100%"
            : "94vh",
        },
      }}
    >
      <DialogTitle
        sx={{
          position: "sticky",
          top: 0,
          zIndex: 100,
          bgcolor:
            "rgba(255,255,255,.9)",
          backdropFilter:
            "blur(16px)",
          borderBottom:
            "1px solid #E5E7EB",
          px: 4,
          py: 2.5,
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
                width: 48,
                height: 48,
                borderRadius: 3,
                bgcolor:
                  "#E0F2FE",
                display: "flex",
                alignItems: "center",
                justifyContent:
                  "center",
              }}
            >
              <StorageRoundedIcon
                color="primary"
              />
            </Box>

            <Box>
              <Typography
                variant="h6"
                fontWeight={700}
              >
                {
                  dashboard.repository
                    .name
                }
              </Typography>

              <Stack
                direction="row"
                spacing={1}
                mt={0.5}
              >
                <Chip
                  size="small"
                  icon={<GitHubIcon />}
                  label={provider}
                />

                <Chip
                  size="small"
                  color="success"
                  label="Indexed"
                />

                {dashboard
                  .repository
                  .branch && (
                  <Chip
                    size="small"
                    variant="outlined"
                    label={
                      dashboard
                        .repository
                        .branch
                    }
                  />
                )}
              </Stack>
            </Box>
          </Stack>

          <IconButton
            onClick={onClose}
            sx={{
              bgcolor:
                "#F1F5F9",

              "&:hover": {
                bgcolor:
                  "#E2E8F0",
              },
            }}
          >
            <CloseRoundedIcon />
          </IconButton>
        </Stack>
      </DialogTitle>

      <DialogContent
        sx={{
          p: {
            xs: 2,
            md: 3,
          },
          bgcolor: "#F8FAFC",
        }}
      >
        <RepositoryAnalysis
          repositoryId={
            dashboard.repository.id
          }
        />
      </DialogContent>
    </Dialog>
  );
}