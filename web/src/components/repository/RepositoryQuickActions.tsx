import { memo } from "react";

import AccountTreeRoundedIcon from "@mui/icons-material/AccountTreeRounded";
import ApiRoundedIcon from "@mui/icons-material/ApiRounded";
import AssessmentRoundedIcon from "@mui/icons-material/AssessmentRounded";
import HelpOutlineRoundedIcon from "@mui/icons-material/HelpOutlineRounded";
import SearchRoundedIcon from "@mui/icons-material/SearchRounded";
import SecurityRoundedIcon from "@mui/icons-material/SecurityRounded";
import StorageRoundedIcon from "@mui/icons-material/StorageRounded";
import ArrowForwardRoundedIcon from "@mui/icons-material/ArrowForwardRounded";

import {
  Box,
  Chip,
  Grid,
  Paper,
  Stack,
  Typography,
} from "@mui/material";

import type {
  QuickAction,
} from "@/types/repository";

interface RepositoryQuickActionsProps {
  actions?: QuickAction[];
  onActionClick?: (
    prompt: string,
  ) => void;
}

function getActionConfig(
  type: QuickAction["type"],
) {
  switch (type) {
    case "search":
      return {
        icon: <SearchRoundedIcon />,
        color: "#2563EB",
      };

    case "api":
      return {
        icon: <ApiRoundedIcon />,
        color: "#0EA5E9",
      };

    case "architecture":
      return {
        icon: <AccountTreeRoundedIcon />,
        color: "#7C3AED",
      };

    case "database":
      return {
        icon: <StorageRoundedIcon />,
        color: "#16A34A",
      };

    case "security":
      return {
        icon: <SecurityRoundedIcon />,
        color: "#DC2626",
      };

    case "report":
      return {
        icon: <AssessmentRoundedIcon />,
        color: "#F59E0B",
      };

    default:
      return {
        icon: <HelpOutlineRoundedIcon />,
        color: "#64748B",
      };
  }
}

function RepositoryQuickActions({
  actions = [],
  onActionClick,
}: RepositoryQuickActionsProps) {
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
          AI Quick Actions
        </Typography>

        <Chip
          size="small"
          color="primary"
          label={`${actions.length} Actions`}
        />
      </Stack>

      {actions.length === 0 ? (
        <Box
          sx={{
            py: 6,
            textAlign: "center",
          }}
        >
          <HelpOutlineRoundedIcon
            sx={{
              fontSize: 48,
              color: "#CBD5E1",
              mb: 2,
            }}
          />

          <Typography
            color="text.secondary"
          >
            No AI actions available.
          </Typography>
        </Box>
      ) : (
        <Grid
          container
          spacing={2}
        >
          {actions.map(
            (action) => {
              const config =
                getActionConfig(
                  action.type,
                );

              return (
                <Grid
                  key={action.id}
                  size={{
                    xs: 12,
                    md: 6,
                    lg: 4,
                  }}
                >
                  <Paper
                    elevation={0}
                    onClick={() =>
                      onActionClick?.(
                        action.prompt,
                      )
                    }
                    sx={{
                      p: 2.5,
                      height: "100%",
                      cursor: "pointer",
                      borderRadius: 3,
                      border:
                        "1px solid #EEF2F6",
                      transition:
                        ".25s",

                      "&:hover": {
                        transform:
                          "translateY(-3px)",
                        bgcolor:
                          "#F8FAFC",
                        boxShadow:
                          "0 6px 18px rgba(15,23,42,.08)",
                      },
                    }}
                  >
                    <Stack
                      spacing={2}
                    >
                      <Box
                        sx={{
                          width: 48,
                          height: 48,
                          borderRadius: 2,
                          bgcolor: `${config.color}15`,
                          color:
                            config.color,
                          display:
                            "flex",
                          alignItems:
                            "center",
                          justifyContent:
                            "center",
                        }}
                      >
                        {config.icon}
                      </Box>

                      <Box>
                        <Typography
                          fontWeight={
                            700
                          }
                          mb={0.5}
                        >
                          {action.title}
                        </Typography>

                        <Typography
                          variant="body2"
                          color="text.secondary"
                          sx={{
                            minHeight: 40,
                          }}
                        >
                          {action.prompt}
                        </Typography>
                      </Box>

                      <Stack
                        direction="row"
                        justifyContent="space-between"
                        alignItems="center"
                      >
                        <Chip
                          size="small"
                          label={
                            action.type
                          }
                          sx={{
                            textTransform:
                              "capitalize",
                          }}
                        />

                        <ArrowForwardRoundedIcon
                          sx={{
                            color:
                              "text.secondary",
                          }}
                        />
                      </Stack>
                    </Stack>
                  </Paper>
                </Grid>
              );
            },
          )}
        </Grid>
      )}
    </Paper>
  );
}

export default memo(
  RepositoryQuickActions,
);