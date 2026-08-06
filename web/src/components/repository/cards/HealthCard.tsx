import { memo, useMemo } from "react";
import type { ReactNode } from "react";

import BugReportOutlinedIcon from "@mui/icons-material/BugReportOutlined";
import SecurityOutlinedIcon from "@mui/icons-material/SecurityOutlined";
import SpeedOutlinedIcon from "@mui/icons-material/SpeedOutlined";
import VerifiedOutlinedIcon from "@mui/icons-material/VerifiedOutlined";
import CheckCircleRoundedIcon from "@mui/icons-material/CheckCircleRounded";
import CancelRoundedIcon from "@mui/icons-material/CancelRounded";
import FavoriteRoundedIcon from "@mui/icons-material/FavoriteRounded";

import {
  Box,
  Chip,
  LinearProgress,
  Paper,
  Stack,
  Typography,
} from "@mui/material";

import type {
  RepositoryHealth,
} from "@/api/repositoryApi";

interface HealthCardProps {
  health: RepositoryHealth;
}

interface HealthMetricProps {
  label: string;
  value: number;
  icon: ReactNode;
  color: string;
}

const getHealthStatus = (score: number) => {
  if (score >= 90)
    return {
      text: "Excellent",
      color: "#16A34A",
    };

  if (score >= 75)
    return {
      text: "Good",
      color: "#2563EB",
    };

  if (score >= 60)
    return {
      text: "Fair",
      color: "#F59E0B",
    };

  return {
    text: "Poor",
    color: "#DC2626",
  };
};

const HealthMetric = memo(
  function HealthMetric({
    label,
    value,
    icon,
    color,
  }: HealthMetricProps) {
    const progress = Math.max(
      0,
      Math.min(100, value),
    );

    return (
      <Box
        sx={{
          p: 1.5,
          borderRadius: 2,
          transition: "all .2s ease",

          "&:hover": {
            bgcolor: "#F8FAFC",
          },
        }}
      >
        <Stack
          direction="row"
          justifyContent="space-between"
          alignItems="center"
          mb={1}
        >
          <Stack
            direction="row"
            spacing={1.5}
            alignItems="center"
          >
            <Box
              sx={{
                width: 34,
                height: 34,
                borderRadius: 2,
                bgcolor: `${color}15`,
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                color,
              }}
            >
              {icon}
            </Box>

            <Box>
              <Typography
                variant="body2"
                fontWeight={600}
              >
                {label}
              </Typography>

              <Typography
                variant="caption"
                color="text.secondary"
              >
                Repository Metric
              </Typography>
            </Box>
          </Stack>

          <Chip
            size="small"
            label={`${progress.toFixed(0)}%`}
            sx={{
              fontWeight: 700,
              bgcolor: `${color}15`,
              color,
            }}
          />
        </Stack>

        <LinearProgress
          variant="determinate"
          value={progress}
          sx={{
            height: 10,
            borderRadius: 999,
            bgcolor: "#EEF2F6",

            "& .MuiLinearProgress-bar": {
              borderRadius: 999,
              backgroundColor: color,
            },
          }}
        />
      </Box>
    );
  },
);

export default function HealthCard({
  health,
}: HealthCardProps) {
  const safeHealth = health;

  const status = getHealthStatus(
    safeHealth.health_score,
  );

  const metrics = useMemo(
    () => [
      {
        label: "Source Files",
        value: Math.min(safeHealth.source_files, 100),
        color: "#22C55E",
        icon: (
          <VerifiedOutlinedIcon fontSize="small" />
        ),
      },
      {
        label: "Source Files",
        value: Math.min(safeHealth.source_files, 100),
        color: "#3B82F6",
        icon: (
          <SpeedOutlinedIcon fontSize="small" />
        ),
      },
      {
        label: "Source Files",
        value: Math.min(safeHealth.source_files, 100),
        color: "#8B5CF6",
        icon: (
          <SecurityOutlinedIcon fontSize="small" />
        ),
      },
      {
        label: "Source Files",
        value: Math.min(safeHealth.source_files, 100),
        color: "#F59E0B",
        icon: (
          <BugReportOutlinedIcon fontSize="small" />
        ),
      },
    ],
    [safeHealth],
  );

  const checks = [
    {
      label: "README",
      value: safeHealth.has_readme,
    },
    {
      label: "License",
      value: safeHealth.has_license,
    },
    {
      label: "CI/CD",
      value: safeHealth.has_ci,
    },
  ];

  const passedChecks =
    checks.filter(
      (check) => check.value,
    ).length;

    return (
  <Paper
    elevation={0}
    sx={{
      p: 3,
      borderRadius: 4,
      border: "1px solid #E5E7EB",
      bgcolor: "#FFFFFF",
      boxShadow: "0 2px 12px rgba(15,23,42,.05)",
      height: "100%",
    }}
  >
    <Stack spacing={3}>
      {/* Header */}
      <Stack
        direction="row"
        justifyContent="space-between"
        alignItems="center"
      >
        <Typography
          variant="h6"
          fontWeight={700}
        >
          Repository Health
        </Typography>

        <Chip
          icon={
            <FavoriteRoundedIcon
              sx={{
                color: `${status.color} !important`,
              }}
            />
          }
          label={status.text}
          sx={{
            bgcolor: `${status.color}15`,
            color: status.color,
            fontWeight: 700,
          }}
        />
      </Stack>

      {/* Overall Score */}
      <Box
        sx={{
          textAlign: "center",
          py: 2,
          borderRadius: 3,
          bgcolor: "#F8FAFC",
        }}
      >
        <Typography
          variant="h2"
          fontWeight={800}
          sx={{
            color: status.color,
            lineHeight: 1,
          }}
        >
          {safeHealth.health_score.toFixed(1)}
        </Typography>

        <Typography
          variant="body2"
          color="text.secondary"
        >
          Overall Repository Score
        </Typography>
      </Box>

      {/* Metrics */}
      <Stack spacing={2}>
        {metrics.map((metric) => (
          <HealthMetric
            key={metric.label}
            label={metric.label}
            value={metric.value}
            icon={metric.icon}
            color={metric.color}
          />
        ))}
      </Stack>

      {/* Repository Checks */}
      <Box
        sx={{
          pt: 2,
          borderTop: "1px solid #EEF2F6",
        }}
      >
        <Typography
          variant="subtitle2"
          fontWeight={700}
          mb={2}
        >
          Repository Checks
        </Typography>

        <Stack
          direction="row"
          flexWrap="wrap"
          gap={1}
        >
          {checks.map((check) => (
            <Chip
              key={check.label}
              size="small"
              icon={
                check.value ? (
                  <CheckCircleRoundedIcon />
                ) : (
                  <CancelRoundedIcon />
                )
              }
              label={check.label}
              color={
                check.value
                  ? "success"
                  : "default"
              }
              variant={
                check.value
                  ? "filled"
                  : "outlined"
              }
            />
          ))}
        </Stack>

        <Stack
          direction="row"
          spacing={1}
          mt={2}
          flexWrap="wrap"
          useFlexGap
        >
          <Chip
            label={`Docs: ${safeHealth.documentation_files}`}
            variant="outlined"
          />

          <Chip
            label={`Large Files: ${safeHealth.large_files}`}
            variant="outlined"
          />

          <Chip
            label={`Empty Files: ${safeHealth.empty_files}`}
            variant="outlined"
          />

          <Chip
            label={`Hidden Files: ${safeHealth.hidden_files}`}
            variant="outlined"
          />
        </Stack>

        <Typography
          mt={2}
          variant="caption"
          color="text.secondary"
        >
          {passedChecks} / {checks.length} repository
          checks passed
        </Typography>
      </Box>
    </Stack>
  </Paper>
);
}