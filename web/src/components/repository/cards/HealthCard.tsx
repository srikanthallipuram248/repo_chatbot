import SecurityOutlinedIcon from "@mui/icons-material/SecurityOutlined";
import VerifiedOutlinedIcon from "@mui/icons-material/VerifiedOutlined";
import BugReportOutlinedIcon from "@mui/icons-material/BugReportOutlined";
import SpeedOutlinedIcon from "@mui/icons-material/SpeedOutlined";

import {
    Box,
    LinearProgress,
    Paper,
    Stack,
    Typography,
} from "@mui/material";

import { HealthMetrics } from "../../../types/repository";

interface Props {
    health: HealthMetrics;
}

interface HealthMetricProps {
    label: string;
    value: number;
    icon: React.ReactNode;
}

function HealthMetric({
    label,
    value,
    icon,
}: HealthMetricProps) {
    return (
        <Box>
            <Stack
                direction="row"
                justifyContent="space-between"
                alignItems="center"
                mb={1}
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
                    {value}%
                </Typography>
            </Stack>

            <LinearProgress
                variant="determinate"
                value={value}
                sx={{
                    height: 8,
                    borderRadius: 10,
                }}
            />
        </Box>
    );
}

export default function HealthCard({
    health,
}: Props) {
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
                mb={3}
            >
                Repository Health
            </Typography>

            <Stack spacing={3}>

                <Box
                    textAlign="center"
                    pb={1}
                >
                    <Typography
                        variant="h3"
                        fontWeight={700}
                        color="success.main"
                    >
                        {health.overallScore}
                    </Typography>

                    <Typography
                        variant="body2"
                        color="text.secondary"
                    >
                        Overall Score
                    </Typography>
                </Box>

                <HealthMetric
                    label="Security"
                    value={health.security}
                    icon={<SecurityOutlinedIcon color="success" />}
                />

                <HealthMetric
                    label="Code Quality"
                    value={health.codeQuality}
                    icon={<VerifiedOutlinedIcon color="primary" />}
                />

                <HealthMetric
                    label="Test Coverage"
                    value={health.testCoverage}
                    icon={<BugReportOutlinedIcon color="warning" />}
                />

                <HealthMetric
                    label="Maintainability"
                    value={health.maintainability}
                    icon={<SpeedOutlinedIcon color="info" />}
                />

            </Stack>
        </Paper>
    );
}