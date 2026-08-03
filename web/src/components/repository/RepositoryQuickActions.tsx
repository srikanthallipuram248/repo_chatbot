import { memo } from "react";

import AccountTreeIcon from "@mui/icons-material/AccountTree";
import ApiIcon from "@mui/icons-material/Api";
import AssessmentIcon from "@mui/icons-material/Assessment";
import HelpOutlinedIcon from "@mui/icons-material/HelpOutlined";
import SearchIcon from "@mui/icons-material/Search";
import SecurityIcon from "@mui/icons-material/Security";
import StorageIcon from "@mui/icons-material/Storage";

import Box from "@mui/material/Box";
import Button from "@mui/material/Button";
import Grid from "@mui/material/Grid";
import Paper from "@mui/material/Paper";
import Stack from "@mui/material/Stack";
import Tooltip from "@mui/material/Tooltip";
import Typography from "@mui/material/Typography";

import type {
  QuickAction,
} from "@/types/repository";

interface RepositoryQuickActionsProps {
  actions?: QuickAction[];
  onActionClick?: (
    prompt: string,
  ) => void;
}

function getIcon(
  type: QuickAction["type"],
) {
  switch (type) {
    case "search":
      return <SearchIcon />;

    case "api":
      return <ApiIcon />;

    case "architecture":
      return <AccountTreeIcon />;

    case "database":
      return <StorageIcon />;

    case "security":
      return <SecurityIcon />;

    case "report":
      return <AssessmentIcon />;

    default:
      return <HelpOutlinedIcon />;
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
        borderRadius: 3,
        border: "1px solid",
        borderColor: "divider",
      }}
    >
      <Typography
        variant="h6"
        fontWeight={600}
        sx={{ mb: 3 }}
      >
        Quick Actions
      </Typography>

      {actions.length === 0 ? (
        <Box
          sx={{
            py: 4,
            textAlign: "center",
          }}
        >
          <HelpOutlinedIcon
            color="disabled"
            sx={{
              fontSize: 42,
              mb: 1,
            }}
          />

          <Typography
            variant="body2"
            color="text.secondary"
          >
            No quick actions available.
          </Typography>
        </Box>
      ) : (
        <Grid
          container
          spacing={2}
        >
          {actions.map(
            (action) => (
              <Grid
                key={action.id}
                size={{
                  xs: 12,
                  sm: 6,
                  md: 4,
                }}
              >
                <Tooltip
                  title={action.prompt}
                  arrow
                >
                  <Button
                    fullWidth
                    variant="outlined"
                    startIcon={getIcon(
                      action.type,
                    )}
                    onClick={() =>
                      onActionClick?.(
                        action.prompt,
                      )
                    }
                    sx={{
                      justifyContent:
                        "flex-start",
                      alignItems:
                        "flex-start",
                      textAlign: "left",
                      textTransform:
                        "none",
                      p: 2,
                      borderRadius: 3,
                      minHeight: 84,
                      transition:
                        "all 0.2s ease",

                      "&:hover": {
                        transform:
                          "translateY(-2px)",
                        boxShadow: 2,
                      },
                    }}
                  >
                    <Stack
                      spacing={0.5}
                      sx={{
                        alignItems:
                          "flex-start",
                        overflow:
                          "hidden",
                      }}
                    >
                      <Typography
                        fontWeight={600}
                      >
                        {action.title}
                      </Typography>

                      <Typography
                        variant="caption"
                        color="text.secondary"
                        sx={{
                          display:
                            "-webkit-box",
                          WebkitLineClamp: 2,
                          WebkitBoxOrient:
                            "vertical",
                          overflow:
                            "hidden",
                        }}
                      >
                        {action.prompt}
                      </Typography>
                    </Stack>
                  </Button>
                </Tooltip>
              </Grid>
            ),
          )}
        </Grid>
      )}
    </Paper>
  );
}

export default memo(
  RepositoryQuickActions,
);