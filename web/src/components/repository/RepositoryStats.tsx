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
  RepositoryStatistics,
} from "@/api/repositoryApi";

interface RepositoryStatsProps {
  statistics: RepositoryStatistics;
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
  statistics,
}: RepositoryStatsProps) {
  const safeStats = {
    files: statistics?.total_files ?? 0,

    directories:
      statistics?.total_directories ?? 0,

    lines_of_code:
      statistics?.total_lines ?? 0,

    classes:
      statistics?.total_classes ?? 0,

    functions:
      statistics?.total_functions ?? 0,

    apis:
      statistics?.total_apis ?? 0,

    test_files:
      statistics?.test_files ?? 0,

    source_files:
      statistics?.source_files ?? 0,

    config_files:
      statistics?.config_files ?? 0,

    documentation_files:
      statistics?.documentation_files ?? 0,

    empty_files:
      statistics?.empty_files ?? 0,

    total_size_bytes:
      statistics?.total_size_bytes ?? 0,

    average_file_size_bytes:
      statistics?.average_file_size_bytes ?? 0,

    average_lines_per_file:
      statistics?.average_lines_per_file ?? 0,

    largest_file:
      statistics?.largest_file ?? null,

    largest_file_size_bytes:
      statistics?.largest_file_size_bytes ?? 0,

    primary_language:
      statistics?.primary_language ?? null,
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
      value: formatNumber(safeStats.lines_of_code),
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
      value: formatNumber(safeStats.test_files),
      icon: <BugReportOutlinedIcon fontSize="small" />,
      color: "#5E35B1",
      bgColor: "#EDE7F6",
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