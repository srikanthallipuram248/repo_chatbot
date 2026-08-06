import NavigateNextRoundedIcon from "@mui/icons-material/NavigateNextRounded";

import {
  Breadcrumbs,
  Link,
  Paper,
  Typography,
} from "@mui/material";

import type {
  RepositoryBreadcrumbItem,
} from "@/types/repository";

interface RepositoryBreadcrumbProps {
  items: RepositoryBreadcrumbItem[];

  onNavigate?: (
    item: RepositoryBreadcrumbItem,
  ) => void;
}

export default function RepositoryBreadcrumb({
  items,
  onNavigate,
}: RepositoryBreadcrumbProps) {
  if (!items.length) {
    return (
      <Paper
        elevation={0}
        sx={{
          p: 2,
          borderRadius: 3,
          border: "1px solid #E5E7EB",
        }}
      >
        <Typography
          variant="body2"
          color="text.secondary"
        >
          No file selected
        </Typography>
      </Paper>
    );
  }

  return (
    <Paper
      elevation={0}
      sx={{
        p: 2,
        borderRadius: 3,
        border: "1px solid #E5E7EB",
      }}
    >
      <Breadcrumbs
        separator={
          <NavigateNextRoundedIcon
            fontSize="small"
          />
        }
      >
        {items.map(
          (item, index) => {
            const isLast =
              index ===
              items.length - 1;

            if (isLast) {
              return (
                <Typography
                  key={item.path}
                  fontWeight={600}
                  color="text.primary"
                >
                  {item.name}
                </Typography>
              );
            }

            return (
              <Link
                key={item.path}
                component="button"
                underline="hover"
                color="inherit"
                onClick={() =>
                  onNavigate?.(item)
                }
                sx={{
                  cursor: "pointer",
                  fontWeight: 500,
                }}
              >
                {item.name}
              </Link>
            );
          },
        )}
      </Breadcrumbs>
    </Paper>
  );
}