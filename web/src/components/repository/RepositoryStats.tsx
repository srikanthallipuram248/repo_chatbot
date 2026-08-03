import { memo, useMemo } from "react";
import type { ReactNode } from "react";

import Grid from "@mui/material/Grid";
import Paper from "@mui/material/Paper";
import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";

import ApiOutlinedIcon from "@mui/icons-material/ApiOutlined";
import BugReportOutlinedIcon from "@mui/icons-material/BugReportOutlined";
import ClassOutlinedIcon from "@mui/icons-material/ClassOutlined";
import DescriptionOutlinedIcon from "@mui/icons-material/DescriptionOutlined";
import FunctionsOutlinedIcon from "@mui/icons-material/FunctionsOutlined";
import StorageOutlinedIcon from "@mui/icons-material/StorageOutlined";

import type {
  RepositoryStats as RepositoryStatsType,
} from "@/types/repository";

interface RepositoryStatsProps {
  stats?: RepositoryStatsType;
}

interface StatCardProps {
  title: string;
  value: number | string;
  icon: ReactNode;
}

const StatCard = memo(function StatCard({
  title,
  value,
  icon,
}: StatCardProps) {
  return (
    <Paper
      elevation={0}
      sx={{
        p: 2.5,
        borderRadius: 3,
        border: "1px solid",
        borderColor: "divider",
        height: "100%",
      }}
    >
      <Stack spacing={1}>
        {icon}

        <Typography
          variant="body2"
          color="text.secondary"
        >
          {title}
        </Typography>

        <Typography
          variant="h5"
          fontWeight={700}
        >
          {value}
        </Typography>
      </Stack>
    </Paper>
  );
});

export default function RepositoryStats({
  stats,
}: RepositoryStatsProps) {
  const safeStats: RepositoryStatsType = {
    files: stats?.files ?? 0,
    linesOfCode: stats?.linesOfCode ?? 0,
    functions: stats?.functions ?? 0,
    classes: stats?.classes ?? 0,
    apis: stats?.apis ?? 0,
    tests: stats?.tests ?? 0,

    controllers: stats?.controllers ?? 0,
    services: stats?.services ?? 0,
    models: stats?.models ?? 0,
    routes: stats?.routes ?? 0,
    middlewares: stats?.middlewares ?? 0,
    components: stats?.components ?? 0,
    views: stats?.views ?? 0,
  };

  const cards = useMemo(
    () => [
      {
        title: "Files",
        value: safeStats.files.toLocaleString(),
        icon: (
          <DescriptionOutlinedIcon color="primary" />
        ),
      },
      {
        title: "Lines of Code",
        value:
          safeStats.linesOfCode.toLocaleString(),
        icon: (
          <StorageOutlinedIcon color="success" />
        ),
      },
      {
        title: "Functions",
        value:
          safeStats.functions.toLocaleString(),
        icon: (
          <FunctionsOutlinedIcon color="info" />
        ),
      },
      {
        title: "Classes",
        value:
          safeStats.classes.toLocaleString(),
        icon: (
          <ClassOutlinedIcon color="secondary" />
        ),
      },
      {
        title: "APIs",
        value:
          safeStats.apis.toLocaleString(),
        icon: (
          <ApiOutlinedIcon color="warning" />
        ),
      },
      {
        title: "Tests",
        value:
          safeStats.tests.toLocaleString(),
        icon: (
          <BugReportOutlinedIcon color="error" />
        ),
      },

      {
        title: "Controllers",
        value: safeStats.controllers.toLocaleString(),
        icon: <ClassOutlinedIcon color="primary" />,
      },
      {
        title: "Services",
        value: safeStats.services.toLocaleString(),
        icon: <StorageOutlinedIcon color="success" />,
      },
      {
        title: "Models",
        value: safeStats.models.toLocaleString(),
        icon: <ClassOutlinedIcon color="secondary" />,
      },
      {
        title: "Routes",
        value: safeStats.routes.toLocaleString(),
        icon: <ApiOutlinedIcon color="warning" />,
      },
      {
        title: "Middlewares",
        value: safeStats.middlewares.toLocaleString(),
        icon: <FunctionsOutlinedIcon color="info" />,
      },
      {
        title: "Components",
        value: safeStats.components.toLocaleString(),
        icon: <DescriptionOutlinedIcon color="primary" />,
      },
      {
        title: "Views",
        value: safeStats.views.toLocaleString(),
        icon: <DescriptionOutlinedIcon color="secondary" />,
      },
    ],
    [safeStats],
  );

  return (
    <Grid
      container
      spacing={2}
    >
      {cards.map((card) => (
        <Grid
          key={card.title}
          size={{
            xs: 12,
            sm: 6,
            md: 3,
          }}
        >
          <StatCard
            title={card.title}
            value={card.value}
            icon={card.icon}
          />
        </Grid>
      ))}
    </Grid>
  );
}