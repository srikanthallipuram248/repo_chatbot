import {
    Grid,
    Paper,
    Stack,
    Typography,
} from "@mui/material";

import DescriptionOutlinedIcon from "@mui/icons-material/DescriptionOutlined";
import FunctionsOutlinedIcon from "@mui/icons-material/FunctionsOutlined";
import ClassOutlinedIcon from "@mui/icons-material/ClassOutlined";
import ApiOutlinedIcon from "@mui/icons-material/ApiOutlined";
import StorageOutlinedIcon from "@mui/icons-material/StorageOutlined";
import BugReportOutlinedIcon from "@mui/icons-material/BugReportOutlined";

import { RepositoryStats as RepositoryStatsType } from "../../types/repository";

interface Props {
    stats: RepositoryStatsType;
}

interface StatCardProps {
    title: string;
    value: string | number;
    subtitle?: string;
    icon: React.ReactNode;
}

function StatCard({
    title,
    value,
    subtitle,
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

                {subtitle && (
                    <Typography
                        variant="caption"
                        color="success.main"
                    >
                        {subtitle}
                    </Typography>
                )}
            </Stack>
        </Paper>
    );
}

export default function RepositoryStats({
    stats,
}: Props) {
    return (
        <Grid container spacing={2}>

            <Grid size={{ xs: 12, sm: 6, md: 2 }}>
                <StatCard
                    title="Files"
                    value={stats.files.toLocaleString()}
                    icon={<DescriptionOutlinedIcon color="primary" />}
                />
            </Grid>

            <Grid size={{ xs: 12, sm: 6, md: 2 }}>
                <StatCard
                    title="Lines of Code"
                    value={stats.linesOfCode.toLocaleString()}
                    icon={<StorageOutlinedIcon color="success" />}
                />
            </Grid>

            <Grid size={{ xs: 12, sm: 6, md: 2 }}>
                <StatCard
                    title="Functions"
                    value={stats.functions.toLocaleString()}
                    icon={<FunctionsOutlinedIcon color="info" />}
                />
            </Grid>

            <Grid size={{ xs: 12, sm: 6, md: 2 }}>
                <StatCard
                    title="Classes"
                    value={stats.classes.toLocaleString()}
                    icon={<ClassOutlinedIcon color="secondary" />}
                />
            </Grid>

            <Grid size={{ xs: 12, sm: 6, md: 2 }}>
                <StatCard
                    title="APIs"
                    value={stats.apis.toLocaleString()}
                    icon={<ApiOutlinedIcon color="warning" />}
                />
            </Grid>

            <Grid size={{ xs: 12, sm: 6, md: 2 }}>
                <StatCard
                    title="Tests"
                    value={stats.tests.toLocaleString()}
                    icon={<BugReportOutlinedIcon color="error" />}
                />
            </Grid>

        </Grid>
    );
}