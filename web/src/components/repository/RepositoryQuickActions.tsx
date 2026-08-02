import SearchIcon from "@mui/icons-material/Search";
import ApiIcon from "@mui/icons-material/Api";
import AccountTreeIcon from "@mui/icons-material/AccountTree";
import StorageIcon from "@mui/icons-material/Storage";
import SecurityIcon from "@mui/icons-material/Security";
import AssessmentIcon from "@mui/icons-material/Assessment";
import HelpOutlinedIcon from "@mui/icons-material/HelpOutlined";

import {
  Button,
  Grid,
  Paper,
  Stack,
  Typography,
} from "@mui/material";

import type { QuickAction } from "@/types/repository";

interface RepositoryQuickActionsProps {
  actions: QuickAction[];

  onActionClick?: (prompt: string) => void;
}

function getIcon(type: QuickAction["type"]) {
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

export default function RepositoryQuickActions({
  actions,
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
        mb={3}
      >
        Quick Actions
      </Typography>

      {actions.length === 0 ? (
        <Typography
          variant="body2"
          color="text.secondary"
        >
          No quick actions available.
        </Typography>
      ) : (
        <Grid container spacing={2}>
          {actions.map((action) => (
            <Grid
              key={action.id}
              size={{
                xs: 12,
                sm: 6,
                md: 4,
              }}
            >
              <Button
                fullWidth
                variant="outlined"
                startIcon={getIcon(action.type)}
                onClick={() => onActionClick?.(action.prompt)}
                sx={{
                  justifyContent: "flex-start",
                  p: 2,
                  borderRadius: 3,
                  textTransform: "none",
                  minHeight: 72,
                }}
              >
                <Stack alignItems="flex-start">
                  <Typography fontWeight={600}>
                    {action.title}
                  </Typography>

                  <Typography
                    variant="caption"
                    color="text.secondary"
                  >
                    {action.prompt}
                  </Typography>
                </Stack>
              </Button>
            </Grid>
          ))}
        </Grid>
      )}
    </Paper>
  );
}