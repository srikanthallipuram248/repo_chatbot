import { memo, useMemo } from "react";
import type { ReactNode } from "react";

import BugReportOutlinedIcon from "@mui/icons-material/BugReportOutlined";
import SecurityOutlinedIcon from "@mui/icons-material/SecurityOutlined";
import SpeedOutlinedIcon from "@mui/icons-material/SpeedOutlined";
import VerifiedOutlinedIcon from "@mui/icons-material/VerifiedOutlined";

import Box from "@mui/material/Box";
import LinearProgress from "@mui/material/LinearProgress";
import Paper from "@mui/material/Paper";
import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";

import type {
  HealthMetrics,
} from "@/types/repository";

interface HealthCardProps {
  health?: HealthMetrics;
}

interface HealthMetricProps {
  label: string;
  value: number;
  icon: ReactNode;
}

const HealthMetric = memo(
  function HealthMetric({
    label,
    value,
    icon,
  }: HealthMetricProps) {
    const progress = Math.max(
      0,
      Math.min(100, value),
    );

    return (
      <Box>
        <Stack
          direction="row"
          justifyContent="space-between"
          alignItems="center"
          sx={{ mb: 1 }}
        >
          <Stack
            direction="row"
            spacing={1}
            alignItems="center"
          >
            {icon}

            <Typography variant="body2">
              {label}
            </Typography>
          </Stack>

          <Typography
            variant="body2"
            fontWeight={600}
          >
            {progress.toFixed(0)}%
          </Typography>
        </Stack>

        <LinearProgress
          variant="determinate"
          value={progress}
          sx={{
            height: 8,
            borderRadius: 10,
          }}
        />
      </Box>
    );
  },
);

export default function HealthCard({
  health,
}: HealthCardProps) {
  const safeHealth: HealthMetrics = {
    overallScore:
      health?.overallScore ?? 0,
    security:
      health?.security ?? 0,
    codeQuality:
      health?.codeQuality ?? 0,
    testCoverage:
      health?.testCoverage ?? 0,
    maintainability:
      health?.maintainability ?? 0,
  };

  const metrics = useMemo(
    () => [
      {
        label: "Security",
        value: safeHealth.security,
        icon: (
          <SecurityOutlinedIcon color="success" />
        ),
      },
      {
        label: "Code Quality",
        value: safeHealth.codeQuality,
        icon: (
          <VerifiedOutlinedIcon color="primary" />
        ),
      },
      {
        label: "Test Coverage",
        value: safeHealth.testCoverage,
        icon: (
          <BugReportOutlinedIcon color="warning" />
        ),
      },
      {
        label: "Maintainability",
        value:
          safeHealth.maintainability,
        icon: (
          <SpeedOutlinedIcon color="info" />
        ),
      },
    ],
    [safeHealth],
  );

  const scoreColor =
    safeHealth.overallScore >= 80
      ? "success.main"
      : safeHealth.overallScore >= 60
      ? "warning.main"
      : "error.main";

  return (
    <Paper
      elevation={0}
      sx={{
        p: 3,
        borderRadius: 3,
        border: "1px solid",
        borderColor: "divider",
        height: "100%",
      }}
    >
      <Typography
        variant="h6"
        fontWeight={600}
        sx={{ mb: 3 }}
      >
        Repository Health
      </Typography>

      <Stack spacing={3}>
        <Box
          sx={{
            textAlign: "center",
            pb: 1,
          }}
        >
          <Typography
            variant="h3"
            fontWeight={700}
            color={scoreColor}
          >
            {safeHealth.overallScore}
          </Typography>

          <Typography
            variant="body2"
            color="text.secondary"
          >
            Overall Score
          </Typography>
        </Box>

        {metrics.map((metric) => (
          <HealthMetric
            key={metric.label}
            label={metric.label}
            value={metric.value}
            icon={metric.icon}
          />
        ))}

        <Box
          sx={{
            mt: 2,
            pt: 2,
            borderTop: "1px solid",
            borderColor: "divider",
          }}
        >
          <Typography
            variant="subtitle2"
            sx={{ mb: 2 }}
          >
            Repository Checks
          </Typography>

          <Stack spacing={1}>
            <Typography variant="body2">
              README:
              {health?.hasReadme ? " ✅" : " ❌"}
            </Typography>

            <Typography variant="body2">
              License:
              {health?.hasLicense ? " ✅" : " ❌"}
            </Typography>

            <Typography variant="body2">
              CI/CD:
              {health?.hasCi ? " ✅" : " ❌"}
            </Typography>

            <Typography variant="body2">
              Docker:
              {health?.hasDocker ? " ✅" : " ❌"}
            </Typography>

            <Typography variant="body2">
              .gitignore:
              {health?.hasGitignore ? " ✅" : " ❌"}
            </Typography>
          </Stack>
        </Box>
      </Stack>
    </Paper>
  );
}