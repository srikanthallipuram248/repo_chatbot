import { memo } from "react";
import type { ReactNode } from "react";

import Box from "@mui/material/Box";
import Grid from "@mui/material/Grid";
import Paper from "@mui/material/Paper";
import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";

import DescriptionOutlinedIcon from "@mui/icons-material/DescriptionOutlined";
import FolderOutlinedIcon from "@mui/icons-material/FolderOutlined";
import StorageOutlinedIcon from "@mui/icons-material/StorageOutlined";
import FunctionsOutlinedIcon from "@mui/icons-material/FunctionsOutlined";
import ClassOutlinedIcon from "@mui/icons-material/ClassOutlined";
import ApiOutlinedIcon from "@mui/icons-material/ApiOutlined";
import BugReportOutlinedIcon from "@mui/icons-material/BugReportOutlined";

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
  color: string;
  bgColor: string;
}

const StatCard = memo(function StatCard({
  title,
  value,
  icon,
  color,
  bgColor,
}: StatCardProps) {
  return (
    <Paper
      elevation={0}
      sx={{
        p: 2,
        height: "100%",
        borderRadius: 3,
        border: "1px solid #E5E7EB",
        background: "#fff",
        transition: "all .25s ease",
        cursor: "pointer",

        "&:hover": {
          transform: "translateY(-4px)",
          boxShadow:
            "0 10px 24px rgba(15,23,42,.08)",
        },
      }}
    >
      <Stack spacing={1.5}>
        <Box
          sx={{
            width: 42,
            height: 42,
            borderRadius: 2,
            bgcolor: bgColor,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
          }}
        >
          <Box
            sx={{
              color,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
            }}
          >
            {icon}
          </Box>
        </Box>

        <Typography
          variant="caption"
          sx={{
            color: "text.secondary",
            fontWeight: 700,
            textTransform: "uppercase",
            letterSpacing: 0.8,
          }}
        >
          {title}
        </Typography>

        <Typography
          variant="h4"
          fontWeight={800}
          lineHeight={1}
        >
          {value}
        </Typography>

        <Typography
          variant="caption"
          color="text.secondary"
        >
          Repository Metric
        </Typography>
      </Stack>
    </Paper>
  );
});

const formatNumber = (value: number) =>
  new Intl.NumberFormat().format(value);

export default function RepositoryStats({
  stats,
}: RepositoryStatsProps) {
  const safeStats: RepositoryStatsType = {
    files: stats?.files ?? 0,
    directories: stats?.directories ?? 0,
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

  const cards = [
    {
      title: "Files",
      value: formatNumber(safeStats.files),
      icon: <DescriptionOutlinedIcon fontSize="small" />,
      color: "#1976D2",
      bgColor: "#E3F2FD",
    },
    {
      title: "Directories",
      value: formatNumber(safeStats.directories),
      icon: <FolderOutlinedIcon fontSize="small" />,
      color: "#7B1FA2",
      bgColor: "#F3E5F5",
    },
    {
      title: "Lines",
      value: formatNumber(safeStats.linesOfCode),
      icon: <StorageOutlinedIcon fontSize="small" />,
      color: "#2E7D32",
      bgColor: "#E8F5E9",
    },
    {
      title: "Functions",
      value: formatNumber(safeStats.functions),
      icon: <FunctionsOutlinedIcon fontSize="small" />,
      color: "#0288D1",
      bgColor: "#E1F5FE",
    },
    {
      title: "Classes",
      value: formatNumber(safeStats.classes),
      icon: <ClassOutlinedIcon fontSize="small" />,
      color: "#F57C00",
      bgColor: "#FFF3E0",
    },
    {
      title: "APIs",
      value: formatNumber(safeStats.apis),
      icon: <ApiOutlinedIcon fontSize="small" />,
      color: "#D32F2F",
      bgColor: "#FFEBEE",
    },
    {
      title: "Tests",
      value: formatNumber(safeStats.tests),
      icon: <BugReportOutlinedIcon fontSize="small" />,
      color: "#5E35B1",
      bgColor: "#EDE7F6",
    },
    {
      title: "Controllers",
      value: formatNumber(safeStats.controllers),
      icon: <ApiOutlinedIcon fontSize="small" />,
      color: "#00897B",
      bgColor: "#E0F2F1",
    },
    {
      title: "Services",
      value: formatNumber(safeStats.services),
      icon: <StorageOutlinedIcon fontSize="small" />,
      color: "#3949AB",
      bgColor: "#E8EAF6",
    },
    {
      title: "Models",
      value: formatNumber(safeStats.models),
      icon: <ClassOutlinedIcon fontSize="small" />,
      color: "#6D4C41",
      bgColor: "#EFEBE9",
    },
    {
      title: "Routes",
      value: formatNumber(safeStats.routes),
      icon: <FunctionsOutlinedIcon fontSize="small" />,
      color: "#039BE5",
      bgColor: "#E1F5FE",
    },
    {
      title: "Components",
      value: formatNumber(safeStats.components),
      icon: <DescriptionOutlinedIcon fontSize="small" />,
      color: "#8E24AA",
      bgColor: "#F3E5F5",
    },
  ];

  return (
    <Grid
      container
      spacing={2}
    >
      {cards.map((card) => (
        <Grid
          key={card.title}
          size={{
            xs: 6,
            sm: 4,
            md: 3,
            lg: 2,
            xl: 2,
          }}
        >
          <StatCard
            title={card.title}
            value={card.value}
            icon={card.icon}
            color={card.color}
            bgColor={card.bgColor}
          />
        </Grid>
      ))}
    </Grid>
  );
}